"""
Deezer : API publique (métadonnées : titres, artistes, pochettes) et
recherche de l'équivalent de chaque piste sur YouTube Music.

Les fichiers audio ne sont jamais téléchargés depuis Deezer : seules les
informations publiques des pistes sont lues, l'audio vient de YouTube Music.
"""

import http.cookiejar as _cookiejar
import json
import re
import urllib.request

from . import ytdlp_update
from .utils import CLIP_RE

_API_UA = {"User-Agent": "MediaGrabber/2.0"}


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
        with ytdlp_update.load().YoutubeDL(opts) as ydl:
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
