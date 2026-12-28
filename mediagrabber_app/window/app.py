"""La fenêtre de l'application (pywebview + WebView2, intégré à Windows)."""

import ctypes
import os
import sys
import webbrowser
import winreg

from .. import instance
from ..engine import Engine
from ..i18n import STRINGS, start_language
from ..logs import log
from ..paths import CONFIG_FILE
from ..storage import load_json
from ..version import APP_NAME
from . import frame, winclip
from .api import Api
from .host import BACKGROUND, PageHost, page_url
from .taskbar import Taskbar

SIZE, MIN_SIZE = (1056, 728), (896, 620)          # 8 px de bords invisibles compris
_WEBVIEW2 = r"Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
_WEBVIEW2_PAGE = "https://go.microsoft.com/fwlink/p/?LinkId=2124703"


def webview2_present():
    for root, path in ((winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node" + "\\" + _WEBVIEW2),
                       (winreg.HKEY_LOCAL_MACHINE, "SOFTWARE\\" + _WEBVIEW2), (winreg.HKEY_CURRENT_USER, "Software\\" + _WEBVIEW2)):
        try:
            with winreg.OpenKey(root, path) as k:
                if winreg.QueryValueEx(k, "pv")[0] not in ("", "0.0.0.0"): return True
        except OSError:
            continue
    return False


class WindowHost(PageHost):

    def __init__(self):
        super().__init__(); self._taskbar = None

    @property
    def _hwnd(self): return self.window.native.Handle.ToInt64()

    # ── Pour le moteur ───────────────────────────────────────────────────────

    clipboard_text = staticmethod(winclip.get_text)
    clipboard_seq = staticmethod(winclip.sequence)
    set_clipboard = staticmethod(winclip.set_text)

    def taskbar(self, value):
        if self._taskbar: self._taskbar.show(value)

    # ── Pour la page ─────────────────────────────────────────────────────────

    def win_min(self): frame.minimize(self._hwnd); return True
    def win_max(self): frame.toggle_max(self._hwnd); return True

    def system_dark(self):
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as k:
                return not winreg.QueryValueEx(k, "AppsUseLightTheme")[0]
        except OSError:
            return False        # Windows est clair tant que rien n'est écrit

    def win_theme(self, dark, auto=False): frame.set_dark(self._hwnd, dark); return True

    # ── Vie de la fenêtre ────────────────────────────────────────────────────

    def _light(self, yes):
        """Fenêtre réduite : l'affichage rend sa mémoire à Windows, et la reprend au retour. La page continue de vivre."""
        from System import Action
        from Microsoft.Web.WebView2.Core import CoreWebView2MemoryUsageTargetLevel as Level
        def work():
            try: self.window.native.browser.webview.CoreWebView2.MemoryUsageTargetLevel = Level.Low if yes else Level.Normal
            except Exception: log.info("Allègement de l'affichage indisponible")
        self.window.native.BeginInvoke(Action(work))

    def run_ready(self, extra=None):
        """Dans un fil à part, une fois la page chargée."""
        from System import Action
        self._ready.wait(8)
        self.window.native.Invoke(Action(lambda: frame.install(self._hwnd)))
        self.win_theme(self.engine.settings()["dark"])
        self.window.show()
        self._taskbar = Taskbar(self._hwnd)
        self._accept_drops()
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


def run(extra=None):
    """Ouvre l'application. `extra(host)` : utilisé par les tests pour piloter la vraie fenêtre."""
    if not webview2_present():
        log.error("WebView2 absent")
        config = load_json(CONFIG_FILE, {}); lang, _ = start_language(config if isinstance(config, dict) else {})
        ctypes.windll.user32.MessageBoxW(None, STRINGS[lang]["no_webview"], APP_NAME, 0x40)
        webbrowser.open(_WEBVIEW2_PAGE); return 1
    lock = instance.acquire()
    if lock is None:
        frame.bring_front(APP_NAME); return 0

    import webview
    _allow_drag_zones()
    host = WindowHost(); engine = Engine(host); host.engine = engine
    theme = "dark" if engine.settings()["dark"] else "light"
    host.window = webview.create_window(
        APP_NAME, page_url(theme), js_api=Api(engine, host), width=SIZE[0], height=SIZE[1], min_size=MIN_SIZE,
        background_color=BACKGROUND[theme], hidden=True, text_select=True)
    host.window.events.closing += host._on_closing
    profile = instance.profile_dir(); os.makedirs(profile, exist_ok=True)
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
