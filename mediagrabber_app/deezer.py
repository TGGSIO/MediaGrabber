"""
Deezer : API publique (métadonnées), Deezer Direct (cookie ARL) et
recherche de l'équivalent sur YouTube Music.

Deezer Direct — BF_CBC_STRIPE (Blowfish), 100% urllib.
Chaque 3ème bloc de 2048 octets est chiffré ; les autres sont en clair.
"""

import http.cookiejar as _cookiejar
import json
import re
import time
import urllib.request

import yt_dlp

from .utils import CLIP_RE

try:
    from Crypto.Cipher import Blowfish as _BF
    from Crypto.Hash import MD5 as _MD5H
    from binascii import b2a_hex as _b2a_hex
    HAS_DEEZER_DIRECT = True
except ImportError:
    HAS_DEEZER_DIRECT = False


class Cancelled(Exception):
    pass


_DZ_UA    = "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:135.0) Gecko/20100101 Firefox/135.0"
_DZ_BLOCK = 2048
_DZ_KEY   = b"g4el58wc0zvf9na1"
_DZ_IV    = bytes.fromhex("0001020304050607")
_API_UA   = {"User-Agent": "MediaGrabber/2.0"}


def calc_key(sng_id: str) -> str:
    """Dérive la clé Blowfish depuis le SNG_ID de la piste."""
    h = _MD5H.new(); h.update(sng_id.encode())
    m = _b2a_hex(h.digest())
    return "".join(chr(m[i] ^ m[i + 16] ^ _DZ_KEY[i]) for i in range(16))


def _decrypt(chunk: bytes, key: str) -> bytes:
    return _BF.new(key.encode(), _BF.MODE_CBC, _DZ_IV).decrypt(chunk)


def make_opener(arl: str):
    """Opener urllib avec les cookies ARL. Un par thread (CookieJar n'est pas partagé)."""
    jar = _cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    opener.addheaders = [
        ("User-Agent",      _DZ_UA),
        ("Accept-Language", "en-US,en;q=0.9"),
        ("Accept",          "application/json, text/plain, */*"),
    ]
    for name, value in [("arl", arl.strip()), ("comeback", "1")]:
        jar.set_cookie(_cookiejar.Cookie(
            version=0, name=name, value=value,
            port=None, port_specified=False,
            domain=".deezer.com", domain_specified=True, domain_initial_dot=True,
            path="/", path_specified=True, secure=True, expires=None,
            discard=False, comment=None, comment_url=None, rest={}
        ))
    return opener


