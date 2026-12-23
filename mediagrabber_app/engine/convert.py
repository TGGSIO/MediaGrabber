"""Convertir des fichiers avec ffmpeg."""

import itertools
import os
import re
import subprocess
import threading

from ..i18n import CONV_FMTS
from ..logs import log
from ..paths import FFMPEG_EXE, MEDIA_EXTS, NO_WINDOW
from ..utils import list_media, open_in_explorer


def _seconds(h, m, s):
    return int(h) * 3600 + int(m) * 60 + float(s)


class ConvertMixin:

    def _init_convert(self):
        self._conv_files = []; self._conv_ids = itertools.count(1); self._conv_lock = threading.RLock()
        self._conv_running = False; self._conv_cancel = threading.Event(); self._conv_proc = None
        self._conv_result = None; self._conv_log_lines = []

    def _convert_state(self):
        with self._conv_lock:
            return {"files": [dict(f) for f in self._conv_files], "running": self._conv_running,
                    "result": self._conv_result, "log": list(self._conv_log_lines),
                    "format": self._conv_format(), "formats": CONV_FMTS,
                    "folder": self._folder_name(self._conv_folder)}

    def _conv_emit(self):
        self.emit("convert", self._convert_state())

    def _conv_format(self):
        f = self._config.get("conv_format", "MP3")
        return f if f in CONV_FMTS else "MP3"

    def conv_add(self, paths):
        """Ajoute des fichiers ou le contenu d'un dossier. Renvoie le nombre ajouté."""
        files = []
        for p in paths:
            files += sorted(list_media(p)) if os.path.isdir(p) else [p]
        added = 0
        with self._conv_lock:
            if self._conv_running:
                return 0
            if self._conv_result:              # liste précédente déjà convertie : on repart à neuf
                self._conv_files = []; self._conv_result = None
            known = {os.path.normcase(f["path"]) for f in self._conv_files}
            for p in files:
                p = os.path.normpath(p)
                if os.path.isfile(p) and p.lower().endswith(MEDIA_EXTS) and os.path.normcase(p) not in known:
                    known.add(os.path.normcase(p)); added += 1
                    self._conv_files.append({"id": next(self._conv_ids), "path": p, "name": os.path.basename(p),
                                             "size": os.path.getsize(p), "status": "pending", "value": 0})
        self._conv_emit()
        return added

    def _conv_picked(self, paths):
        if not paths:
            return {"ok": True, "added": 0}
        n = self.conv_add(paths)
        return {"ok": True, "added": n} if n else self._refused("conv_none")

    def conv_pick(self):
        return self._conv_picked(self.host.pick_files(
            self.t("conv_files"), [(self.t("conv_types"), tuple("*" + e for e in MEDIA_EXTS)),
                                   (self.t("all_files"), ("*.*",))], multiple=True))

    def conv_pick_folder(self):
        d = self.host.pick_folder()
        return self._conv_picked([d] if d else [])

    def conv_remove(self, file_id):
        with self._conv_lock:
            if not self._conv_running:
                self._conv_files = [f for f in self._conv_files if f["id"] != file_id]
        self._conv_emit(); return True

    def conv_clear(self):
        with self._conv_lock:
            if not self._conv_running:
                self._conv_files = []; self._conv_result = None
        self._conv_emit(); return True

    def conv_set_format(self, fmt):
        if fmt in CONV_FMTS: self._save_config(conv_format=fmt)
        return self._conv_format()

    def conv_choose_folder(self):
        f = self.host.pick_folder(self._conv_folder)
        if f:
            self._conv_folder = f; self._save_config(conv_folder=f)
        return self._folder_name(self._conv_folder)

    def conv_open(self):
        open_in_explorer(self._conv_folder); return True

    def _conv_dest(self, src, ext, taken):
        """Chemin d'arrivée : jamais le fichier de départ, jamais deux fois le même."""
        base = os.path.splitext(os.path.basename(src))[0]
        dst = os.path.join(self._conv_folder, f"{base}.{ext}")
        same = lambda a, b: os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))
        if same(dst, src):
            # ffmpeg écraserait le fichier pendant qu'il le lit
            dst = os.path.join(self._conv_folder, f"{base}_converted.{ext}")
        n = 2
        while os.path.normcase(dst) in taken:      # a.mp4 et a.mkv vers a.mp3
            dst = os.path.join(self._conv_folder, f"{base} ({n}).{ext}"); n += 1
        taken.add(os.path.normcase(dst))
        return dst

    def conv_start(self):
        with self._conv_lock:
            if self._conv_running:
                return {"ok": True}
            if not self._conv_files:
                return self._refused("conv_none")
            if not self._ffmpeg:
                return self._refused("no_ffmpeg")
            self._conv_running = True; self._conv_result = None; self._conv_cancel.clear()
            for f in self._conv_files:
                f.update(status="pending", value=0, error="")
            jobs = list(self._conv_files)
        os.makedirs(self._conv_folder, exist_ok=True)
        threading.Thread(target=self._conv_worker, args=(jobs, self._conv_format().lower()),
                         daemon=True, name="convert").start()
        self._conv_emit()
        return {"ok": True}

    def conv_cancel(self):
        self._conv_cancel.set()
        proc = self._conv_proc
        if proc and proc.poll() is None:
            try: proc.kill()
            except OSError: pass
        return True

    def _conv_log(self, msg):
        log.info("conversion | %s", msg)
        with self._conv_lock:
            self._conv_log_lines.append(msg); del self._conv_log_lines[:-200]

    def _conv_worker(self, jobs, ext):
        ok, taken = 0, set()
        try:
            for f in jobs:
                if self._conv_cancel.is_set():
                    f["status"] = "cancelled"; continue
                f["status"] = "running"; self._conv_emit()
                dst = self._conv_dest(f["path"], ext, taken)
                existed = os.path.exists(dst)
                err = self._conv_one(f, dst)
                if self._conv_cancel.is_set():
                    f["status"] = "cancelled"
                elif err is None:
                    ok += 1; f.update(status="done", value=1); self._conv_log(f"{f['name']} → {os.path.basename(dst)}")
                else:
                    f.update(status="error", error=err)
                    self._conv_log(f"{f['name']} : " + self.t("log_error").format(msg=err))
                if err is not None and not existed and os.path.exists(dst):
                    try: os.remove(dst)            # fichier incomplet
                    except OSError: pass
                self._conv_emit()
        finally:
            with self._conv_lock:
                self._conv_running = False; self._conv_proc = None
                self._conv_result = {"ok": ok, "n": len(jobs), "cancelled": self._conv_cancel.is_set()}
            self._conv_emit()

    def _conv_one(self, f, dst):
        """Convertit un fichier en suivant l'avancement. Renvoie None si réussi, sinon l'erreur."""
        try:
            proc = self._conv_proc = subprocess.Popen(
                [FFMPEG_EXE, "-nostdin", "-nostats", "-progress", "pipe:1", "-i", f["path"], "-y", dst],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
                **NO_WINDOW)
        except OSError as e:
            return str(e)
        duration, last = 0, ""
        for line in proc.stdout:
            line = line.strip()
            if not duration and (m := re.match(r"Duration: (\d+):(\d+):([\d.]+)", line)):
                duration = _seconds(*m.groups())
            elif m := re.match(r"out_time=(\d+):(\d+):([\d.]+)", line):
                if duration:
                    f["value"] = min(_seconds(*m.groups()) / duration, 1); self._conv_emit()
            elif line and not re.match(r"[\w.]+=\S*", line):
                last = line
        return None if proc.wait() == 0 else (last or self.t("error"))
