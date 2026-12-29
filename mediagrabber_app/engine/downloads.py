"""Télécharger : aperçu, file d'attente, journal, progression, presse-papier, dépôt, partage."""

import glob
import hashlib
import http.client
import itertools
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import urllib.request
from datetime import datetime
from io import BytesIO

from .. import browser, media_edit
from ..i18n import DEFAULT_FORMAT_KEY, FORMAT_KEYS, FORMATS_DATA, format_display, format_key_from_label
from ..logs import log
from ..media_info import estimate, fmt_size, parse_time, quality_summary, space_needed
from ..paths import HISTORY_FILE, INFO_CACHE, MEDIA_EXTS, NO_WINDOW, QUEUE_FILE, THUMB_DIR
from ..storage import load_json, save_json
from ..utils import cache_key, extract_domain, is_media_url, now_str, open_in_explorer
from ..ytdlp_update import load as yt_dlp
from .explore import chapters_of, data_uri as _data_uri, film_of, langs_of

HISTORY_MAX = 5000
LOG_MAX = 350
THUMB_SIZE = (640, 360)
CLIP_DEFAULT = sys.platform != "darwin"         # macOS demande une autorisation à chaque lecture du presse-papier : au choix
WAITING = ("pending", "running", "paused")      # pas encore terminé
ROOM_MIN = 50 * 1024 ** 2         # place toujours gardée libre sur le disque
OFF_DELAY = 60                     # secondes pour changer d'avis avant l'extinction
EVERYWHERE = "|partout"             # noté dans l'historique : fichier pris avec « Compatible partout »
_PICTURES = (".jpg", ".jpeg", ".png", ".webp", ".gif")


def is_playlist_url(url):
    # "watch?v=...&list=..." n'est PAS une playlist : YouTube attache un list= à presque toutes les vidéos
    u = url.lower()
    return "/playlist" in u or "/browse/" in u


