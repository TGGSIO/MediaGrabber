"""
Deezer : API publique (métadonnées : titres, artistes, pochettes) et
recherche de l'équivalent de chaque piste sur YouTube Music.

Les fichiers audio ne sont jamais téléchargés depuis Deezer : seules les
informations publiques des pistes sont lues, l'audio vient de YouTube Music.
"""

import http.cookiejar as _cookiejar
import json
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from http.client import HTTPException

from . import ytdlp_update
from .logs import log
from .utils import CLIP_RE

_API_UA = {"User-Agent": "MediaGrabber/2.0"}


# ── API publique (sans clé) ──────────────────────────────────────────────────

def public_api(path):
    """None si Deezer ne répond pas. Une coupure d'un instant au milieu d'une longue playlist en faisait perdre la fin : on insiste un peu."""
    for wait in (1, 3, 0):
        try:
            req = urllib.request.Request(f"https://api.deezer.com/{path}", headers=_API_UA)
            with urllib.request.urlopen(req, timeout=10) as r:
                data = json.loads(r.read())
            if not (isinstance(data, dict) and (data.get("error") or {}).get("code") == 4):       # 4 : trop de demandes à la fois
                return data
        except (OSError, ValueError, HTTPException):
            pass
        time.sleep(wait)
    return None


def _extract_id(url, kind):
    m = re.search(rf"deezer\.com/(?:[a-z]{{2}}(?:-[a-z]{{2}})?/)?{kind}/(\d+)", url)
    return m.group(1) if m else None


def _cover(album):
    album = album or {}
    return album.get("cover_xl") or album.get("cover_big") or ""


def _row(t, cover):
    """(artist, title, cover_url, duration_sec, isrc, track_id)"""
    return ((t.get("artist") or {}).get("name", ""), t.get("title", ""), cover,
            t.get("duration", 0), t.get("isrc", ""), str(t.get("id", "")))


def _paginate(path, on_page=None):
    """Récupère toutes les pages d'une liste de l'API publique (champ "next")."""
    items, index, total = [], 0, None
    while True:
        data = public_api(f"{path}?limit=100&index={index}")
        if items and data is None:
            raise ConnectionError("Deezer ne répond plus")      # sinon la fin de la playlist manquerait sans que personne le sache
        if not data or not data.get("data"):
            break
        if total is None:
            total = data.get("total", 0)
        items += data["data"]; index += 100
        if on_page: on_page(len(items), total)
        if not data.get("next") or (total and len(items) >= total):
            break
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
        except (OSError, HTTPException):
            pass
    return url  # échec : URL originale


def download_cover(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=_API_UA), timeout=10) as r:
            return r.read()
    except (OSError, HTTPException):
        return None


# ── Recherche YouTube Music ──────────────────────────────────────────────────

def _search(query, extra=None):
    opts = {"quiet": True, "no_warnings": True, "extract_flat": True, "noplaylist": True}
    opts.update(extra or {})
    with ytdlp_update.load().YoutubeDL(opts) as ydl:
        info = ydl.extract_info(query, download=False)
    return [e for e in ((info or {}).get("entries") or []) if e]


def _url_of(e):
    return e.get("url") or e.get("webpage_url")


def _plain(text):
    """Sans accents, ponctuation ni majuscules, pour comparer deux noms."""
    text = "".join(c for c in unicodedata.normalize("NFKD", text or "") if not unicodedata.combining(c))
    return re.sub(r"[\W_]+", " ", text.casefold()).strip()


def _same_title(a, b):
    short = lambda s: _plain(re.sub(r"\(.*?\)|\[.*?\]", " ", s or "")) or _plain(s)      # sans « (feat. …) »
    return bool(_plain(a)) and (_plain(a) == _plain(b) or short(a) == short(b))


# Dans le titre trouvé mais pas dans celui demandé : ce n'est pas le même enregistrement
_ALTERED = re.compile(r"\b(remix|x|instrumental|karaoke|cover|live|acoustic|slowed|sped|reverb|nightcore|8d|mashup|bootleg|reaction|tutorial|english version)\b")


def find_on_youtube(artist, title, deezer_dur, isrc=""):
    """
    1. Le code international du morceau (ISRC) sur YouTube Music : la version officielle. Quand il ne connaît pas
       le code, il répond n'importe quoi : on vérifie donc le titre.
    2. Sinon une recherche YouTube, sans les clips, à 30 s près. La chaîne de l'artiste passe devant les copies et les remix.
    Retourne (url, source) ou (None, None). Lève une exception si YouTube ne répond pas.
    """
    if isrc:
        try:
            found = _search(f"https://music.youtube.com/search?q={urllib.parse.quote(isrc)}#songs", {"playlist_items": "1-3"})
        except Exception as e:
            log.info("Recherche par code impossible (%s) : %s", isrc, e); found = []
        hit = next((e for e in found if e.get("id") and _same_title(e.get("title"), title)), None)
        if hit:
            return f"https://www.youtube.com/watch?v={hit['id']}", "ISRC"

    term = f"{artist} {title}" if artist else title
    entries = [e for e in _search(f"ytsearch10:{term} official audio")
               if _url_of(e) and not CLIP_RE.search((e.get("title") or "").lower())]
    gap = lambda e: abs((e.get("duration") or 0) - deezer_dur)
    near = [e for e in entries if deezer_dur and e.get("duration") and gap(e) <= 30]
    who = _plain(artist)
    own = lambda e: bool(who) and who.replace(" ", "") in _plain(e.get("channel") or e.get("uploader")).replace(" ", "")
    asked = set(_ALTERED.findall(_plain(term)))
    other = lambda e: bool(set(_ALTERED.findall(_plain(e.get("title")))) - asked)
    if near:
        return _url_of(min(near, key=lambda e: (other(e), not own(e), gap(e) > 5))), "YT-audio"      # à égalité, l'ordre de YouTube
    return (_url_of(entries[0]), "YT-fallback") if entries else (None, None)
