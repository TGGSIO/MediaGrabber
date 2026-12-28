"""Avant de télécharger : recherche par nom, titres d'une playlist, images le long d'une vidéo."""

import base64
import subprocess
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO

from ..logs import log
from ..paths import FFMPEG_EXE, NO_WINDOW
from ..utils import cache_key
from ..ytdlp_update import load as yt_dlp

SEARCH_MAX = 12


def data_uri(raw, mime="image/jpeg"):
    return f"data:{mime};base64," + base64.b64encode(raw).decode("ascii")


def _download(url, timeout=8):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return r.read()


def film_of(info):
    """
    YouTube fournit des planches de petites images réparties sur toute la vidéo.
    Garde la plus nette (320 px de large au plus), ou None si le site n'en a pas.
    """
    boards = [f for f in info.get("formats") or [] if f.get("format_note") == "storyboard" and f.get("fps")
              and f.get("fragments") and f.get("rows") and f.get("columns") and 60 <= (f.get("width") or 0) <= 320]
    if not boards or not info.get("duration"):
        return None
    b = max(boards, key=lambda f: f["width"])
    return {"w": b["width"], "h": b["height"], "rows": b["rows"], "cols": b["columns"], "fps": b["fps"],
            "n": max(1, round(b["fps"] * info["duration"])), "sheets": [f["url"] for f in b["fragments"]]}


def chapters_of(info):
    out = []
    for c in info.get("chapters") or []:
        s, e = c.get("start_time"), c.get("end_time")
        if s is not None and e is not None and e - s >= 1:
            out.append([int(s), int(round(e)), str(c.get("title") or "").strip()])
    return out if len(out) > 1 else []


def langs_of(info):
    """Langues du son, la version originale en premier. Vide s'il n'y en a qu'une : rien à choisir."""
    best = {}
    for f in info.get("formats") or []:
        code = f.get("language")
        if code and f.get("acodec") not in (None, "none"):
            best[code] = max(best.get(code, -99), f.get("language_preference") or -1)
    return sorted(best, key=lambda c: -best[c]) if len(best) > 1 else []


# Codes de chaque langue, le meilleur en premier : chaque site a les siens (fr, fr-FR, fra…)
_SUB_CODES = {
    "FR": "fr fra fre", "EN": "en eng", "ES": "es spa", "DE": "de deu ger", "IT": "it ita", "PT": "pt-br pt por", "NL": "nl nld dut",
    "PL": "pl pol", "TR": "tr tur", "RU": "ru rus", "UK": "uk ukr", "AR": "ar ara arb", "FA": "fa fas per", "UR": "ur urd",
    "HI": "hi hin", "BN": "bn ben", "TA": "ta tam", "ZH": "zh-hans zh-cn zh-sg zh zho chi cmn", "JA": "ja jpn", "KO": "ko kor",
    "VI": "vi vie", "TH": "th tha", "ID": "id ind in", "TL": "fil tl tgl", "SW": "sw swa swh"}


def lang3(lang):
    """« FR » → « fra » : le code attendu dans un fichier vidéo."""
    return next(c for c in _SUB_CODES[lang].split() if len(c) == 3)


def subtitles_of(info, lang, auto):
    """Les sous-titres à prendre, sous la forme attendue par yt-dlp : {code: fichier}. Officiels d'abord, un seul par vidéo."""
    codes = _SUB_CODES[lang].split()
    for tracks in (info.get("subtitles"), info.get("automatic_captions") if auto else None):
        known = {c.lower().replace("_", "-"): c for c, formats in (tracks or {}).items() if formats}
        for match in (str.__eq__, lambda c, code: c.startswith(code + "-")):       # « fr », sinon « fr-CA »
            for code in codes:
                found = next((known[c] for c in known if match(c, code)), None)
                if found: return {found: tracks[found][-1]}         # yt-dlp range le meilleur format en dernier
    return None


# Le son à écouter : le moteur d'affichage de Linux ne lit pas le MP3
HEARD = ("audio/ogg", "-c:a", "libopus", "-b:a", "128k", "-f", "ogg")


