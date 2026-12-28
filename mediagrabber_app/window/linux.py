"""La fenêtre de l'application sur Linux (pywebview + Qt WebEngine, livré avec l'application)."""

import ctypes
import os
import sys
import threading

from .. import browser, instance
from ..engine import Engine
from ..logs import log
from ..version import APP_NAME
from . import strict
from .api import Api
from .host import BACKGROUND, PageHost, page_url

SIZE, MIN_SIZE = (1040, 720), (880, 612)
_TITLES = {"global.ok": "OK", "global.cancel": "Annuler", "global.quit": "Quitter", "global.saveFile": "Enregistrer",
           "linux.openFile": "Ouvrir un fichier", "linux.openFiles": "Ouvrir des fichiers", "linux.openFolder": "Choisir un dossier"}


def _number(path):
    try:
        with open(path) as f: return int(f.read())
    except (OSError, ValueError): return None


def sandbox_allowed():
    """
    L'affichage (Chromium) s'isole du reste du système, et refuse de démarrer s'il n'en a pas le droit. Ubuntu, depuis
    la 24.04, ne le donne qu'aux applications installées par ses paquets. Notre page ne charge rien d'internet.
    """
    return (os.geteuid() != 0 and _number("/proc/sys/kernel/apparmor_restrict_unprivileged_userns") != 1
            and _number("/proc/sys/kernel/unprivileged_userns_clone") != 0 and _number("/proc/sys/user/max_user_namespaces") != 0)


def _lend_library(name="libwayland-server.so.0"):
    """Qt la demande au système, qui l'a presque toujours. Sinon, on prête la nôtre, à l'affichage aussi (un programme à part)."""
    folder = os.path.join(getattr(sys, "_MEIPASS", ""), "secours")
    if not os.path.isfile(os.path.join(folder, name)): return
    try: ctypes.CDLL(name)
    except OSError:
        ctypes.CDLL(os.path.join(folder, name))
        os.environ["LD_LIBRARY_PATH"] = os.pathsep.join(filter(None, (os.environ.get("LD_LIBRARY_PATH"), folder)))


# À décider avant de charger Qt
_lend_library()
os.environ["QT_API"] = "pyside6"
os.environ.setdefault("QT_QPA_PLATFORMTHEME", "xdgdesktopportal")       # les sélecteurs de fichiers du bureau, pas ceux de Qt
if not sandbox_allowed(): os.environ["QTWEBENGINE_DISABLE_SANDBOX"] = "1"

from PySide6 import QtWebEngineWidgets                                  # noqa: E402  (exigé avant de créer l'application)
from PySide6.QtCore import QObject, Qt, QTimer, Signal, Slot            # noqa: E402
from PySide6.QtGui import QColor, QGuiApplication, QIcon                # noqa: E402
from PySide6.QtWidgets import QApplication                              # noqa: E402


class _Desk(QObject):
    """Qt n'accepte de travailler que dans son propre fil : le moteur, lui, appelle de partout."""

    job = Signal(object)

    def __init__(self):
        super().__init__(); self.job.connect(self._run, Qt.ConnectionType.QueuedConnection)

    @Slot(object)
    def _run(self, job): job()

    def ask(self, work, default=None):
        if threading.current_thread() is threading.main_thread(): return work()
        done, out = threading.Event(), [default]
        def job():
            try: out[0] = work()
            except Exception: log.exception("Fenêtre")
            done.set()
        self.job.emit(job); done.wait(3)
        return out[0]


