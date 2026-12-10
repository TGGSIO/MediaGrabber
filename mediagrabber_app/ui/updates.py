"""Vérification / installation des mises à jour (yt-dlp et application)."""

import sys
import threading
import time
import webbrowser
from tkinter import messagebox

from .. import app_update, ytdlp_update
from ..logs import log
from ..paths import CONFIG_FILE
from ..storage import save_json
from ..utils import is_installed_copy
from ..version import APP_NAME, VERSION


class UpdatesMixin:

    def _versions_text(self):
        try: yv = ytdlp_update.current_version()
        except Exception: yv = "?"
        src = self.t("upd_src_updated") if ytdlp_update.active_zip else self.t("upd_src_bundled")
        txt = self.t("upd_versions").format(app=VERSION, ytdlp=yv, src=src)
        if not app_update.enabled():
            txt += "\n" + self.t("upd_no_repo")
        return txt

    def _set_update_status(self, text, color="#888"):
        if hasattr(self, "_lbl_upd_status"):
            try: self._lbl_upd_status.configure(text=text, text_color=color)
            except Exception: pass

    def _check_updates(self, manual=False):
        if getattr(self, "_update_checking", False):
            return
        self._update_checking = True
        if manual: self._set_update_status(self.t("upd_checking"), "#f0a500")

        def _work():
            new_ytdlp = rel = None; errors = []
            try:
                new_ytdlp = ytdlp_update.check_and_download()
            except Exception as e:
                log.warning("Mise à jour yt-dlp impossible : %s", e); errors.append(f"yt-dlp: {e}")
            if app_update.enabled():
                try:
                    rel = app_update.latest_release()
                except Exception as e:
                    log.warning("Vérification de version impossible : %s", e); errors.append(f"app: {e}")
            if not errors:
                self._config["last_update_check"] = time.time()
                save_json(CONFIG_FILE, self._config)
            self.after(0, self._update_check_done, manual, new_ytdlp, rel, errors)

        threading.Thread(target=_work, daemon=True, name="update-check").start()

    def _update_check_done(self, manual, new_ytdlp, rel, errors):
        self._update_checking = False
        if new_ytdlp:
            self._set_update_status(self.t("upd_ytdlp_ready").format(v=new_ytdlp), "#2ecc71")
            self._log(self.t("upd_ytdlp_ready").format(v=new_ytdlp))
        elif errors:
            self._set_update_status(self.t("upd_failed").format(msg="; ".join(errors))[:200], "#e74c3c")
        elif not rel:
            self._set_update_status(self.t("upd_uptodate"), "#2ecc71")
        if rel:
            self._offer_app_update(rel, manual)

    def _offer_app_update(self, rel, manual):
        if self._is_downloading:
            # Ne pas fermer l'app en plein téléchargement : on reproposera plus tard
            if manual: messagebox.showinfo(APP_NAME, self.t("upd_busy"))
            self.after(60_000, lambda: self._offer_app_update(rel, False))
            return
        can_install = getattr(sys, "frozen", False) and is_installed_copy() and rel.get("asset_url")
        if can_install:
            if messagebox.askyesno(APP_NAME, self.t("upd_app_available").format(v=rel["version"], notes=rel["notes"] or "")):
                self._install_app_update(rel)
        elif messagebox.askyesno(APP_NAME, self.t("upd_app_available_src").format(v=rel["version"])):
            webbrowser.open(rel["page"])

    def _install_app_update(self, rel):
        self._btn_dl.configure(state="disabled")
        def _progress(p):
            self.after(0, self._set_status, self.t("upd_downloading").format(pct=int(p * 100)), "#4a90d9")
        def _work():
            try:
                path = app_update.download_installer(rel, _progress)
                app_update.run_installer(path)
                self.after(500, self._on_close)
            except Exception as e:
                log.exception("Échec de la mise à jour")
                # Python efface "e" à la fin du bloc except : on garde le texte
                # avant que la lambda ne s'exécute (sinon NameError et bouton bloqué)
                msg = str(e)
                self.after(0, lambda: (self._btn_dl.configure(state="normal"),
                                       messagebox.showerror(APP_NAME, self.t("upd_failed").format(msg=msg))))
        threading.Thread(target=_work, daemon=True, name="app-update").start()