def _post_json(opener, url, payload, timeout):
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with opener.open(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def session(arl: str):
    """
    Ouvre une session Deezer.
    Retourne (opener, license_token, csrf_token) ou lève ValueError.
    """
    opener = make_opener(arl)
    url = ("https://www.deezer.com/ajax/gw-light.php"
           "?method=deezer.getUserData&input=3&api_version=1.0&api_token=")
    with opener.open(urllib.request.Request(url), timeout=15) as r:
        data = json.loads(r.read().decode("utf-8"))

    res = data.get("results", {})
    if not res.get("USER", {}).get("USER_ID", 0):
        raise ValueError("Invalid or expired ARL cookie — please log in again on deezer.com")
    try:
        return opener, res["USER"]["OPTIONS"]["license_token"], res["checkForm"]
    except KeyError as e:
        raise ValueError(f"Réponse Deezer inattendue ({e})") from None


def track_data_batch(opener, csrf: str, track_ids: list) -> list:
    """Données GW-Light pour jusqu'à 50 pistes en UNE requête (ordre non garanti)."""
    url = ("https://www.deezer.com/ajax/gw-light.php"
           f"?method=song.getListData&input=3&api_version=1.0&api_token={csrf}")
    data = _post_json(opener, url, {"sng_ids": [int(tid) for tid in track_ids]}, 30)
    return data.get("results", {}).get("data", [])


def track_data(opener, csrf: str, track_id: str) -> dict:
    rows = track_data_batch(opener, csrf, [track_id])
    if not rows:
        raise ValueError(f"Piste {track_id} introuvable via GW-Light")
    return rows[0]


def cdn_url(opener, license_token: str, track_token: str, fmt: str) -> str:
    """URL CDN du fichier audio chiffré (MP3_320, MP3_128 ou FLAC)."""
    payload = {
        "license_token": license_token,
        "media": [{"type": "FULL", "formats": [{"cipher": "BF_CBC_STRIPE", "format": fmt}]}],
        "track_tokens": [track_token],
    }
    data = _post_json(opener, "https://media.deezer.com/v1/get_url", payload, 15)
    entry = (data.get("data") or [{}])[0]
    if "errors" in entry:
        raise ValueError(entry["errors"][0].get("message", fmt))
    media = entry.get("media", [])
    if not media:
        raise ValueError(f"Pas de source CDN pour {fmt}")
    return media[0]["sources"][0]["url"]


def stream_decrypt(opener, url: str, bf_key: str, out_path: str, on_progress=None, cancel_event=None):
    """
    Télécharge en streaming et déchiffre BF_CBC_STRIPE.
    Règle : bloc i chiffré si i % 3 == 0 ET len(bloc) == 2048.
    on_progress est throttlé (~8x/s) pour ne pas inonder la boucle Tkinter.
    Lève Cancelled si cancel_event est déclenché (le fichier partiel est laissé
    à l'appelant, qui le supprime).
    """
    with opener.open(urllib.request.Request(url), timeout=60) as resp:
        total = int(resp.headers.get("Content-Length") or 0)
        done = 0; i = 0
        last_t = 0.0
        with open(out_path, "wb") as fout:
            while True:
                if cancel_event is not None and cancel_event.is_set():
                    raise Cancelled()
                # read() peut renvoyer moins de 2048 octets en plein flux : on
                # complète le bloc, sinon l'alignement des blocs chiffrés se décale
                chunk = resp.read(_DZ_BLOCK)
                while chunk and len(chunk) < _DZ_BLOCK:
                    more = resp.read(_DZ_BLOCK - len(chunk))
                    if not more: break
                    chunk += more
                if not chunk:
                    break
                if i % 3 == 0 and len(chunk) == _DZ_BLOCK:
                    chunk = _decrypt(chunk, bf_key)
                fout.write(chunk); done += len(chunk); i += 1
                if on_progress and total:
                    now = time.monotonic()
                    if now - last_t >= 0.12:
                        last_t = now
                        on_progress(done / total)
        if on_progress and total:
            on_progress(1.0)


# ── API publique (sans clé) ──────────────────────────────────────────────────

def public_api(path):
    try:
        req = urllib.request.Request(f"https://api.deezer.com/{path}", headers=_API_UA)
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read())
    except (OSError, ValueError):
        return None


def _extract_id(url, kind):
    m = re.search(rf"deezer\.com/(?:[a-z]{{2}}(?:-[a-z]{{2}})?/)?{kind}/(\d+)", url)
    return m.group(1) if m else None


def _cover(album):
    album = album or {}
    return album.get("cover_xl") or album.get("cover_big") or ""


def _row(t, cover):
    """(artist, title, cover_url, duration_sec, isrc, track_id)"""
    return (t.get("artist", {}).get("name", ""), t.get("title", ""), cover,
            t.get("duration", 0), t.get("isrc", ""), str(t.get("id", "")))


def _paginate(path, on_page=None):
    """Récupère toutes les pages d'une liste de l'API publique (champ "next")."""
    items, index, total = [], 0, None
    while True:
        data = public_api(f"{path}?limit=100&index={index}")
        if not data or not data.get("data"):
            break
        if total is None:
            total = data.get("total", 0)
        items += data["data"]
        if on_page: on_page(len(items), total)
        if not data.get("next") or (total and len(items) >= total):
            break
        index = len(items)
    return items