class LinuxHost(PageHost):

    def __init__(self):
        super().__init__(); self.desk = _Desk(); self._copies = 0; self._dropped = []
        self._clip = QGuiApplication.clipboard(); self._clip.dataChanged.connect(self._copied)

    # ── Pour le moteur ───────────────────────────────────────────────────────

    def _copied(self): self._copies += 1

    def clipboard_seq(self): return self._copies
    def clipboard_text(self): return self.desk.ask(lambda: self._clip.text()[:200_000], "")

    def set_clipboard(self, text):
        return self.desk.ask(lambda: self._clip.setText(text) or True, False)

    # ── Pour la page ─────────────────────────────────────────────────────────

    def win_min(self): self.window.minimize(); return True

    def win_max(self):
        w = self.window.native
        self.desk.ask(lambda: w.showNormal() if w.isMaximized() else w.showMaximized()); return True

    def system_dark(self):
        return self.desk.ask(lambda: QGuiApplication.styleHints().colorScheme() == Qt.ColorScheme.Dark, False)

    def win_theme(self, dark, auto=False):
        def work():
            # Automatique : aucun choix imposé, sinon la page ne verrait plus le thème du bureau changer
            QGuiApplication.styleHints().setColorScheme(Qt.ColorScheme.Unknown if auto else Qt.ColorScheme.Dark if dark else Qt.ColorScheme.Light)
            self.window.native.webview.page().setBackgroundColor(QColor(BACKGROUND["dark" if dark else "light"]))
        self.desk.ask(work); return True

    def win_drop(self):
        """La page signale un dépôt ; elle ne connaît pas les chemins des fichiers, que la fenêtre a notés juste avant."""
        paths, self._dropped = self._dropped, []
        if paths: self.engine.drop(paths)
        return True

    # ── Vie de la fenêtre ────────────────────────────────────────────────────

    def note_drop(self, mime):
        self._dropped = [u.toLocalFile() for u in mime.urls() if u.isLocalFile()]

    def _note_drops(self):
        from webview.platforms.qt import BrowserView
        original = BrowserView.WebView.dropEvent
        def drop(view, event): self.note_drop(event.mimeData()); original(view, event)
        BrowserView.WebView.dropEvent = drop

    def _come_front(self):
        """L'application a été rouverte alors qu'elle l'était déjà."""
        if not instance.front_asked() or not self.window.native: return
        w = self.window.native
        w.setWindowState(w.windowState() & ~Qt.WindowState.WindowMinimized | Qt.WindowState.WindowActive)
        w.show(); w.raise_(); w.activateWindow()

    def run_ready(self, extra=None):
        """Dans un fil à part, une fois la page chargée."""
        self._ready.wait(8)
        s = self.engine.settings(); self.win_theme(s["dark"], s["appearance"] == "auto")
        self.window.show()
        self.engine.start()
        if extra: extra(self)


def run(extra=None):
    """Ouvre l'application. `extra(host)` : utilisé par les tests pour piloter la vraie fenêtre."""
    lock = instance.acquire()
    if lock is None:
        instance.ask_front(); return 0
    instance.front_asked()          # une demande restée d'avant ne compte plus

    app = QApplication(sys.argv[:1])
    app.setApplicationName(APP_NAME); app.setDesktopFileName("mediagrabber")
    app.setWindowIcon(QIcon(os.path.join(browser._source(), "icons", "128.png")))

    import webview
    strict.prepare()
    host = LinuxHost(); engine = Engine(host); host.engine = engine
    theme = "dark" if engine.settings()["dark"] else "light"
    host.window = webview.create_window(
        APP_NAME, page_url(theme, "linux"), js_api=Api(engine, host), width=SIZE[0], height=SIZE[1], min_size=MIN_SIZE,
        background_color=BACKGROUND[theme], hidden=True, text_select=True, localization=_TITLES if engine._lang == "FR" else None)
    strict.answer_directly(host.window)
    host.window.events.closing += host._on_closing
    front = QTimer(); front.timeout.connect(host._come_front); front.start(400)
    profile = instance.profile_dir(); os.makedirs(profile, exist_ok=True)

    def ready(extra):
        host._note_drops(); host.run_ready(extra)
    webview.start(ready, (extra,), gui="qt", private_mode=False, storage_path=profile)
    engine.close()
    log.info("Fermeture")
    return 0


def main():
    code = run()
    for h in log.handlers: h.flush()
    sys.stdout and sys.stdout.flush()
    os._exit(code)      # les tâches de fond ne doivent pas retenir l'application
