"""Téléchargement Spotify via spotdl.exe."""

import base64
import json
import os
import queue
import re
import subprocess
import sys
import threading
import time
import urllib.request

from ..logs import log
from ..paths import FFMPEG_EXE, SPOTDL_EXE, NO_WINDOW
from ..utils import list_media, safe_name, send_notification

_UNITS = {"K": 1024, "M": 1048576, "G": 1073741824}


class SpotdlWorkerMixin:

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
                return json.loads(r.read()).get("name", "")
        except (OSError, ValueError, KeyError):
            return ""

    def _spotdl_worker(self, url):
        self._spotdl_proc = None
        try:
            self._spotdl_run(url)
        except Exception as e:
            log.exception("Erreur inattendue (spotdl) sur %s", url)
            self.after(0, self._log, self.t("log_error").format(msg=e))
            self.after(0, self._set_status, self.t("error"), "#e74c3c")
        finally:
            self._spotdl_proc = None
            self.after(0, self._end_dl)

    def _spotdl_run(self, url):
        cid = self._config.get("spotify_client_id", ""); sec = self._get_secret("spotify_client_secret")
        try:
            subprocess.run([SPOTDL_EXE, "--version"], capture_output=True, check=True, **NO_WINDOW)
        except (OSError, subprocess.CalledProcessError):
            self.after(0, self._log, self.t('log_error').format(msg=self.t('spot_no_spotdl')))
            self.after(0, self._set_status, self.t("error"), "#e74c3c"); return

        out_folder = self._out_folder
        pl_name = safe_name(self._spotify_collection_name(url, cid, sec))
        if pl_name:
            out_folder = os.path.join(self._out_folder, pl_name)
            os.makedirs(out_folder, exist_ok=True)
            self.after(0, self._log, self.t("log_folder").format(name=pl_name))
        before = list_media(out_folder)

        cmd = [SPOTDL_EXE, "download", url,
               "--output", os.path.join(out_folder, "{artist} - {title}.{output-ext}"),
               "--format", "mp3",
               "--ffmpeg", FFMPEG_EXE]
        if cid and sec: cmd += ["--client-id", cid, "--client-secret", sec]

        popen_kwargs = dict(stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace")
        if sys.platform == "win32":
            # CREATE_NEW_PROCESS_GROUP permet à taskkill /T de tuer ffmpeg et les sous-process
            popen_kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
        proc = subprocess.Popen(cmd, **popen_kwargs)
        self._spotdl_proc = proc
        log_lines = []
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
                self.after(0, self._log, f"  {l}")
            m = re.search(r'(\d+(?:\.\d+)?)([kKMG])B/s', l)
            if m:
                self.after(0, self._speed_tick, float(m.group(1)) * _UNITS[m.group(2).upper()])
                continue
            m2 = re.search(r'(\d+(?:\.\d+)?)([kKMG])B/', l)
            if m2:
                total_b = float(m2.group(1)) * _UNITS[m2.group(2).upper()]
                now = time.monotonic(); dt = now - last_time[0]
                if dt > 0.5:
                    bps = (total_b - last_bytes[0]) / dt
                    if bps > 0: self.after(0, self._speed_tick, bps)
                    last_bytes[0] = total_b; last_time[0] = now

        try: proc.wait(timeout=5)
        except subprocess.TimeoutExpired: self._kill_spotdl()

        if self._cancel_event.is_set():
            self.after(0, self._log, "  " + self.t("log_spotdl_cancel")); self.after(0, self._set_status, self.t("cancelled"), "#888")
            return
        if proc.returncode != 0:
            self.after(0, self._log, "  " + self.t("log_spotdl_error")); self.after(0, self._set_status, self.t("error"), "#e74c3c")
            return

        self.after(0, self._log, f"  OK  {self.t('saved_to')} {out_folder}")
        self.after(0, self._set_status, self.t("done"), "#2ecc71"); self.after(0, self._progress.set, 1.0)
        self._finish_ok(out_folder, sorted(list_media(out_folder) - before))
        send_notification("MediaGrabber", self.t("notif_done"))

        # Une entrée par chanson : spotdl écrit  Downloaded "Artiste - Titre": https://...
        # (avant : ces lignes étaient justement ignorées, et "Found 25 songs…"
        # finissait dans l'historique comme un titre)
        titles = [m.group(1) for l in log_lines if (m := re.search(r'Downloaded "(.+?)"', l))]
        for title in titles:
            self._history_add(title, url, "MP3 (spotdl)", out_folder, save=False)
        if not titles:
            self._history_add(pl_name or url.rstrip("/").split("/")[-1][:60], url, "MP3 (spotdl)", out_folder, save=False)
        self._history_save()
