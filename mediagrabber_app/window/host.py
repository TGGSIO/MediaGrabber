"""Ce que la fenêtre fait pareil sur Windows, Mac et Linux."""

import os
import threading

from ..engine import Host
from ..logs import log
from . import power

WEB_DIR = os.path.realpath(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "web"))
BACKGROUND = {"light": "#f5f5f7", "dark": "#1c1c1e"}


def page_url(theme, system=""):
    """« #sombre,système » : la page est juste dès le premier affichage."""
    path = os.path.join(WEB_DIR, "index.html").replace("\\", "/").replace(" ", "%20").replace("#", "%23")
    return "file://" + ("" if path.startswith("/") else "/") + path + "#" + ",".join(p for p in (theme, system) if p)


class PageHost(Host):
    """Services du système pour le moteur, et boutons de la fenêtre pour la page."""

    def __init__(self):
        self.window = None; self.engine = None
        self._ready = threading.Event(); self._quit_ok = False

    # ── Pour le moteur ───────────────────────────────────────────────────────

    @staticmethod
    def _types(types):
        # pywebview n'accepte que lettres, chiffres et espaces dans le nom
        return tuple(f"{''.join(c for c in name if c.isalnum() or c == ' ').strip() or 'Fichiers'} ({';'.join(pats)})"
                     for name, pats in types)

    def pick_files(self, title, types, multiple=False):
        import webview
        return list(self.window.create_file_dialog(webview.FileDialog.OPEN, allow_multiple=multiple,
                                                   file_types=self._types(types)) or [])

    def pick_folder(self, start=""):
        import webview
        r = self.window.create_file_dialog(webview.FileDialog.FOLDER, directory=os.path.normpath(start) if start else "")
        return r[0] if r else ""

    def save_file(self, name, types):
        import webview
        r = self.window.create_file_dialog(webview.FileDialog.SAVE, save_filename=name, file_types=self._types(types))
        return (r if isinstance(r, str) else r[0]) if r else ""

    def close(self):
        self._quit_ok = True
        self.window.destroy()

    awake = staticmethod(power.awake)
    allow_shutdown = staticmethod(power.allow_shutdown)
    shutdown = staticmethod(power.shutdown)

    # ── Pour la page ─────────────────────────────────────────────────────────

    def page_ready(self):
        self._ready.set(); log.info("Page prête"); return True

    def win_close(self, force=False):
        self._quit_ok = bool(force)
        threading.Thread(target=self.window.destroy, daemon=True).start()   # la page attend la réponse
        return True

    # ── Vie de la fenêtre ────────────────────────────────────────────────────

    def _on_closing(self):
        """Croix, Alt+F4, barre des tâches : on demande si un travail est en cours."""
        busy = self.engine.busy()
        if busy and not self._quit_ok:
            self.engine.emit("ask_quit", busy)
            return False
        self.engine.close()
        return True

    def _on_drop(self, event):
        files = (event.get("dataTransfer") or {}).get("files") or []
        paths = [p for f in files if (p := f.get("pywebviewFullPath"))]
        if paths: self.engine.drop(paths)

    def _accept_drops(self):
        from webview.dom import DOMEventHandler
        try:
            self.window.dom.document.events.drop += DOMEventHandler(self._on_drop, prevent_default=True)
        except Exception:
            log.exception("Glisser-déposer indisponible")