def fetch_tracks(url, on_progress=None):
    """
    Retourne (tracks, nom_playlist_ou_album).
    on_progress(done, total) est appelé à chaque page d'une playlist.
    """
    if "/track/" in url:
        tid = _extract_id(url, "track")
        data = public_api(f"track/{tid}") if tid else None
        if data and "title" in data:
            return [_row(data, _cover(data.get("album")))], ""
        return [], ""

    if "/album/" in url:
        aid = _extract_id(url, "album")
        if not aid: return [], ""
        album = public_api(f"album/{aid}") or {}
        cover = _cover(album)
        return [_row(t, cover) for t in _paginate(f"album/{aid}/tracks")], album.get("title", "")

    if "/playlist/" in url:
        pid = _extract_id(url, "playlist")
        if not pid: return [], ""
        meta = public_api(f"playlist/{pid}") or {}
        items = _paginate(f"playlist/{pid}/tracks", on_progress)
        return [_row(t, _cover(t.get("album"))) for t in items], meta.get("title", "")

    return [], ""


def is_short_link(url):
    return "link.deezer.com" in url or "deezer.page.link" in url


def resolve_short_link(url):
    """Résout un lien court (link.deezer.com / deezer.page.link) en URL complète."""
    if not is_short_link(url):
        return url
    for ua in [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
    ]:
        try:
            opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(_cookiejar.CookieJar()))
            req = urllib.request.Request(url, headers={
                "User-Agent": ua,
                "Accept": "text/html,application/xhtml+xml",
                "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8",
                "Referer": "https://www.deezer.com/",
            })
            with opener.open(req, timeout=10) as r:
                final = r.url
            if "deezer.com/" in final and not is_short_link(final):
                return final
        except OSError:
            pass
    return url  # échec : URL originale


def download_cover(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=_API_UA), timeout=10) as r:
            return r.read()
    except OSError:
        return None


# ── Recherche YouTube Music ──────────────────────────────────────────────────

def _search(query, extra=None):
    opts = {"quiet": True, "no_warnings": True, "extract_flat": True, "noplaylist": True}
    opts.update(extra or {})
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(query, download=False)
        return [e for e in ((info or {}).get("entries") or []) if e]
    except Exception:
        return []


def _url_of(e):
    return e.get("url") or e.get("webpage_url")


def find_on_youtube(artist, title, deezer_dur, isrc=""):
    """
    1. ISRC via ytmsearch (YouTube Music) → résultat quasi garanti si disponible
    2. Recherche texte ytmsearch avec filtre durée ±15s
    3. ytsearch10 avec filtre anti-clip et durée ±30s
    Retourne (url, source) ou (None, None).
    """
    if isrc:
        entries = _search(f"ytmsearch:{isrc}")
        if entries and _url_of(entries[0]):
            return _url_of(entries[0]), "ISRC"

    term = f"{artist} {title}" if artist else title

    entries = _search(f"ytmsearch:{term}", {"playlist_items": "1-5"})
    def _is_audio_entry(e):
        t = (e.get("title") or "").lower()
        return "official audio" in t or "audio only" in t or not CLIP_RE.search(t)
    pool = [e for e in entries if _is_audio_entry(e)] or entries
    for e in pool:
        dur = e.get("duration") or 0
        if deezer_dur and dur and abs(dur - deezer_dur) <= 15 and _url_of(e):
            return _url_of(e), "YTMusic"
    if pool and not any((e.get("duration") or 0) > 0 for e in pool) and _url_of(pool[0]):
        return _url_of(pool[0]), "YTMusic"

    entries = [e for e in _search(f"ytsearch10:{term} official audio")
               if not CLIP_RE.search((e.get("title") or "").lower())]
    for e in entries:
        dur = e.get("duration") or 0
        if deezer_dur and dur and abs(dur - deezer_dur) <= 30 and _url_of(e):
            return _url_of(e), "YT-audio"
    for e in entries:
        if _url_of(e):
            return _url_of(e), "YT-fallback"

    return None, None
