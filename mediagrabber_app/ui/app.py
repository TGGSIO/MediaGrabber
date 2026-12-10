"""Fenêtre principale : assemble les onglets (chacun dans son propre fichier)."""

import itertools
import os
import re
import threading
import time

import customtkinter as ctk
from tkinter import messagebox

from ..i18n import STRINGS, FORMAT_KEYS, FORMATS_DATA, DEFAULT_FORMAT_KEY, format_key_from_label
from ..logs import log
from ..paths import CONFIG_FILE, HISTORY_FILE, INFO_CACHE, ONBOARDING_FLAG
from ..storage import load_json, save_json, protect, unprotect, is_protected
from ..utils import check_ffmpeg, first_run_setup
from ..version import APP_NAME, AUTHOR, VERSION_SHORT
from .constants import TAB_DL, TAB_HIST, TAB_ORDER, BTN_GREY, BTN_GREY_HOV
from .icons import IconsMixin
from .onboarding import OnboardingMixin
from .tab_download import DownloadTabMixin
from .worker_ytdlp import YtdlpWorkerMixin
from .worker_spotdl import SpotdlWorkerMixin
from .worker_deezer import DeezerWorkerMixin
from .tab_convert import ConvertTabMixin
from .tab_history import HistoryTabMixin
from .tab_settings import SettingsTabMixin
from .updates import UpdatesMixin

# Glisser-déposer : facultatif (si tkinterdnd2 manque, l'app marche sans)
try:
    from tkinterdnd2 import TkinterDnD, DND_FILES, DND_TEXT
    _DnDBase = TkinterDnD.DnDWrapper
except Exception:
    TkinterDnD = None
    _DnDBase = object

# Identifiants stockés chiffrés dans config.json
SECRET_KEYS = ("spotify_client_secret",)
# Réglages de l'ancien mode "Deezer Direct" (retiré en 2.3.2) : effacés au démarrage
OBSOLETE_KEYS = ("deezer_arl", "deezer_yt_fallback")


