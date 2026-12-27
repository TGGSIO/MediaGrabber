"""Mises à jour de yt-dlp et de l'application."""

import sys
import threading
import time
import webbrowser

from .. import app_update, ytdlp_update
from ..logs import log
from ..storage import typed
from ..utils import is_installed_copy
from ..version import VERSION


class UpdatesMixin:

    def _init_updates(self):
        self._update_state = {"text": "", "kind": "idle", "offer": None}
        self._update_checking = False; self._release = None; self._installing = False

    def _versions(self):
        try: engine = ytdlp_update.current_version()
        except Exception: engine = "?"
        return {"app": VERSION, "engine": engine, "engine_updated": ytdlp_update.is_updated()}

    def _set_update(self, text, kind="idle", offer=None):
        self._update_state = {"text": text, "kind": kind, "offer": offer}
        self.emit("update", self._update_state)

    def check_updates(self, manual=False):
        if self._update_checking or self._installing:
            return False
        self._update_checking = True
        if manual: self._set_update(self.t("u_checking"), "work")
        threading.Thread(target=self._check_work, args=(manual,), daemon=True, name="update-check").start()
        return True

    def _check_work(self, manual=False):
        new_engine = rel = None; errors = []
        # yt-dlp : deux fois par jour suffisent. L'application : à chaque fois.
        engine = manual or abs(time.time() - self._config.get("last_update_check", 0)) > 12 * 3600       # abs : horloge du PC reculée
        try:
            try:
                if engine: new_engine = ytdlp_update.check_and_download()
            except Exception as e:
                log.warning("Mise à jour yt-dlp impossible : %s", e); errors.append(f"yt-dlp : {e}")
            if app_update.enabled():
                try:
                    rel = app_update.latest_release()
                except Exception as e:
                    log.warning("Vérification de version impossible : %s", e); errors.append(f"MediaGrabber : {e}")
            if engine and not errors:
                self._save_config(last_update_check=time.time())
        finally:
            self._update_checking = False
        if new_engine:
            self._log(self.t("u_engine_ready").format(v=new_engine))
        if rel:
            self._release = rel
            self._set_update(self.t("u_new").format(v=rel["version"]), "ok", {**self._offer(rel), "quiet": not manual and self._refused_lately(rel)})
        elif new_engine:
            self._set_update(self.t("u_engine_ready").format(v=new_engine), "ok")
        elif errors:
            self._set_update(self.t("u_failed").format(msg=" ; ".join(errors))[:200], "error")
        else:
            self._set_update(self.t("u_ok"), "ok")

    def _offer(self, rel):
        can = bool(getattr(sys, "frozen", False) and is_installed_copy() and rel.get("asset_url"))
        return {"version": rel["version"], "install": can}

    def update_later(self):
        """« Plus tard » : cette version ne sera plus annoncée pendant une semaine."""
        if self._release:
            self._save_config(update_later={"version": self._release["version"], "time": time.time()})
        return {"ok": True}

    def _refused_lately(self, rel):
        last = typed(self._config.get("update_later"), {"time": (int, float)})
        return (last.get("version") == rel["version"]
                and 0 <= time.time() - last.get("time", 0) < 7 * 86400)

    def update_accept(self):
        """Installe la nouvelle version, ou ouvre sa page si cette copie ne peut pas s'installer seule."""
        rel = self._release
        if not rel:
            return {"ok": False}
        if self.busy():                     # ne jamais fermer l'app en plein travail
            return self._refused("u_busy")
        if not self._offer(rel)["install"]:
            webbrowser.open(rel["page"]); return {"ok": True}
        self._installing = True
        threading.Thread(target=self._install_work, args=(rel,), daemon=True, name="app-update").start()
        return {"ok": True}

    def _install_work(self, rel):
        shown = [-1]
        def progress(p):
            pct = int(p * 100)
            if pct != shown[0]:
                shown[0] = pct; self._set_update(self.t("u_downloading").format(pct=pct), "work")
        try:
            path = app_update.download_installer(rel, progress)
            while self.busy() and not self.closing.is_set():
                time.sleep(1)               # un téléchargement a été lancé entre-temps
            app_update.run_installer(path)
            time.sleep(0.5); self.host.close()
        except Exception as e:
            log.exception("Échec de la mise à jour")
            self._installing = False
            self._set_update(self.t("u_failed").format(msg=e)[:200], "error", self._offer(rel))
