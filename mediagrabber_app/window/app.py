"""La fenêtre de l'application (pywebview + WebView2, intégré à Windows)."""

import ctypes
import os
import sys
import threading
import webbrowser
import winreg

from ..engine import Engine, Host
from ..logs import log
from ..version import APP_NAME
from . import frame, winclip
from .api import Api
from .taskbar import Taskbar

WEB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "web")
SIZE, MIN_SIZE = (1056, 728), (896, 620)          # 8 px de bords invisibles compris
BACKGROUND = {"light": "#f5f5f7", "dark": "#1c1c1e"}
_WEBVIEW2 = r"Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
_WEBVIEW2_PAGE = "https://go.microsoft.com/fwlink/p/?LinkId=2124703"


def profile_dir():
    """Fichiers techniques du moteur d'affichage (rien de personnel)."""
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    return os.path.join(base, "MediaGrabber", "affichage")


def webview2_present():
    for root, path in ((winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node" + "\\" + _WEBVIEW2),
                       (winreg.HKEY_LOCAL_MACHINE, "SOFTWARE\\" + _WEBVIEW2), (winreg.HKEY_CURRENT_USER, "Software\\" + _WEBVIEW2)):
        try:
            with winreg.OpenKey(root, path) as k:
                if winreg.QueryValueEx(k, "pv")[0] not in ("", "0.0.0.0"): return True
        except OSError:
            continue
    return False


class WindowHost(Host):
    """Services de Windows pour le moteur, et boutons de la fenêtre pour la page."""

    def __init__(self):
        self.window = None; self.engine = None
        self._ready = threading.Event(); self._quit_ok = False; self._taskbar = None

    @property
    def _hwnd(self): return self.window.native.Handle.ToInt64()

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

    clipboard_text = staticmethod(winclip.get_text)
    clipboard_seq = staticmethod(winclip.sequence)
    set_clipboard = staticmethod(winclip.set_text)

    def taskbar(self, value):
        if self._taskbar: self._taskbar.show(value)

    def close(self):
        self._quit_ok = True
        self.window.destroy()

    # ── Pour la page ─────────────────────────────────────────────────────────

    def page_ready(self):
        self._ready.set(); return True

    def win_min(self): frame.minimize(self._hwnd); return True
    def win_max(self): frame.toggle_max(self._hwnd); return True

    def win_close(self, force=False):
        self._quit_ok = bool(force)
        threading.Thread(target=self.window.destroy, daemon=True).start()   # la page attend la réponse
        return True

    def win_theme(self, dark): frame.set_dark(self._hwnd, dark); return True

    # ── Vie de la fenêtre ────────────────────────────────────────────────────

    def _on_closing(self):
        """Croix, Alt+F4, barre des tâches : on demande si un travail est en cours."""
        busy = self.engine.busy()
        if busy and not self._quit_ok:
            self.engine.emit("ask_quit", busy)
            return False
        self.engine.close()
        return True

    def _light(self, yes):
        """Fenêtre réduite : l'affichage rend sa mémoire à Windows, et la reprend au retour. La page continue de vivre."""
        from System import Action
        from Microsoft.Web.WebView2.Core import CoreWebView2MemoryUsageTargetLevel as Level
        def work():
            try: self.window.native.browser.webview.CoreWebView2.MemoryUsageTargetLevel = Level.Low if yes else Level.Normal
            except Exception: log.info("Allègement de l'affichage indisponible")
        self.window.native.BeginInvoke(Action(work))

    def _on_drop(self, event):
        files = (event.get("dataTransfer") or {}).get("files") or []
        paths = [p for f in files if (p := f.get("pywebviewFullPath"))]
        if paths: self.engine.drop(paths)

    def run_ready(self, extra=None):
        """Dans un fil à part, une fois la page chargée."""
        from System import Action
        from webview.dom import DOMEventHandler
        self._ready.wait(8)
        self.window.native.Invoke(Action(lambda: frame.install(self._hwnd)))
        self.win_theme(self.engine.settings()["appearance"] == "dark")
        self.window.show()
        self._taskbar = Taskbar(self._hwnd)
        try:
            self.window.dom.document.events.drop += DOMEventHandler(self._on_drop, prevent_default=True)
        except Exception:
            log.exception("Glisser-déposer indisponible")
        events = self.window.events
        events.minimized += lambda: self._light(True)
        events.restored += lambda: self._light(False); events.maximized += lambda: self._light(False)
        self.engine.start()
        if extra: extra(self)


def _allow_drag_zones():
    """Les zones « app-region: drag » de la page déplacent la fenêtre, comme une barre de titre."""
    from webview.platforms.edgechromium import EdgeChrome
    original = EdgeChrome.on_webview_ready
    def ready(self, sender, args):
        if args.IsSuccess:
            sender.CoreWebView2.Settings.IsNonClientRegionSupportEnabled = True
            sender.CoreWebView2.Settings.IsPinchZoomEnabled = False
        original(self, sender, args)
        if args.IsSuccess:
            sender.CoreWebView2.Settings.IsZoomControlEnabled = False
    EdgeChrome.on_webview_ready = ready


def _single_instance():
    """Une seule fenêtre à la fois : deux copies s'écraseraient l'historique."""
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    handle = k.CreateMutexW(None, False, "MediaGrabber-" + profile_dir().replace("\\", "/"))
    if ctypes.get_last_error() == 183:       # déjà ouverte
        return None
    return handle or True


def run(extra=None):
    """Ouvre l'application. `extra(host)` : utilisé par les tests pour piloter la vraie fenêtre."""
    if not webview2_present():
        log.error("WebView2 absent")
        ctypes.windll.user32.MessageBoxW(
            None, "Il manque WebView2, un composant gratuit de Microsoft.\n\nSa page de téléchargement va s'ouvrir. "
            "Installe-le, puis relance MediaGrabber.", APP_NAME, 0x40)
        webbrowser.open(_WEBVIEW2_PAGE); return 1
    lock = _single_instance()
    if lock is None:
        frame.bring_front(APP_NAME); return 0

    import webview
    _allow_drag_zones()
    host = WindowHost(); engine = Engine(host); host.engine = engine
    page = "file:///" + os.path.join(WEB_DIR, "index.html").replace("\\", "/").replace(" ", "%20").replace("#", "%23")
    theme = engine.settings()["appearance"]
    host.window = webview.create_window(
        APP_NAME, page + "#" + theme, js_api=Api(engine, host), width=SIZE[0], height=SIZE[1], min_size=MIN_SIZE,
        background_color=BACKGROUND[theme], hidden=True, text_select=True)
    host.window.events.closing += host._on_closing
    profile = profile_dir(); os.makedirs(profile, exist_ok=True)
    webview.start(host.run_ready, (extra,), private_mode=False, storage_path=profile)
    engine.close()
    log.info("Fermeture")
    return 0


def main():
    code = run()
    for h in log.handlers: h.flush()
    sys.stdout and sys.stdout.flush()
    # Les tâches de fond ne doivent pas retenir l'application. os._exit laissait .NET patienter 2 s de plus :
    # rouvrir l'app juste après l'avoir fermée ne faisait rien.
    k = ctypes.WinDLL("kernel32"); k.GetCurrentProcess.restype = ctypes.c_void_p
    k.TerminateProcess(ctypes.c_void_p(k.GetCurrentProcess()), code)
    os._exit(code)
