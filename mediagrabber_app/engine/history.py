"""Historique : recherche, filtres, résumé, export, suppression."""

import os
import re
from collections import Counter
from datetime import datetime, timedelta
from functools import lru_cache

from ..i18n import format_display
from ..paths import HISTORY_FILE
from ..storage import save_json
from ..utils import extract_domain, open_in_explorer

_VIDEO = ("mp4", "mkv", "avi", "webm")
_AUDIO = ("mp3", "wav", "m4a", "ogg", "flac")


@lru_cache(8192)
def parse_date(s):
    for fmt in ("%d/%m/%Y %H:%M", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt)
        except (ValueError, TypeError):
            continue
    return None


def _kind(entry):
    f = str(entry.get("format", "")).lower()
    if any(x in f for x in _VIDEO): return "video"
    if any(x in f for x in _AUDIO) or "spot" in f: return "audio"
    return ""


def _source(entry):
    both = f"{entry.get('url', '')} {entry.get('format', '')}".lower()
    if "spotify" in both or "spotdl" in both: return "spotify"
    if "deezer" in both: return "deezer"
    if "youtu" in both: return "youtube"
    return "other"


def _real_url(url):
    # Anciennes entrées Deezer Direct : "deezer/123" n'est pas une adresse valide
    return "https://www.deezer.com/track/" + url.split("/", 1)[1] if url.startswith("deezer/") else url


class HistoryMixin:

    def _history_copy(self):
        with self._history_lock:
            return [e for e in self._history if isinstance(e, dict)]

    def history(self, search="", kind="", source="", offset=0, limit=40):
        """Une page d'historique, la plus récente d'abord."""
        words = str(search or "").lower().split()
        entries = self._history_copy()
        def keep(e):
            if kind and _kind(e) != kind: return False
            if source and _source(e) != source: return False
            text = f"{e.get('title', '')} {e.get('format', '')} {e.get('url', '')}".lower()
            return all(w in text for w in words)
        found = [e for e in entries if keep(e)] if (words or kind or source) else entries
        folders, page = {}, []
        for e in found[offset:offset + limit]:
            d = parse_date(str(e.get("date"))); folder = str(e.get("folder", ""))
            if folder not in folders: folders[folder] = bool(folder) and os.path.isdir(folder)
            url = _real_url(str(e.get("url", "")))
            page.append({"key": [e.get("date"), e.get("url"), e.get("title"), e.get("format")],
                         "title": str(e.get("title") or "?"), "url": url, "site": extract_domain(url),
                         "format": format_display(e.get("format"), self._lang), "kind": _kind(e),
                         "day": d.strftime("%Y-%m-%d") if d else "", "time": d.strftime("%H:%M") if d else "",
                         "folder": folder if folders[folder] else "", "folder_name": os.path.basename(folder)})
        return {"entries": page, "found": len(found), "total": len(entries), **self._history_stats(entries)}

    def _history_stats(self, entries):
        week_ago = datetime.now() - timedelta(days=7)
        week = sum(1 for e in entries if (d := parse_date(str(e.get("date")))) is not None and d >= week_ago)
        sites = Counter(s for e in entries if (s := extract_domain(str(e.get("url", "")))) != "?")
        return {"week": week, "top": sites.most_common(1)[0][0] if sites else ""}

    def history_delete(self, key):
        with self._history_lock:
            for i, e in enumerate(self._history):
                if isinstance(e, dict) and [e.get("date"), e.get("url"), e.get("title"), e.get("format")] == list(key):
                    del self._history[i]; break
            save_json(HISTORY_FILE, list(self._history))
        return True

    def history_clear(self):
        with self._history_lock:
            self._history.clear()
            save_json(HISTORY_FILE, [])
        self.emit("history"); return True

    def history_open(self, folder):
        # Seulement un dossier présent dans l'historique : la page ne peut pas ouvrir n'importe quoi
        if any(e.get("folder") == folder for e in self._history_copy()) and os.path.isdir(folder):
            open_in_explorer(folder); return True
        return False

    def history_export(self):
        path = self.host.save_file("mediagrabber_history.csv", [("CSV", ("*.csv",)), (self.t("text_file"), ("*.txt",))])
        if not path:
            return {"ok": False, "code": "none"}
        if not re.search(r"\.\w{2,4}$", path): path += ".csv"
        def esc(s):
            s = str(s)
            if s[:1] in "=+-@": s = "'" + s       # Excel exécuterait un titre commençant par =
            return '"' + s.replace('"', '""') + '"'
        try:
            with open(path, "w", encoding="utf-8-sig", newline="") as f:
                f.write(self.t("csv_header") + "\n")
                for e in self._history_copy():
                    f.write(";".join(esc(e.get(k, "")) for k in ("date", "title", "format", "folder", "url")) + "\n")
        except OSError as ex:
            return {"ok": False, "code": "file", "text": str(ex)}
        return {"ok": True, "text": self.t("hist_exported")}
