"""Téléchargement Spotify via spotdl.exe."""

import base64
import json
import os
import platform
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
from http.client import HTTPException

from .. import media_edit
from ..logs import log
from ..paths import FFMPEG_EXE, SPOTDL_EXE
from ..utils import list_media, safe_name, send_notification

_UNITS = {"K": 1024, "M": 1048576, "G": 1073741824}
_TRIES = 5
_TEMP = ("~/.spotdl/temp", "~/.config/spotdl/temp")      # là où spotDL reçoit le son avant de le convertir


def _unfinished(path):
    """Un MP3 que spotDL n'a pas fini : ffmpeg y a mis sa marque, mais le titre, écrit en dernier, manque."""
    try:
        if not os.path.getsize(path): return True
        from mutagen.id3 import ID3, ID3NoHeaderError
        try: tags = ID3(path)
        except ID3NoHeaderError: return False
        return str(tags.get("TSSE", "")).startswith("Lavf") and "TIT2" not in tags
    except Exception:
        return False            # dans le doute, on garde


def _remove(path):
    for wait in (0.1, 0.4, 0):          # Windows met un instant à lâcher le fichier d'un programme arrêté
        try: os.remove(path); return
        except FileNotFoundError: return
        except OSError: time.sleep(wait)


class SpotdlWorkerMixin:

    @staticmethod
    def _no_spotdl():
        """spotDL n'existe pas pour les Mac Intel : ni une clé ni une réinstallation n'y changerait rien."""
        return sys.platform == "darwin" and platform.machine() != "arm64" and not shutil.which(SPOTDL_EXE)

    def _spotify_collection_name(self, url, cid, sec):
        """Nom d'une playlist / d'un album Spotify (pour le sous-dossier), ou ""."""
        pl_id = re.search(r'spotify\.com/(?:intl-[a-z]+/)?playlist/([A-Za-z0-9]+)', url)
        al_id = re.search(r'spotify\.com/(?:intl-[a-z]+/)?album/([A-Za-z0-9]+)', url)
        if not (pl_id or al_id) or not (cid and sec):
            return ""
        kind = "playlists" if pl_id else "albums"
        sid  = (pl_id or al_id).group(1)
        try:
            tok_req = urllib.request.Request(
                "https://accounts.spotify.com/api/token",
                data=b"grant_type=client_credentials",
                headers={"Authorization": "Basic " + base64.b64encode(f"{cid}:{sec}".encode()).decode(),
                         "Content-Type": "application/x-www-form-urlencoded"})
            with urllib.request.urlopen(tok_req, timeout=8) as r:
                tok = json.loads(r.read())["access_token"]
            meta_req = urllib.request.Request(f"https://api.spotify.com/v1/{kind}/{sid}",
                                              headers={"Authorization": f"Bearer {tok}"})
            with urllib.request.urlopen(meta_req, timeout=8) as r:
                return json.loads(r.read()).get("name") or ""
        except (OSError, ValueError, KeyError, HTTPException):
            return ""

    def _spotdl_worker(self, url):
        self._spotdl_proc = None
        try:
            self._spotdl_run(url)
        except Exception as e:
            log.exception("Erreur inattendue (spotdl) sur %s", url)
            self._fail(str(e))
        finally:
            self._spotdl_proc = None
            if self._cancel_event.is_set(): self._spotdl_tidy()

    def _spotdl_tidy(self):
        """Après un arrêt : les titres coupés en route partent, sinon la reprise les croirait déjà téléchargés."""
        work, self._spotdl_work = self._spotdl_work, None
        if not work: return
        folder, before, start = work
        for f in list_media(folder) - before:
            if f.lower().endswith(".mp3") and " - " in os.path.basename(f) and _unfinished(f): _remove(f)
        for temp in map(os.path.expanduser, _TEMP):
            for f in list_media(temp) | {os.path.join(temp, n) for n in (os.listdir(temp) if os.path.isdir(temp) else ()) if n.endswith(".part")}:
                try: ours = os.path.getmtime(f) >= start
                except OSError: continue
                if ours: _remove(f)

    def _spotdl_run(self, url):
        self._set_status(self.t("w_spotify"))
        cid = self._config.get("spotify_client_id", ""); sec = self._get_secret("spotify_client_secret")
        out_folder = self._out_folder
        pl_name = safe_name(self._spotify_collection_name(url, cid, sec))
        if pl_name:
            out_folder = os.path.join(self._out_folder, pl_name)
            os.makedirs(out_folder, exist_ok=True)
            self._log(self.t("log_folder").format(name=pl_name))
        before = list_media(out_folder); self._spotdl_work = (out_folder, before, time.time())

        cmd = [SPOTDL_EXE, "download", url,
               "--output", os.path.join(out_folder, "{artist} - {title}.{output-ext}"),
               "--format", "mp3",
               "--ffmpeg", FFMPEG_EXE]
        if cid and sec: cmd += ["--client-id", cid, "--client-secret", sec]

        popen_kwargs = dict(stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace",
                            env=dict(os.environ, COLUMNS="1000"))      # sinon spotDL coupe ses lignes à 80 lettres, titres compris
        if sys.platform == "win32":
            # CREATE_NEW_PROCESS_GROUP permet à taskkill /T de tuer ffmpeg et les sous-process
            popen_kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
        else:
            popen_kwargs["start_new_session"] = True        # pour arrêter aussi ses sous-programmes
        log_lines = []; found = [0]; got = [0]
        # YouTube refuse au hasard certaines visites (erreur 403) : relancé, spotDL en fait une neuve et saute les titres déjà là
        for attempt in range(1, _TRIES + 1):
            start = len(log_lines)
            try: proc = subprocess.Popen(cmd, **popen_kwargs)
            except OSError:
                self._fail(self.t("sp_intel" if self._no_spotdl() else "sp_missing_tool")); return
            self._spotdl_proc = proc
            last_bytes = [0]; last_time = [time.monotonic()]

            # Thread lecteur : la boucle principale peut ainsi vérifier l'annulation
            # toutes les 150 ms sans rester bloquée sur readline
            q = queue.Queue()
            def _reader():
                try:
                    for line in proc.stdout:
                        q.put(line)
                finally:
                    q.put(None)
            threading.Thread(target=_reader, daemon=True).start()

            while True:
                try:
                    line = q.get(timeout=0.15)
                except queue.Empty:
                    if self._cancel_event.is_set():
                        self._kill_spotdl(); break
                    continue
                if line is None:
                    break
                if self._cancel_event.is_set():
                    self._kill_spotdl(); break
                l = line.strip()
                if not l:
                    continue
                log_lines.append(l)
                if not re.search(r'^\s*\d+%\|', l):
                    self._log(l)
                    if (m := re.match(r'Found (\d+) songs?', l)): found[0] = int(m.group(1))
                    if (m := re.search(r'Downloaded "(.+?)"', l)):
                        got[0] += 1; self._set_status(m.group(1))
                        self._set_progress(value=min(got[0] / found[0], 1.0) if found[0] > 1 else None,
                                           index=got[0], count=found[0] if found[0] > 1 else 0)
                m = re.search(r'(\d+(?:\.\d+)?)([kKMG])B/s', l)
                if m:
                    self._set_progress(speed=float(m.group(1)) * _UNITS[m.group(2).upper()])
                    continue
                m2 = re.search(r'(\d+(?:\.\d+)?)([kKMG])B/', l)
                if m2:
                    total_b = float(m2.group(1)) * _UNITS[m2.group(2).upper()]
                    now = time.monotonic(); dt = now - last_time[0]
                    if dt > 0.5:
                        bps = (total_b - last_bytes[0]) / dt
                        if bps > 0: self._set_progress(speed=bps)
                        last_bytes[0] = total_b; last_time[0] = now

            try: proc.wait(timeout=5)
            except subprocess.TimeoutExpired: self._kill_spotdl()

            if self._cancel_event.is_set():
                self._say_stopped(); return
            refused = sum(l.startswith("AudioProviderError") for l in log_lines[start:])
            if not refused or attempt == _TRIES: break
            log.info("spotDL : %d titre(s) refusé(s), nouvel essai %d/%d", refused, attempt + 1, _TRIES)
            if self._cancel_event.wait(1): self._say_stopped(); return
        if proc.returncode != 0:
            self._fail(self.t("sp_failed")); return

        titles = [m.group(1) for l in log_lines if (m := re.search(r'Downloaded "(.+?)"', l))]
        files = sorted(list_media(out_folder) - before)
        if not files and not titles:        # spotDL se dit content même quand rien n'est arrivé
            if not refused and any(l.startswith("Skipping") for l in log_lines):
                self._log(self.t("log_uptodate")); self._set_status(self.t("log_uptodate"), "ok"); self._set_progress(value=1.0)
                self._finish_ok(out_folder, []); return
            self._fail(self.t("sp_failed")); return

        if self._config.get("same_volume", False):
            self._set_status(self.t("w_level"))
            for f in files:
                if self._cancel_event.is_set(): break
                try: media_edit.level_file(f)
                except Exception: log.exception("Réglage du volume")

        self._log(self.t("log_saved").format(folder=out_folder))
        self._set_status(self.t("st_done"), "ok"); self._set_progress(value=1.0)
        self._finish_ok(out_folder, files)
        send_notification("MediaGrabber", self.t("notif_done"))

        # Une entrée par chanson : spotdl écrit  Downloaded "Artiste - Titre": https://...
        # (avant : ces lignes étaient justement ignorées, et "Found 25 songs…"
        # finissait dans l'historique comme un titre)
        for title in titles:
            self._history_add(title, url, "MP3 (Spotify)", out_folder, save=False)
        if not titles:
            self._history_add(pl_name or url.rstrip("/").split("/")[-1][:60], url, "MP3 (Spotify)", out_folder, save=False)
        self._history_save()