class MediaGrabber(IconsMixin, OnboardingMixin, DownloadTabMixin, YtdlpWorkerMixin,
                   SpotdlWorkerMixin, DeezerWorkerMixin, ConvertTabMixin,
                   HistoryTabMixin, SettingsTabMixin, UpdatesMixin, ctk.CTk, _DnDBase):

    def __init__(self):
        self._config = load_json(CONFIG_FILE, {})
        self._dark = self._config.get("appearance", "dark") != "light"
        ctk.set_appearance_mode("dark" if self._dark else "light")
        try: ctk.set_default_color_theme(self._config.get("theme", "blue"))
        except (ValueError, FileNotFoundError): pass

        super().__init__()
        first_run_setup()
        self.title(APP_NAME); self.geometry(f"900x{self._default_height()}"); self.minsize(760, 660)

        self._lang = self._config.get("lang", "FR")
        if self._lang not in STRINGS: self._lang = "FR"
        self._ffmpeg = check_ffmpeg()
        self._cancel_event = threading.Event()
        self._history_lock = threading.Lock()
        self._is_downloading = False
        self._queue = []; self._queue_lock = threading.Lock(); self._queue_ids = itertools.count(1)
        self._queue_active = False; self._stop_queue = False; self._last_result = None
        self._thumb_ref = None; self._last_url = None
        self._speed_data = []
        self._spotdl_proc = None
        self._last_dl_path = None; self._last_dl_files = []
        self._share = None

        self._history    = load_json(HISTORY_FILE, [])
        self._info_cache = load_json(INFO_CACHE, {})
        self._migrate_config()

        self._out_folder  = self._config.get("out_folder",  os.path.expanduser("~/Downloads"))
        self._conv_folder = self._config.get("conv_folder", os.path.expanduser("~/Downloads"))
        self._conv_files = []; self._max_sim = self._config.get("max_sim", 1)
        self._speed_limit = self._config.get("speed_limit", 0)   # 0 = illimité, sinon bytes/sec
        self._subtitle_mode = self._config.get("subtitle_mode", "none")  # none / auto / all

        self._make_icons(); self._build_ui(); self._refresh_texts()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self._init_dnd()
        # Presse-papier : on ignore ce qui était déjà copié avant le lancement
        self._clip_last = self._clipboard_text()
        self.after(1500, self._clip_poll)
        # Tuto de bienvenue — s'affiche une seule fois au premier lancement
        if not os.path.exists(ONBOARDING_FLAG):
            self.after(400, self._show_onboarding)
        # Mises à jour (yt-dlp + application), au plus une fois toutes les 12 h
        if self._config.get("auto_update", True) and time.time() - self._config.get("last_update_check", 0) > 12 * 3600:
            self.after(5000, lambda: self._check_updates(manual=False))

    def _default_height(self):
        """940 px si l'écran le permet (aperçu + file d'attente tiennent sans couper le bas), sinon 800."""
        try:
            scale = ctk.ScalingTracker.get_window_scaling(self) or 1
            screen = self.winfo_screenheight() / scale
        except Exception:
            return 800
        return int(max(800, min(940, screen - 100)))

    def _init_dnd(self):
        if TkinterDnD is None:
            log.info("tkinterdnd2 absent : glisser-déposer désactivé")
            return
        try:
            self.TkdndVersion = TkinterDnD._require(self)
            self.drop_target_register(DND_FILES, DND_TEXT)
            self.dnd_bind("<<Drop>>", self._on_drop)
        except Exception:
            log.exception("Glisser-déposer indisponible")

    def report_callback_exception(self, exc, val, tb):
        """Erreur dans un clic / callback Tk : avant, rien ne se passait sans explication."""
        log.error("Erreur dans l'interface", exc_info=(exc, val, tb))
        try: messagebox.showerror(APP_NAME, self.t("error_unexpected") + f"\n\n{val}")
        except Exception: pass

    # ── Cookies navigateur (yt-dlp) ──────────────────────────────────────────

    def _ytdlp_cookie_opts(self):
        src = self._config.get("cookies_source", "none")
        if src == "file":
            path = self._config.get("cookies_file", "")
            return {"cookiefile": path} if path and os.path.isfile(path) else {}
        if src in ("firefox", "chrome", "edge", "brave", "opera", "vivaldi"):
            return {"cookiesfrombrowser": (src,)}
        return {}

    def _hint_for_error(self, msg):
        """Conseil à afficher sous une erreur yt-dlp, ou None."""
        m = (msg or "").lower()
        if re.search(r"cookie|dpapi|could not copy|failed to decrypt", m):
            return self.t("log_hint_cookie_fail")
        if re.search(r"sign in|confirm you.re not a bot|age-restricted|age restricted|members-only|login required", m):
            return self.t("log_hint_cookies")
        return None

    # ── Config ───────────────────────────────────────────────────────────────

    def _migrate_config(self):
        changed = False
        # Ancien format : libellé traduit -> clé stable
        if "format_key" not in self._config:
            self._config["format_key"] = format_key_from_label(self._config.pop("format", "")) or DEFAULT_FORMAT_KEY
            changed = True
        # Ancien cookie Deezer (ARL) : plus utilisé, on ne le garde pas
        for k in OBSOLETE_KEYS:
            if k in self._config:
                del self._config[k]; changed = True
        # Anciens identifiants en clair -> chiffrés
        for k in SECRET_KEYS:
            v = self._config.get(k, "")
            if v and not is_protected(v):
                self._config[k] = protect(v); changed = True
        if changed:
            save_json(CONFIG_FILE, self._config)

    def _get_secret(self, key):
        return unprotect(self._config.get(key, ""))

    def _set_secret(self, key, value):
        self._config[key] = protect(value)

    def _save_config(self):
        self._config.update({"out_folder": self._out_folder, "conv_folder": self._conv_folder,
                             "max_sim": self._max_sim, "speed_limit": self._speed_limit,
                             "subtitle_mode": self._subtitle_mode, "lang": self._lang,
                             "appearance": "dark" if self._dark else "light"})
        if hasattr(self, "_fmt_var"):
            self._config["format_key"] = self._current_format_key()
        save_json(CONFIG_FILE, self._config)

    def _current_format_key(self):
        label = self._fmt_var.get()
        for k in FORMAT_KEYS:
            if self.t(k) == label:
                return k
        return format_key_from_label(label) or DEFAULT_FORMAT_KEY

    def _current_format(self):
        """(libellé affiché, paramètres yt-dlp) du format sélectionné."""
        key = self._current_format_key()
        return self.t(key), FORMATS_DATA[key]

    def t(self, k): return STRINGS[self._lang].get(k, k)
    def _short(self, p, n=44): return p if len(p) <= n else "..." + p[-(n-1):]

    # ── Squelette de l'UI ────────────────────────────────────────────────────

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1); self.grid_rowconfigure(1, weight=1)
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.grid(row=0, column=0, padx=22, pady=(18,0), sticky="ew"); hdr.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(hdr, text=APP_NAME, font=ctk.CTkFont(size=28, weight="bold")).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(hdr, text=VERSION_SHORT, font=ctk.CTkFont(size=13), text_color="#555").grid(row=0, column=1, sticky="w", padx=6)
        ctk.CTkLabel(hdr, text=f"Created by {AUTHOR}", font=ctk.CTkFont(size=11, slant="italic"), text_color="#4a90d9").grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 4))

        # Boutons Langue / Thème (rowspan=2 pour rester centrés à droite)
        ctrl = ctk.CTkFrame(hdr, fg_color="transparent"); ctrl.grid(row=0, column=2, rowspan=2, sticky="e")
        self._btn_lang = ctk.CTkButton(ctrl, width=72, height=34, image=self._lang_icon(), text="", fg_color=BTN_GREY, hover_color=BTN_GREY_HOV, command=self._toggle_lang)
        self._btn_lang.pack(side="left", padx=4)
        self._btn_theme = ctk.CTkButton(ctrl, width=100, height=34, fg_color=BTN_GREY, hover_color=BTN_GREY_HOV, command=self._toggle_theme)
        self._btn_theme.pack(side="left", padx=4)

        self._build_tabs()

    def _build_tabs(self):
        self._tabs = ctk.CTkTabview(self)
        self._tabs.grid(row=1, column=0, padx=22, pady=(10,16), sticky="nsew")
        # Onglets créés avec des labels traduits, retrouvés par clé via _tab_labels
        self._tab_labels = {k: self.t(k) for k in TAB_ORDER}
        for k in TAB_ORDER:
            self._tabs.add(self._tab_labels[k])
        self._build_tab_dl(); self._build_tab_conv()
        self._build_tab_hist(); self._build_tab_settings()
        self._tabs.configure(command=self._on_tab_change)

    def _tab(self, key): return self._tab_labels[key]
    def _mode(self): return "dark" if self._dark else "light"
    def _lang_icon(self): return self._icon_flag_en if self._lang == "EN" else self._icon_flag_fr

    def _on_tab_change(self):
        if self._tabs.get() == self._tab(TAB_HIST) and getattr(self, "_hist_dirty", True):
            self._refresh_hist_tab()

    def _refresh_texts(self):
        t = self.t
        self._btn_lang.configure(image=self._lang_icon(), text="")
        self._btn_theme.configure(text=t("theme_d") if self._dark else t("theme_l"))
        self._refresh_texts_dl()
        self._refresh_texts_conv()
        self._refresh_texts_hist()
        self._refresh_texts_settings()

    def _toggle_lang(self):
        # Reconstruire les onglets détruirait les widgets qu'un téléchargement
        # en cours est en train de mettre à jour (barre, journal…)
        if self._is_downloading:
            messagebox.showinfo(APP_NAME, self.t("busy_lang")); return
        try:
            cur_label = self._tabs.get()
            active_key = next((k for k, v in self._tab_labels.items() if v == cur_label), TAB_DL)
        except Exception:
            active_key = TAB_DL
        fmt_key = self._current_format_key()

        self._lang = "EN" if self._lang == "FR" else "FR"
        self._config["format_key"] = fmt_key
        self._save_config()

        self._tabs.destroy()
        self._build_tabs()
        try: self._tabs.set(self._tab_labels[active_key])
        except Exception: pass
        self._refresh_texts()

    def _toggle_theme(self):
        self._dark = not self._dark; ctk.set_appearance_mode("dark" if self._dark else "light")
        self._btn_theme.configure(text=self.t("theme_d") if self._dark else self.t("theme_l"))
        self._save_config()
        self.after(200, self._redraw_speed)

    def _on_close(self):
        """Arrête proprement : sans ça spotdl/ffmpeg continuaient en arrière-plan."""
        self._cancel_event.set()
        self._kill_spotdl()
        self._stop_share()
        self.destroy()


def main():
    app = MediaGrabber()
    app.mainloop()