class ExploreMixin:

    def _init_explore(self):
        self._found_pics = {}       # adresse d'une vidéo trouvée : adresse de sa miniature
        self._heard = {}            # extraits déjà écoutés
        self._lists = {}            # titres des playlists ouvertes pendant cette session

    # ── Recherche par nom ────────────────────────────────────────────────────

    def search(self, text):
        """Vidéos YouTube qui correspondent à un nom. Les directs sont écartés : ils n'ont pas de fin."""
        text = " ".join(str(text or "").split())[:200]
        if not text:
            return {"ok": True, "items": []}
        try:
            with yt_dlp().YoutubeDL({"quiet": True, "no_warnings": True, "extract_flat": True,
                                   **self._ytdlp_cookie_opts()}) as ydl:
                res = ydl.extract_info(f"ytsearch{SEARCH_MAX}:{text}", download=False)
        except Exception as e:
            log.info("Recherche impossible : %s", str(e).splitlines()[-1] if str(e) else e)
            return {"ok": False, "text": self.t("search_fail")}
        items = []; self._found_pics = {}
        for v in (res or {}).get("entries") or []:
            if not v or not v.get("url") or v.get("live_status") in ("is_live", "is_upcoming"):
                continue
            pics = sorted((p for p in v.get("thumbnails") or [] if p.get("url")), key=lambda p: p.get("width") or 0)
            if pics: self._found_pics[v["url"]] = pics[0]["url"]
            items.append({"url": v["url"], "title": v.get("title") or "?", "duration": int(v.get("duration") or 0),
                          "author": v.get("channel") or v.get("uploader") or ""})
        return {"ok": True, "items": items}

    def search_pics(self):
        """Miniatures de la dernière recherche : {adresse de la vidéo: image}."""
        from PIL import Image
        def one(pair):
            try:
                with Image.open(BytesIO(_download(pair[1], 6))) as im:
                    im = im.convert("RGB"); im.thumbnail((256, 144), Image.LANCZOS)
                    buf = BytesIO(); im.save(buf, "JPEG", quality=84)
                return pair[0], data_uri(buf.getvalue())
            except (OSError, ValueError):
                return pair[0], ""
        with ThreadPoolExecutor(6) as pool:
            return dict(pool.map(one, list(self._found_pics.items())))

    # ── Écouter avant de télécharger ─────────────────────────────────────────

    def listen(self, url):
        """Dix secondes de son, prises un peu après le début : une introduction ne permet pas de reconnaître une chanson."""
        url = str(url or "")
        try:
            if url not in self._heard:
                # Le flux de lecture (m3u8) : YouTube refuse souvent les fichiers directs à ffmpeg
                with yt_dlp().YoutubeDL({"quiet": True, "no_warnings": True, "noplaylist": True, "format": "ba[protocol*=m3u8]/ba/b[protocol*=m3u8]/b",
                                         **self._ytdlp_cookie_opts()}) as ydl:
                    info = ydl.extract_info(url, download=False)
                headers = "".join(f"{k}: {v}\r\n" for k, v in (info.get("http_headers") or {}).items())
                r = subprocess.run([FFMPEG_EXE, "-v", "error", "-nostdin", *(["-headers", headers] if headers else []),
                                    "-ss", str(int(min((info.get("duration") or 0) * .3, 60))), "-i", info["url"], "-t", "10", "-vn", "-ac", "2",
                                    *HEARD[1:], "pipe:1"], capture_output=True, timeout=30, **NO_WINDOW)
                if len(r.stdout) < 4000: raise OSError(r.stderr.decode("utf-8", "replace")[-300:] or "aucun son")
                if len(self._heard) >= 12: del self._heard[next(iter(self._heard))]
                self._heard[url] = data_uri(r.stdout, HEARD[0])
        except Exception as e:
            log.info("Écoute impossible : %s", str(e).splitlines()[-1] if str(e) else e)
            return {"ok": False, "text": self.t("listen_fail")}
        return {"ok": True, "sound": self._heard[url]}

    # ── Titres d'une playlist ────────────────────────────────────────────────

    def _remember_list(self, url, entries):
        """entries : liste brute de yt-dlp. Le numéro d'un titre est sa place dans la playlist (1 = premier)."""
        if len(self._lists) >= 10: del self._lists[next(iter(self._lists))]
        self._lists[cache_key(url)] = [
            {"i": i, "title": e.get("title") or e.get("url") or "?", "duration": int(e.get("duration") or 0)}
            for i, e in enumerate(entries, 1) if e]

    def playlist_items(self, url):
        if cache_key(url) not in self._lists:
            self._fetch_info(url)
        return self._lists.get(cache_key(url), [])

    # ── Images le long de la vidéo ───────────────────────────────────────────

    def film_sheet(self, url, number):
        """Une planche d'images, toujours à sa taille complète (la dernière est souvent coupée par YouTube)."""
        film = self._cached_info(url).get("film") or {}
        if not 0 <= int(number) < len(film.get("sheets") or []):
            return ""
        from PIL import Image
        try:
            raw = _download(film["sheets"][int(number)])
            with Image.open(BytesIO(raw)) as im:
                full = (film["w"] * film["cols"], film["h"] * film["rows"])
                if im.size != full:
                    page = Image.new("RGB", full); page.paste(im.convert("RGB"), (0, 0))
                    buf = BytesIO(); page.save(buf, "JPEG", quality=85); raw = buf.getvalue()
            return data_uri(raw)
        except (OSError, ValueError) as e:
            log.info("Images de la vidéo indisponibles : %s", e)
            return ""
