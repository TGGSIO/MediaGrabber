"""
Paroles via LRCLIB (https://lrclib.net) : gratuit, sans clé, paroles synchronisées.
Écrit un .lrc à côté du fichier audio (lu par la plupart des lecteurs) et
intègre les paroles simples dans le MP3 (tag USLT).
"""

import json
import os
import urllib.parse
import urllib.request
from http.client import HTTPException

from .logs import log

_UA = {"User-Agent": "MediaGrabber (https://github.com)"}


def _get(path, params):
    url = f"https://lrclib.net/api/{path}?" + urllib.parse.urlencode({k: v for k, v in params.items() if v})
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=_UA), timeout=10) as r:
            return json.loads(r.read())
    except (OSError, ValueError, HTTPException):
        return None


def fetch(artist, title, album="", duration=0):
    """Retourne (paroles_synchronisées, paroles_simples) — chaînes vides si rien trouvé."""
    if not artist or not title:
        return "", ""
    hit = _get("get", {"artist_name": artist, "track_name": title, "album_name": album,
                       "duration": int(duration) if duration else None})
    if not hit or not (hit.get("syncedLyrics") or hit.get("plainLyrics")):
        # Recherche plus souple (album / durée différents d'une plateforme à l'autre)
        results = _get("search", {"artist_name": artist, "track_name": title}) or []
        if duration:
            results = [r for r in results if not r.get("duration") or abs(r["duration"] - duration) <= 5] or results
        hit = next((r for r in results if r.get("syncedLyrics")), None) or next(
            (r for r in results if r.get("plainLyrics")), None)
    if not hit:
        return "", ""
    return hit.get("syncedLyrics") or "", hit.get("plainLyrics") or ""


def add_to_file(media_path, artist, title, album="", duration=0):
    """Ajoute les paroles à un fichier audio. Retourne True si des paroles ont été trouvées."""
    synced, plain = fetch(artist, title, album, duration)
    if not synced and not plain:
        return False
    if synced:
        try:
            with open(os.path.splitext(media_path)[0] + ".lrc", "x", encoding="utf-8") as f:       # « x » : jamais par-dessus celles de l'utilisateur
                f.write(synced)
        except FileExistsError: pass
    if media_path.lower().endswith(".mp3"):
        try:
            from mutagen.id3 import ID3, USLT, ID3NoHeaderError
            try:    tags = ID3(media_path)
            except ID3NoHeaderError: tags = ID3()
            tags.delall("USLT")
            # Sans les horodatages [mm:ss.xx] si on n'a que la version synchronisée
            text = plain or "\n".join(l.split("]", 1)[-1].strip() for l in synced.splitlines())
            tags.add(USLT(encoding=3, lang="und", desc="", text=text))
            tags.save(media_path, v2_version=3)
        except Exception as e:
            log.warning("Paroles non intégrées dans %s : %s", media_path, e)
    return True
