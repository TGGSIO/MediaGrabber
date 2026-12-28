"""La fenêtre de l'application sur Mac (pywebview + WebKit, intégré à macOS)."""

import os
import sys

import AppKit
import objc
from PyObjCTools import AppHelper

from .. import instance
from ..engine import Engine
from ..logs import log
from ..version import APP_NAME
from . import strict
from .api import Api
from .host import BACKGROUND, PageHost, page_url

SIZE, MIN_SIZE = (1040, 720), (880, 612)
_MENUS = {"global.ok": "OK", "global.cancel": "Annuler", "global.quit": "Quitter", "global.saveFile": "Enregistrer",
          "global.quitConfirmation": "Quitter l'application ?", "cocoa.menu.about": "À propos de", "cocoa.menu.services": "Services",
          "cocoa.menu.view": "Présentation", "cocoa.menu.edit": "Édition", "cocoa.menu.hide": "Masquer",
          "cocoa.menu.hideOthers": "Masquer les autres", "cocoa.menu.showAll": "Tout afficher", "cocoa.menu.quit": "Quitter",
          "cocoa.menu.fullscreen": "Plein écran", "cocoa.menu.cut": "Couper", "cocoa.menu.copy": "Copier",
          "cocoa.menu.paste": "Coller", "cocoa.menu.selectAll": "Tout sélectionner"}


class MacHost(PageHost):

    # ── Pour le moteur ───────────────────────────────────────────────────────

    @staticmethod
    def _types(types):
        # Le Mac grise ce qui ne convient pas : « tous les fichiers » n'y a pas de sens, et vide sa liste
        return PageHost._types([t for t in types if "*.*" not in t[1]])

    def clipboard_seq(self):
        with objc.autorelease_pool(): return AppKit.NSPasteboard.generalPasteboard().changeCount()

    def clipboard_text(self):
        with objc.autorelease_pool():
            return str(AppKit.NSPasteboard.generalPasteboard().stringForType_(AppKit.NSPasteboardTypeString) or "")[:200_000]

    def set_clipboard(self, text):
        with objc.autorelease_pool():
            board = AppKit.NSPasteboard.generalPasteboard(); board.clearContents()
            return bool(board.setString_forType_(text, AppKit.NSPasteboardTypeString))

    def taskbar(self, value):
        """Avancement sur l'icône du Dock."""
        text = "" if value is None else "…" if value < 0 else f"{int(value * 100)} %"
        AppHelper.callAfter(lambda: AppKit.NSApp.dockTile().setBadgeLabel_(text))

    # ── Pour la page ─────────────────────────────────────────────────────────

    def win_min(self): self.window.minimize(); return True
    def win_max(self): self.window.toggle_fullscreen(); return True

    def system_dark(self):
        return AppKit.NSUserDefaults.standardUserDefaults().stringForKey_("AppleInterfaceStyle") == "Dark"

    def win_theme(self, dark, auto=False):
        def work():
            w = self.window.native
            # Automatique : aucun choix imposé, sinon la page ne verrait plus le thème du Mac changer
            w.setAppearance_(None if auto else AppKit.NSAppearance.appearanceNamed_("NSAppearanceNameDarkAqua" if dark else "NSAppearanceNameAqua"))
            c = [int(BACKGROUND["dark" if dark else "light"][i:i + 2], 16) / 255 for i in (1, 3, 5)]
            w.setBackgroundColor_(AppKit.NSColor.colorWithSRGBRed_green_blue_alpha_(*c, 1))
        AppHelper.callAfter(work); return True

    def win_drop(self):
        """La page signale un dépôt ; elle ne connaît pas les chemins des fichiers, que la fenêtre a notés juste avant."""
        from webview.dom import _dnd_state
        paths = [p.rstrip("/") for _, p in _dnd_state["paths"]]; _dnd_state["paths"].clear()
        if paths: self.engine.drop(paths)
        return True

    # ── Vie de la fenêtre ────────────────────────────────────────────────────

    def _accept_drops(self):
        from webview.dom import _dnd_state
        _dnd_state["num_listeners"] = 1

    def _merge_title_bar(self):
        """Les trois boutons de couleur se posent sur la barre latérale, comme dans les applications d'Apple."""
        w = self.window.native; size = w.frame()
        w.setStyleMask_(w.styleMask() | AppKit.NSWindowStyleMaskFullSizeContentView)
        w.setFrame_display_(size, True)         # le changement de style l'avait rapetissée d'une barre de titre
        for v in w.contentView().superview().subviews():        # pywebview la peint en gris
            if "Titlebar" in v.className() and v.respondsToSelector_("setBackgroundColor:"):
                v.setBackgroundColor_(AppKit.NSColor.clearColor())
        w.setTitlebarAppearsTransparent_(True); w.setTitleVisibility_(AppKit.NSWindowTitleHidden)

    def run_ready(self, extra=None):
        """Dans un fil à part, une fois la page chargée."""
        self._ready.wait(8)
        AppHelper.callAfter(self._merge_title_bar)
        s = self.engine.settings(); self.win_theme(s["dark"], s["appearance"] == "auto")
        self.window.show()
        self._accept_drops()
        self.engine.start()
        if extra: extra(self)


def run(extra=None):
    """Ouvre l'application. `extra(host)` : utilisé par les tests pour piloter la vraie fenêtre."""
    lock = instance.acquire()
    if lock is None: return 0       # macOS met déjà devant la fenêtre ouverte

    import webview
    strict.prepare()
    host = MacHost(); engine = Engine(host); host.engine = engine
    theme = "dark" if engine.settings()["dark"] else "light"
    host.window = webview.create_window(
        APP_NAME, page_url(theme, "mac"), js_api=Api(engine, host), width=SIZE[0], height=SIZE[1], min_size=MIN_SIZE,
        background_color=BACKGROUND[theme], hidden=True, text_select=True, localization=_MENUS if engine._lang == "FR" else None)
    strict.answer_directly(host.window)
    host.window.events.closing += host._on_closing
    webview.start(host.run_ready, (extra,), private_mode=False)
    engine.close()
    log.info("Fermeture")
    return 0


def main():
    code = run()
    for h in log.handlers: h.flush()
    sys.stdout and sys.stdout.flush()
    os._exit(code)      # les tâches de fond ne doivent pas retenir l'application