def _lang(code):
    """Code de langue (fr, en-US, …), ou None s'il ne ressemble pas à un code."""
    return code if isinstance(code, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{1,19}", code) else None


def ranges(numbers):
    """[1, 2, 3, 7] -> "1-3,7" (écriture attendue par yt-dlp)."""
    out = []
    for n in sorted(set(numbers)):
        if out and out[-1][1] == n - 1: out[-1][1] = n
        else: out.append([n, n])
    return ",".join(f"{a}-{b}" if b > a else str(a) for a, b in out)


class DownloadsMixin:

    def _init_downloads(self):
        self._cancel_event = threading.Event()
        self._is_downloading = False
        self._queue = []; self._queue_lock = threading.RLock(); self._queue_ids = itertools.count(1)
        self._stop_queue = False; self._pausing = False
        self._item = {}                  # élément en cours : garde ce qu'il a déjà reçu pendant une pause
        self._last_result = None; self._item_error = None
        self._current = None              # élément affiché sur la carte
        self._result = None               # bilan de la dernière file
        self._status = {"text": "", "kind": "idle"}
        self._progress = {}
        self._log_lines = []; self._log_lock = threading.Lock()
        self._spotdl_proc = None; self._spotdl_work = None      # (dossier, fichiers déjà là, heure de départ)
        self._last_dl_path = None; self._last_dl_files = []
        self._share = None; self._share_info = None
        self._tag_songs = []; self._new_cover = None      # fiche « Corriger les infos »
        self._thumb_small = {}
        self._clip_last = ""
        self._queue_saved = None
        self._off_after = False           # éteindre l'ordinateur quand la file est finie : jamais gardé d'une fois sur l'autre
        self._off_stop = threading.Event()
        self._run_done = 0                # éléments déjà passés depuis le lancement de la file
        self._queue_restore()

    # ── Aperçu d'un lien ─────────────────────────────────────────────────────

    def _is_spotdl_url(self, url):
        # YouTube Music n'utilise pas spotDL : ses playlists passent par yt-dlp
        return "spotify.com" in url

    def _is_deezer_url(self, url):
        return "deezer.com" in url or "deezer.page.link" in url

    def _source(self, url):
        return "spotify" if self._is_spotdl_url(url) else "deezer" if self._is_deezer_url(url) else ""

    def preview(self, url):
        """Titre, miniature, durée, qualités d'un lien. `found` est faux si le site ne répond pas."""
        url = (url or "").strip()
        base = {"url": url, "site": extract_domain(url), "source": self._source(url), "found": False,
                "playlist": is_playlist_url(url), "clip": not is_playlist_url(url) and not self._source(url),
                "had": self._already(url)}
        if base["source"]:
            return base          # yt-dlp ne sait pas lire Spotify / Deezer : inutile d'attendre un échec
        everywhere = bool(self._config.get("plays_everywhere"))
        info = self._info_cache.get(cache_key(url))
        # Aperçu gardé par une ancienne version, ou direct qui s'est peut-être terminé depuis
        if not info or "langs" not in info or info.get("live") or everywhere and (info.get("q") or {}).get("sel") and "easy" not in info["q"]:
            info = self._fetch_info(url) or info
        if not info:
            return base
        live = bool(info.get("live"))
        q = info.get("q") if (info.get("q") or {}).get("h") and not live else None
        film = info.get("film") if (info.get("film") or {}).get("sheets") else None; formats = {}
        if q:
            for key in FORMAT_KEYS:
                res, size, wanted = estimate(q, key, everywhere)
                formats[key] = {"res": res, "size": size, "wanted": wanted}
        return {**base, "found": True, "title": info["title"], "author": info.get("author", ""),
                "duration": info.get("duration", 0), "count": info.get("count"),
                "live": live, "langs": info.get("langs") or [],
                "clip": base["clip"] and not info.get("count") and not live, "chapters": info.get("chapters") or [],
                "film": {k: v for k, v in film.items() if k != "sheets"} | {"sheets": len(film["sheets"])} if film else None,
                "best": (everywhere and formats["fmt_mp4_best"]["res"] or f"{q['h'][0][0]}p") if q else "", "formats": formats, "everywhere": everywhere, "thumb": self._thumb_big(url)}

    def _fetch_info(self, url):
        try:
            with yt_dlp().YoutubeDL({"quiet": True, "no_warnings": True, "noplaylist": not is_playlist_url(url),
                                   "extract_flat": "in_playlist", **self._ytdlp_cookie_opts()}) as ydl:
                info = ydl.extract_info(url, download=False)
                q = quality_summary(info, ydl) if info and "entries" not in info else None
        except Exception as e:
            log.info("Aperçu impossible pour %s : %s", url, str(e).splitlines()[-1] if str(e) else e)
            return None
        if not info:
            return None
        if "entries" in info:
            raw = list(info.get("entries") or []); entries = [e for e in raw if e]
            self._remember_list(url, raw)
            first = entries[0] if entries else {}
            thumb_url = first.get("thumbnail") or ((first.get("thumbnails") or [{}])[-1].get("url", ""))
            data = {"title": info.get("title") or "Playlist", "count": len(entries)}
        else:
            thumb_url = info.get("thumbnail", "")
            data = {"title": info.get("title") or "?", "duration": int(info.get("duration") or 0),
                    "chapters": chapters_of(info), "live": bool(info.get("is_live"))}
        data["film"] = film_of(info) if "entries" not in info else None
        data["langs"] = langs_of(info)
        data["author"] = info.get("uploader") or info.get("channel") or ""
        return self._remember(url, data, thumb_url, q)

    def _remember(self, url, data, thumb_url, q=None):
        """Garde un aperçu (200 au plus) et sa miniature sur le disque."""
        data = {**data, "q": q, "thumb_path": None, "cached_at": datetime.now().isoformat()}
        if thumb_url:
            from PIL import Image, ImageOps
            try:
                with urllib.request.urlopen(thumb_url, timeout=6) as r:
                    pil = Image.open(BytesIO(r.read())).convert("RGB")
                # Recadrée au centre : avant, une image carrée était étirée
                pil = ImageOps.fit(pil, THUMB_SIZE, Image.LANCZOS)
                path = os.path.join(THUMB_DIR, hashlib.md5(cache_key(url).encode()).hexdigest() + ".jpg")
                pil.save(path, "JPEG", quality=86); data["thumb_path"] = path
            except (OSError, ValueError, http.client.HTTPException, Image.DecompressionBombError):
                pass
        with self._queue_lock:
            self._info_cache[cache_key(url)] = data
            while len(self._info_cache) > 200:
                del self._info_cache[next(iter(self._info_cache))]
            save_json(INFO_CACHE, dict(self._info_cache))
        return data

    def _cached_info(self, url):
        key = cache_key(url)
        # "v2|" : aperçus gardés par la version 2.x, encore utiles pour les miniatures
        return self._info_cache.get(key) or self._info_cache.get("v2|" + key.split("|", 1)[1]) or {}

    def _thumb_big(self, url):
        try:
            with open(self._cached_info(url).get("thumb_path") or "", "rb") as f:
                return _data_uri(f.read())
        except (OSError, ValueError):
            return ""

    def thumbs(self, urls, big=False):
        """Miniatures pour les listes : {adresse: image} (vide si inconnue)."""
        if big:
            return {u: self._thumb_big(str(u)) for u in list(urls)[:3]}
        from PIL import Image, ImageOps
        out = {}
        for url in list(urls)[:300]:
            path = self._cached_info(str(url)).get("thumb_path") or ""
            if path not in self._thumb_small:
                small = ""
                if path:
                    try:
                        buf = BytesIO()
                        with Image.open(path) as im:
                            im.draft("RGB", (288, 162))      # lue directement en petit : trois fois plus rapide
                            ImageOps.fit(im.convert("RGB"), (144, 81), Image.LANCZOS).save(buf, "JPEG", quality=82)
                        small = _data_uri(buf.getvalue())
                    except (OSError, ValueError):
                        pass
                self._thumb_small[path] = small
            out[url] = self._thumb_small[path]
        return out

    # ── Journal / état / progression ─────────────────────────────────────────

    def _log(self, msg):
        msg = msg.strip()
        if not msg:
            return
        log.info("journal | %s", msg)      # part aussi dans le rapport d'erreur
        with self._log_lock:
            self._log_lines.append(msg)
            del self._log_lines[:-LOG_MAX]
        self.emit("log", msg)

    def log_clear(self):
        with self._log_lock:
            self._log_lines.clear()
        return True

    def _set_status(self, text, kind="work"):
        """kind : idle, work, ok, warn, error."""
        self._status = {"text": text, "kind": kind}
        self.emit("status", self._status)

    def _set_progress(self, **values):
        """value : 0 à 1, ou None si on ne peut pas savoir. done/total en octets, speed en octets/s, eta en s."""
        self._progress = {**self._progress, **values}
        self.emit("progress", self._progress)
        self._show_taskbar()

    def _show_taskbar(self):
        """Avancement de toute la file sur l'icône de la barre Windows."""
        if not self._is_downloading:
            return self.host.taskbar(None)
        value, left = self._progress.get("value"), len(self._queue_pending()) + 1
        if value is None and not self._run_done:
            return self.host.taskbar(-1)
        self.host.taskbar(min(1.0, (self._run_done + (value or 0)) / (self._run_done + left)))

    def _progress_reset(self):
        self._progress = {"value": None, "done": 0, "total": 0, "speed": 0, "eta": None, "index": 0, "count": 0,
                          "live": False, "elapsed": 0}
        self.emit("progress", self._progress)
        self._show_taskbar()

    def _say_stopped(self):
        text = self.t("paused" if self._pausing else "cancelled")
        self._log(text); self._set_status(text, "idle")

    def _fail(self, text, hint=None):
        """Note l'échec de l'élément en cours : journal, conseil, carte."""
        self._item_error = {"text": text, "hint": hint or ""}
        self._log(self.t("log_error").format(msg=text))
        if hint: self._log(hint)
        self._set_status(self.t("error"), "error")

    # ── Historique (appelé par les téléchargements) ──────────────────────────

    def _history_add(self, title, url, fmt_label, folder, save=True, files=None):
        """files : {nom du fichier: vidéo}, pour reconnaître plus tard ce qui est déjà là."""
        entry = {"title": title, "url": url, "format": fmt_label, "folder": folder, "date": now_str()}
        if files: entry["files"] = files
        with self._history_lock:
            self._history.insert(0, entry)
            del self._history[HISTORY_MAX:]
            if save: save_json(HISTORY_FILE, list(self._history))
        if save: self.emit("history")

    def _same_file(self, path, vid, url, fmt_label, playlist):
        """Ce fichier est-il déjà cette vidéo, dans ce format ? Sinon il est à une autre, ou à l'utilisateur : ne pas y toucher."""
        folder, name = os.path.split(path); folder = os.path.normcase(os.path.normpath(folder)); key = cache_key(url)
        same_format = lambda e: e.get("format") == fmt_label or format_key_from_label(e.get("format")) == (format_key_from_label(fmt_label) or 0)
        for e in self._history_copy():
            if os.path.normcase(os.path.normpath(str(e.get("folder") or "."))) != folder: continue
            files = e.get("files")
            if isinstance(files, dict):
                if name in files: return files[name] == vid and same_format(e)
            elif cache_key(str(e.get("url", ""))) == key and same_format(e) and not vid.endswith(EVERYWHERE) and (not playlist or e.get("title") == os.path.splitext(name)[0]):
                return True             # noté par une version d'avant 2.6.4
        return False

    def _already(self, url):
        """Dernier téléchargement de ce lien d'après l'historique, ou None. Une playlist a déjà sa synchro."""
        if not url or is_playlist_url(url):
            return None
        key = cache_key(url)
        for e in self._history_copy():
            if cache_key(str(e.get("url", ""))) == key:
                folder = str(e.get("folder", ""))
                return {"date": str(e.get("date", ""))[:10], "format": format_display(e.get("format"), self._lang),
                        "folder": folder if os.path.isdir(folder) else ""}
        return None

    def _history_save(self):
        with self._history_lock:
            save_json(HISTORY_FILE, list(self._history))
        self.emit("history")

    # ── File d'attente ───────────────────────────────────────────────────────
    # Les éléments passent un par un. Le format est figé à l'ajout : on peut
    # donc mettre un MP3 puis un MP4 à la suite.

    def _queue_pending(self):
        return [q for q in self._queue if q["status"] == "pending"]

    def _queue_has(self, url, clip=None, items=None, lang=None):
        """Déjà en attente ? Un autre extrait, d'autres titres ou une autre langue du même lien ne sont pas des doublons."""
        return any((q["url"], q["clip"], q["items"], q["lang"]) == (url, clip, items, lang) and q["status"] in WAITING
                   for q in self._queue)

    def _can_pause(self, q):
        """Un extrait est découpé pendant qu'il arrive : il ne peut que recommencer."""
        return not q["clip"]

    def _queue_item_public(self, q):
        info = self._cached_info(q["url"])
        return {"id": q["id"], "url": q["url"], "title": q.get("title") or info.get("title") or "",
                "author": info.get("author", ""), "site": extract_domain(q["url"]), "format": self._item_label(q),
                "audio": q["audio"], "clip": q["clip"], "picked": len(q["items"] or ()), "lang": q["lang"],
                "pause": self._can_pause(q), "at": q.get("at"), "status": q["status"], "error": q.get("error")}

    def _item_label(self, q):
        return q["fmt_label"] if not q["fmt_key"] else self.t(q["fmt_key"])

    def _emit_queue(self):
        self.emit("queue", self._queue_state())
        self._queue_save()

    # La file est gardée sur le disque : ce qui n'est pas terminé revient à la prochaine ouverture.

    def _queue_save(self):
        with self._queue_lock:
            if self.closing.is_set():       # en fermant, l'élément en cours passe à « annulé » : on garde la file d'avant
                return
            keep = [{"url": q["url"], "fmt_key": q["fmt_key"], "clip": q["clip"], "items": q["items"], "lang": q["lang"], "everywhere": q["everywhere"],
                     "paused": q["status"] == "paused",
                     "title": q.get("title") or self._cached_info(q["url"]).get("title") or "",
                     "error": q.get("error") if q["status"] == "error" else None,
                     "temp": sorted(p for p in list(q.get("temp") or ()) if p.endswith(".part"))}
                    for q in self._queue if q["status"] in (*WAITING, "error")]
            if keep != self._queue_saved:
                save_json(QUEUE_FILE, keep); self._queue_saved = keep

    def _queue_restore(self):
        """Remet la file en attente, sans rien lancer. Une ligne illisible est ignorée."""
        saved = load_json(QUEUE_FILE, [])
        for s in saved if isinstance(saved, list) else []:
            try:
                clip, items = s.get("clip"), s.get("items")
                clip = (float(clip[0]), None if clip[1] is None else float(clip[1])) if clip else None
                key = s.get("fmt_key") if s.get("fmt_key") in FORMAT_KEYS else self._current_format_key()
                if not re.match(r"https?://\S+$", s["url"]): continue
                item, err = self._make_item(s["url"], key, clip, [int(i) for i in items] if items else None, _lang(s.get("lang")),
                                            check=False)        # l'ouverture de la fenêtre n'attend pas la réponse de ffmpeg
                if err: continue
                item["everywhere"] = bool(s.get("everywhere"))
                if s.get("paused"): item["status"] = "paused"
                item["title"] = str(s.get("title") or "")
                item["temp"] = {p for p in s.get("temp") or () if isinstance(p, str) and p.endswith(".part")}
                if s.get("error"):
                    item["status"] = "error"
                    item["error"] = {"text": str(s["error"].get("text", "")), "hint": str(s["error"].get("hint", ""))}
                self._queue.append(item)
            except (AttributeError, KeyError, IndexError, TypeError, ValueError):
                log.warning("File d'attente : ligne ignorée")

    def _queue_state(self):
        with self._queue_lock:
            return {"items": [self._queue_item_public(q) for q in self._queue[-200:]],
                    "current": self._current, "busy": self._is_downloading, "result": self._result, "off": self._off_after}

    def _download_state(self):
        with self._log_lock:
            lines = list(self._log_lines)
        return {"queue": self._queue_state(), "status": self._status, "progress": self._progress,
                "log": lines, "share": self._share_info}

    def _make_item(self, url, fmt_key, clip, items=None, lang=None, check=True):
        """(élément, None) ou (None, code d'erreur)."""
        fmt = FORMATS_DATA[fmt_key]; label = self.t(fmt_key)
        if self._is_spotdl_url(url):
            if check and self._no_spotdl():
                return None, "sp_intel"
            if not self._config.get("spotify_client_id"):
                return None, "spot_no_key"
            fmt_key, label, fmt = None, "MP3 (Spotify)", FORMATS_DATA["fmt_mp3_320"]
        elif check and fmt.get("audio_only") and not self._ffmpeg:
            return None, "no_ffmpeg"
        return {"id": next(self._queue_ids), "url": url, "fmt_key": fmt_key, "fmt_label": label, "fmt": fmt,
                "audio": bool(fmt.get("audio_only")), "clip": clip, "items": items, "lang": lang, "status": "pending",
                "everywhere": bool(self._config.get("plays_everywhere"))}, None

    def _queue_add(self, urls, clip=None, fmt_key=None, items=None, lang=None):
        """Ajoute des liens (doublons ignorés). Renvoie (nombre ajouté, dernier code d'erreur)."""
        added, error, picked = 0, None, tuple(items or ())
        with self._queue_lock:
            known = {(q["url"], q["fmt_key"], q["clip"], tuple(q["items"] or ()), q["lang"]) for q in self._queue if q["status"] in WAITING}
            for url in urls:
                item, err = self._make_item(url, fmt_key or self._current_format_key(), clip, items, lang)
                if err:
                    error = err; continue
                key = (url, item["fmt_key"], clip, picked, lang)      # la même vidéo dans un autre format n'est pas un doublon
                if key in known:
                    error = error or "queue_dup"; continue
                self._queue.append(item); known.add(key); added += 1
        if added:
            self._emit_queue()
        return added, error

    def _read_clip(self, start, end):
        """(début, fin) en secondes, ou None si vide. Lève ValueError."""
        s, e = parse_time(start), parse_time(end)
        if s is None and e is None:
            return None
        s = s or 0.0
        if e is not None and e <= s:
            raise ValueError("fin avant début")
        return (s, e)

    def _refused(self, code):
        return {"ok": False, "code": code, "text": self.t(code)}

    def add(self, url, clip_start="", clip_end="", start=True, more=None, items=None, lang=None):
        """
        Boutons « Télécharger » (start) et « Ajouter à la file ».
        more : autres extraits [[début, fin], …], un fichier chacun. items : numéros choisis dans une playlist.
        lang : langue du son, si la vidéo en a plusieurs.
        """
        url = (url or "").strip()
        if not re.match(r"https?://\S+$", url):
            return self._refused("bad_link")
        try:
            clips = [self._read_clip(s, e) for s, e in [*(more or []), (clip_start, clip_end)]]
        except ValueError:
            return self._refused("clip_invalid")
        if any(clips) and (self._source(url) or is_playlist_url(url)):
            self._log(self.t("log_clip_no")); clips = [None]
        length = self._cached_info(url).get("duration") or 0
        if length and any(c and c[0] >= length for c in clips):
            return self._refused("clip_invalid")
        items = sorted({int(i) for i in items if int(i) > 0}) or None if items else None
        added, err = 0, None
        for clip in dict.fromkeys(clips):
            n, e = self._queue_add([url], clip=clip, items=items, lang=_lang(lang))
            added += n; err = e or err
        if not added and not (start and err == "queue_dup"):
            return self._refused(err)
        if start:
            self.queue_start()
        self._fill_titles([url])
        return {"ok": True}

    def _fill_titles(self, urls):
        """Cherche en arrière-plan le titre des liens ajoutés sans aperçu (quelques-uns seulement)."""
        todo = [u for u in urls if not self._source(u) and not self._cached_info(u).get("title")]
        if not todo or len(todo) > 5:
            return
        def work():
            for u in todo:
                if self.closing.is_set(): return
                if self._fetch_info(u): self._emit_queue()
        threading.Thread(target=work, daemon=True, name="titles").start()

    def _sweep(self, gone):
        """Retirés sans avoir abouti : leurs morceaux ne resteront pas dans le dossier. Seulement les fichiers créés par eux."""
        with self._queue_lock: kept = {q["url"] for q in self._queue}
        for q in gone:
            if q["status"] in ("done", "running") or q["url"] in kept: continue
            whole = {os.path.splitext(f)[0] for _, f in q.get("tracks") or ()}        # titres arrivés : on n'y touche plus
            paths = set(q.get("temp") or ()) | {s + x for s in set(q.get("raw") or ()) - whole for x in _PICTURES}
            for p in list(paths):
                if p.endswith(".part"): paths |= {p.removesuffix(".part") + ".ytdl", *glob.glob(glob.escape(p) + "-Frag*")}
            for p in paths:
                try: os.remove(p)
                except OSError: pass

    def queue_remove(self, item_id):
        with self._queue_lock:
            gone = [q for q in self._queue if q["id"] == item_id and q["status"] != "running"]
            self._queue[:] = [q for q in self._queue if q["id"] != item_id or q["status"] == "running"]
        self._sweep(gone); self._emit_queue(); return True

    def queue_clear_finished(self):
        with self._queue_lock:
            gone = [q for q in self._queue if q["status"] not in WAITING]
            self._queue[:] = [q for q in self._queue if q["status"] in WAITING]
        self._sweep(gone); self._emit_queue(); return True

    def queue_retry(self, item_id):
        with self._queue_lock:
            for q in self._queue:
                if q["id"] == item_id and q["status"] in ("error", "cancelled", "paused"):
                    if q["status"] != "paused": q.pop("tracks", None)
                    q["resumed"] = q["status"] == "paused"
                    q["status"] = "pending"; q["error"] = None
        self.queue_start() or self._emit_queue(); return True

    def queue_retry_all(self):
        """Relance tout ce qui a échoué."""
        with self._queue_lock:
            for q in self._queue:
                if q["status"] == "error":
                    q["status"] = "pending"; q["error"] = None; q.pop("tracks", None)
        self._emit_queue(); self.queue_start(); return True

    def queue_start(self):
        with self._queue_lock:
            if self._is_downloading or not self._queue_pending():
                return False
            self._is_downloading = True; self._stop_queue = False
            self._cancel_event.clear()
            self._last_dl_files = []; self._result = None; self._run_done = 0
        self.share_stop()
        self._emit_queue()
        threading.Thread(target=self._queue_runner, daemon=True, name="queue").start()
        return True

    def cancel(self):
        """Annule l'élément en cours et arrête la file (les suivants restent)."""
        return self._stop(False)

    def pause(self):
        """Comme annuler, mais l'élément garde sa place : « Reprendre » repart de ce qui est déjà reçu."""
        q = next((q for q in self._queue if q["status"] == "running"), None)
        return bool(q and self._can_pause(q) and not self._progress.get("live")) and self._stop(True)

    def _stop(self, pausing):
        if self._is_downloading:
            with self._queue_lock:
                self._pausing = pausing
                self._stop_queue = True
                self._cancel_event.set()
            self._kill_spotdl(); self._kill_clip()
        return True

    # ── Place sur le disque ──────────────────────────────────────────────────

    def _no_room(self, folder, need=0, mine=()):
        """Le message à montrer s'il n'y a pas la place, sinon None. mine : morceaux déjà reçus, qui n'en prendront pas plus."""
        try: free = shutil.disk_usage(folder).free
        except OSError: return None             # disque réseau muet : on essaie quand même
        have = 0
        for p in mine:
            try: have += os.path.getsize(p)
            except OSError: pass
        need = max(0, need - have) + ROOM_MIN
        return None if free >= need else self.t("log_no_room").format(need=fmt_size(need, self._lang), free=fmt_size(free, self._lang))

    def _check_room(self, folder, info, fmt, clip=None):
        """Avant de recevoir une vidéo. Lève NoRoom, qui arrête aussi une playlist : la suite ne tiendrait pas non plus."""
        from .ytdlp_tools import NoRoom
        if text := self._no_room(folder, space_needed(info, fmt, clip), list(self._item.get("temp") or ())):
            self._room_text = text; raise NoRoom(text)        # yt-dlp relance l'arrêt sans son texte

    # ── Éteindre l'ordinateur à la fin ───────────────────────────────────────

    def off_set(self, yes):
        if yes: self.host.allow_shutdown()
        self._off_after = bool(yes); self._emit_queue(); return self._off_after

    def off_cancel(self):
        self._off_stop.set(); self.emit("off", 0); return True

    def off_now(self):
        self._off_stop.set(); self.emit("off", 0); self.host.shutdown(); return True

    def _off_wait(self):
        """Compte à rebours, une fois tout fini. Un nouveau téléchargement l'annule ; une conversion en cours le retarde."""
        while self._conv_running:
            if self._off_stop.wait(1): return
        if self._is_downloading or self.closing.is_set(): return
        self.emit("off", OFF_DELAY)
        for _ in range(OFF_DELAY * 4):
            if self._off_stop.wait(.25): return
            if self._is_downloading or self._conv_running or self.closing.is_set(): return self.emit("off", 0)
        self.emit("off", 0); self.host.shutdown()

    def _run_item(self, item):
        url = item["url"]; self._item = item
        self.host.awake(bool(self._config.get("keep_awake", False)))
        if text := self._no_room(self._out_folder): return self._fail(text)
        more = {k: item[k] for k in ("items", "lang") if item[k]}
        self._log(self.t("log_resume" if item.get("resumed") else "log_start").format(url=url))
        if self._is_deezer_url(url):
            self._deezer_worker(url, item["fmt_label"], item["fmt"])
        elif self._is_spotdl_url(url):
            self._spotdl_worker(url)
        else:
            self._dl_worker(url, item["fmt_label"], item["fmt"], item["clip"], **more)

    def _queue_runner(self):
        files, tally = [], {"ok": 0, "bad": 0, "cancelled": 0, "paused": 0}
        item = None
        while True:
            with self._queue_lock:
                item = None if self._stop_queue else next(iter(self._queue_pending()), None)
                if item is None:
                    # Sous le verrou : un lien ajouté au même instant relancera bien la file
                    self._is_downloading = False
                    break
                item["status"] = "running"; self._current = item["id"]
                self._cancel_event.clear(); self._pausing = False      # sous le verrou : un « Annuler » au même instant n'est pas perdu
            self._last_result = "error"; self._last_dl_files = []; self._item_error = None
            self._progress_reset(); self._set_status(self.t("w_prepare")); self._emit_queue()
            log.info("Téléchargement : %s [%s]", item["url"], item["fmt_label"])
            # Un lien qui échoue ne bloque pas la suite de la file
            try:
                self._run_item(item)
            except Exception as e:
                log.exception("Erreur sur %s", item["url"])
                self._fail(self.t("log_item_error").format(url=item["url"], msg=e))
            if self._cancel_event.is_set() and self._last_result != "ok":       # « Annuler » juste après la fin : le fichier est bien là
                item["status"] = "paused" if self._pausing else "cancelled"; tally[item["status"]] += 1
                item["at"] = self._progress.get("value") if self._pausing else None
            elif self._last_result == "ok":
                item["status"] = "done"; tally["ok"] += 1; item.pop("tracks", None)
                for p in [p for p in item.pop("temp", None) or () if p.endswith(".part") and os.path.isfile(p)]:      # repris sous un autre nom
                    try: os.remove(p)
                    except OSError: pass
            else:
                item["status"] = "error"; tally["bad"] += 1
                item["error"] = self._item_error or {"text": self.t("log_no_file"), "hint": ""}
            self._run_done += 1
            log.info("→ %s : %s", item["url"], item["status"])
            files.extend(self._last_dl_files)
        self._last_dl_files = [f for f in files if os.path.isfile(f)]
        self._result = {**tally, "files": len(self._last_dl_files),
                        "bytes": sum(os.path.getsize(f) for f in self._last_dl_files),
                        "songs": len(self._songs())}
        self.host.awake(False)
        off, self._off_after = self._off_after and not self._stop_queue, False
        self._show_taskbar()
        self._emit_queue()
        if off and not self._is_downloading:
            self._off_stop.clear(); threading.Thread(target=self._off_wait, daemon=True, name="off").start()

    def _finish_ok(self, out_folder, files):
        """À appeler par un téléchargement réussi."""
        self._last_result = "ok"
        self._last_dl_path = out_folder
        self._last_dl_files = [f for f in files if os.path.isfile(f)]

    def _kill_spotdl(self):
        """Arrête spotDL ET ses sous-programmes (ffmpeg compris)."""
        proc = self._spotdl_proc
        if not proc or proc.poll() is not None:
            return
        if sys.platform != "win32":
            try: os.killpg(proc.pid, signal.SIGKILL)
            except OSError: pass
        else:
            try:
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                               capture_output=True, timeout=3, **NO_WINDOW)
            except (OSError, subprocess.TimeoutExpired):
                pass
        try: proc.kill()
        except OSError: pass

    # ── Import d'une liste, dépôt sur la fenêtre ─────────────────────────────

    @staticmethod
    def _links_in_file(path):
        with open(path, encoding="utf-8", errors="ignore") as f:
            return [s for line in f if (s := line.strip().lstrip("\ufeff")).startswith(("http://", "https://"))]

    def import_list(self):
        """Ouvre un .txt (un lien par ligne) et lance tout."""
        picked = self.host.pick_files(self.t("import_dialog"), [(self.t("text_file"), ("*.txt",)),
                                                                (self.t("all_files"), ("*.*",))])
        if not picked:
            return {"ok": False, "code": "none"}
        try:
            urls = self._links_in_file(picked[0])
        except OSError as e:
            return {"ok": False, "code": "file", "text": str(e)}
        added, err = self._queue_add(urls)
        if not added:
            return self._refused(err if err in ("spot_no_key", "sp_intel", "no_ffmpeg") else "import_empty")
        self._log(self.t("log_import").format(name=os.path.basename(picked[0]), n=added))
        self.queue_start(); self._fill_titles(urls)
        return {"ok": True, "text": self.t("imported").format(n=added)}

    def drop(self, paths=(), text=""):
        """Liens, fichiers .txt ou fichiers à convertir lâchés sur la fenêtre."""
        urls = [w for w in (text or "").split() if w.startswith(("http://", "https://"))]
        media = []
        for p in paths:
            if not os.path.isfile(p):
                if os.path.isdir(p): media.append(p)
            elif p.lower().endswith(".txt"):
                try: urls += self._links_in_file(p)
                except OSError: pass
            elif p.lower().endswith(MEDIA_EXTS):
                media.append(p)
        urls = list(dict.fromkeys(urls))
        res = {"links": 0, "files": 0, "text": ""}
        if urls:
            res["links"], err = self._queue_add(urls)
            if res["links"]:
                res["text"] = self.t("imported").format(n=res["links"]) if res["links"] > 1 else self.t("queue_added")
                if self._config.get("dnd_autostart", True): self.queue_start()
                self._fill_titles(urls)
            else:
                res["text"] = self.t(err)
        if media:
            res["files"] = self.conv_add(media)
        if (urls or paths) and not res["links"] and not res["files"] and not res["text"]:
            res["text"] = self.t("conv_none")
        self.emit("dropped", res)
        return res

    # ── Dossiers ─────────────────────────────────────────────────────────────

    def choose_folder(self):
        f = self.host.pick_folder(self._out_folder)
        if f:
            self._out_folder = f; self._save_config(out_folder=f)
        return self._folder_name(self._out_folder)

    def _folder_name(self, path):
        return {"path": os.path.normpath(path), "name": os.path.basename(os.path.normpath(path)) or path}

    def set_format(self, key):
        self._save_config(format_key=key if key in FORMAT_KEYS else DEFAULT_FORMAT_KEY)
        return self._config["format_key"]

    def open_result(self):
        """Ouvre le dossier d'arrivée (montre le fichier s'il n'y en a qu'un)."""
        files = self._last_dl_files         # un téléchargement qui démarre au même instant vide cette liste
        if len(files) == 1 and os.path.isfile(files[0]):
            open_in_explorer(files[0])
        else:
            open_in_explorer(self._last_dl_path or self._out_folder)
        return True

    # ── Titre, artiste et pochette des chansons reçues ───────────────────────

    def _songs(self):
        return [f for f in self._last_dl_files if f.lower().endswith(media_edit.TAGGED)]

    def tags_read(self, i=None):
        """Sans numéro : ouvre la fiche. Sa liste ne bouge plus ensuite, même si un autre téléchargement se termine."""
        if i is None: i = 0; self._tag_songs = self._songs()
        songs = self._tag_songs; self._new_cover = None
        try:
            title, artist, pic = media_edit.read_tags(songs[int(i)])
            cover = _data_uri(media_edit.as_jpeg(pic, 320)) if pic else ""
        except Exception:
            log.exception("Lecture des infos"); return self._refused("edit_fail")
        return {"ok": True, "i": int(i), "files": [os.path.splitext(os.path.basename(f))[0] for f in songs[:500]],
                "title": title, "artist": artist, "cover": cover}

    def tags_cover(self):
        """L'image choisie est gardée jusqu'à l'enregistrement."""
        picked = self.host.pick_files(self.t("edit_cover"), [(self.t("edit_pics"), tuple("*" + e for e in _PICTURES))])
        if not picked: return {"ok": False, "code": "none"}
        try:
            with open(picked[0], "rb") as f: self._new_cover = media_edit.as_jpeg(f.read())
        except Exception:
            log.exception("Image choisie"); return self._refused("edit_fail")
        return {"ok": True, "cover": _data_uri(media_edit.as_jpeg(self._new_cover, 320))}

    def tags_save(self, i, title, artist):
        try:
            media_edit.write_tags(self._tag_songs[int(i)], str(title or "").strip()[:300], str(artist or "").strip()[:300], self._new_cover)
        except Exception:
            log.exception("Écriture des infos"); return self._refused("edit_fail")
        self._new_cover = None
        return {"ok": True, "text": self.t("edit_ok")}

    # ── Partage vers le téléphone ────────────────────────────────────────────

    def share_start(self):
        import qrcode
        from ..share import LocalShare
        share = LocalShare(self._last_dl_files)
        if not share.has_files:
            return self._refused("qr_none")
        self.share_stop()    # un seul partage à la fois
        try:
            url = share.start()
        except OSError as e:
            return {"ok": False, "code": "share", "text": str(e)}
        self._share = share
        qr = qrcode.QRCode(box_size=8, border=1); qr.add_data(url); qr.make(fit=True)
        buf = BytesIO(); qr.make_image(fill_color="black", back_color="white").convert("RGB").save(buf, "PNG")
        self._share_info = {"ok": True, "url": url, "image": _data_uri(buf.getvalue(), "image/png"),
                            "files": len(self._last_dl_files)}
        return self._share_info

    def share_stop(self):
        share, self._share, self._share_info = self._share, None, None
        if share:
            try: share.stop()
            except OSError: pass
        return True

    # ── Presse-papier ────────────────────────────────────────────────────────

    def paste(self):
        return (self.host.clipboard_text() or "").strip()

    def _clip_watch(self):
        """Un nouveau lien copié, ou envoyé par le navigateur ? Ce qui était copié avant le lancement est ignoré."""
        seq = self.host.clipboard_seq(); self._clip_last = self.paste() if self._config.get("clipboard_watch", CLIP_DEFAULT) else ""
        while not self.closing.wait(0.4):
            try:
                self._browser_check()
                new = self.host.clipboard_seq()
                if new != seq:
                    seq = new; self._clip_check()
            except Exception:
                log.exception("Presse-papier")

    def _browser_check(self):
        """Liens envoyés par l'extension : montrés dans la fenêtre, ou lancés tout de suite si on l'a demandé là-bas."""
        for url, start in browser.pick_up():
            if not start:
                self._clip_last = url; self.emit("browser", url); continue
            r = self.add(url)
            self.emit("browser_added", r if not r["ok"] else {"ok": True, "text": self.t("browser_got")})

    def _clip_check(self):
        if not self._config.get("clipboard_watch", CLIP_DEFAULT):
            return
        txt = self.paste()
        if txt == self._clip_last:
            return
        self._clip_last = txt
        if is_media_url(txt) and not self._queue_has(txt):
            self.emit("clip", {"url": txt, "site": extract_domain(txt), "had": self._already(txt)})
