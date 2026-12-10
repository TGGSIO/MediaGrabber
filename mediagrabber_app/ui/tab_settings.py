"""Onglet Paramètres : thème, cache, raccourci, Spotify, Deezer, vitesse, sous-titres, aide."""

import os
import platform
import shutil
import sys
import threading
import webbrowser
from tkinter import filedialog, messagebox

import customtkinter as ctk

from .. import deezer as dz
from ..i18n import get_themes
from ..logs import LOG_DIR, build_report
from ..paths import CONFIG_FILE, INFO_CACHE, THUMB_DIR
from ..storage import get_cache_size_kb, save_json
from ..utils import create_desktop_shortcut, is_installed_copy, open_in_explorer
from ..version import APP_NAME, VERSION
from .constants import TAB_SETTINGS, BTN_GREY, BTN_GREY2, BTN_GREY_HOV, SPOTIFY_PANEL, DEEZER_PANEL, SUB_PANEL, TXT_SOFT, TXT_DZ

_SUBTITLE_OPTIONS = [("none", "subtitle_none"), ("auto", "subtitle_auto"), ("all", "subtitle_lbl")]
# Clé interne -> nom affiché (none/file sont traduits)
_COOKIE_SOURCES = {"none": None, "firefox": "Firefox", "chrome": "Chrome", "edge": "Edge",
                   "brave": "Brave", "opera": "Opera", "vivaldi": "Vivaldi", "file": None}


def _fmt_size(kb):
    return f"{kb:.1f} KB" if kb < 1024 else f"{kb/1024:.1f} MB"


class SettingsTabMixin:

    def _build_tab_settings(self):
        real_tab = self._tabs.tab(self._tab(TAB_SETTINGS)); real_tab.grid_columnconfigure(0, weight=1); real_tab.grid_rowconfigure(0, weight=1)
        tab = ctk.CTkScrollableFrame(real_tab, fg_color="transparent")
        tab.grid(row=0, column=0, sticky="nsew"); tab.grid_columnconfigure(0, weight=1)

        # ── Thème de couleur ─────────────────────────────────────────────────
        th = ctk.CTkFrame(tab); th.grid(row=0, column=0, pady=(0,8), sticky="ew"); th.grid_columnconfigure(0, weight=1)
        self._lbl_theme_title = ctk.CTkLabel(th, text="", font=ctk.CTkFont(size=13, weight="bold")); self._lbl_theme_title.grid(row=0, column=0, padx=14, pady=(12,6), sticky="w")
        th_btns = ctk.CTkFrame(th, fg_color="transparent"); th_btns.grid(row=1, column=0, padx=14, pady=(0,4), sticky="ew")
        cur = self._config.get("theme", "blue")
        self._theme_btns = {}
        # Libellés dans la langue courante (avant : toujours en français)
        for i, (name, val) in enumerate(get_themes(self._lang).items()):
            b = ctk.CTkButton(th_btns, text=name, width=100, height=36, fg_color="#4a90d9" if val == cur else BTN_GREY,
                              command=lambda v=val: self._set_theme(v))
            b.grid(row=0, column=i, padx=4, pady=4)
            self._theme_btns[val] = b
        self._lbl_theme_note = ctk.CTkLabel(th, text="", font=ctk.CTkFont(size=11), text_color="#888"); self._lbl_theme_note.grid(row=2, column=0, padx=14, pady=(0,14), sticky="w")

        # ── Cache / raccourci ────────────────────────────────────────────────
        cc = ctk.CTkFrame(tab); cc.grid(row=1, column=0, pady=(0,8), sticky="ew"); cc.grid_columnconfigure(1, weight=1)
        self._lbl_cache_title = ctk.CTkLabel(cc, text=self.t("cache_title"), font=ctk.CTkFont(size=13, weight="bold")); self._lbl_cache_title.grid(row=0, column=0, columnspan=2, padx=14, pady=(12,6), sticky="w")
        self._lbl_cache_size = ctk.CTkLabel(cc, text=_fmt_size(get_cache_size_kb()), font=ctk.CTkFont(size=12, weight="bold")); self._lbl_cache_size.grid(row=1, column=0, padx=14, pady=(0,4), sticky="w")
        self._btn_clr_cache = ctk.CTkButton(cc, text="", height=38, fg_color="#8b2020", hover_color="#c0392b", command=self._clear_cache); self._btn_clr_cache.grid(row=2, column=0, columnspan=2, padx=14, pady=(4,14), sticky="ew")
        sc2 = ctk.CTkFrame(tab); sc2.grid(row=2, column=0, pady=(0,8), sticky="ew"); sc2.grid_columnconfigure(0, weight=1)
        self._btn_mkshortcut = ctk.CTkButton(sc2, text="", height=38, command=self._recreate_shortcut); self._btn_mkshortcut.grid(row=0, column=0, padx=14, pady=14, sticky="ew")

        # ── Spotify ──────────────────────────────────────────────────────────
        sp = ctk.CTkFrame(tab); sp.grid(row=3, column=0, pady=(0,8), sticky="ew"); sp.grid_columnconfigure(0, weight=1)
        sp_hdr = ctk.CTkFrame(sp, fg_color="transparent"); sp_hdr.grid(row=0, column=0, padx=14, pady=(12,4), sticky="w")
        ctk.CTkLabel(sp_hdr, image=self._icon_spotify, text="", width=28, height=28).pack(side="left", padx=(0, 8))
        self._lbl_sp_title = ctk.CTkLabel(sp_hdr, text="", font=ctk.CTkFont(size=13, weight="bold")); self._lbl_sp_title.pack(side="left")
        self._lbl_sp_hint = ctk.CTkLabel(sp, text="", font=ctk.CTkFont(size=11), text_color="#888", justify="left"); self._lbl_sp_hint.grid(row=1, column=0, padx=14, pady=(0,6), sticky="w")
        inst = ctk.CTkFrame(sp, fg_color=SPOTIFY_PANEL, corner_radius=8); inst.grid(row=2, column=0, padx=14, pady=(0,8), sticky="ew")
        self._sp_step_lbls = []
        for step_key in ["sp_step1","sp_step2","sp_step3","sp_step4"]:
            lbl = ctk.CTkLabel(inst, text="", font=ctk.CTkFont(size=11), text_color=TXT_SOFT, anchor="w"); lbl.pack(padx=10, pady=2, anchor="w")
            self._sp_step_lbls.append((step_key, lbl))
        self._btn_sp_dev = ctk.CTkButton(inst, text="", height=28, fg_color="#1a4a1a", hover_color="#2a6a2a", font=ctk.CTkFont(size=11),
                                         command=lambda: webbrowser.open("https://developer.spotify.com/dashboard"))
        self._btn_sp_dev.pack(padx=10, pady=(4,8), anchor="w")
        self._lbl_sp_id = ctk.CTkLabel(sp, text="", font=ctk.CTkFont(size=12)); self._lbl_sp_id.grid(row=3, column=0, padx=14, pady=(4,2), sticky="w")
        self._sp_id_entry = ctk.CTkEntry(sp, height=36, font=ctk.CTkFont(size=12), placeholder_text="Client ID")
        self._sp_id_entry.grid(row=4, column=0, padx=14, pady=(0,6), sticky="ew")
        if (v := self._config.get("spotify_client_id", "")): self._sp_id_entry.insert(0, v)
        self._lbl_sp_secret_lbl = ctk.CTkLabel(sp, text="", font=ctk.CTkFont(size=12)); self._lbl_sp_secret_lbl.grid(row=5, column=0, padx=14, pady=(4,2), sticky="w")
        self._sp_secret_entry = ctk.CTkEntry(sp, height=36, font=ctk.CTkFont(size=12), show="*", placeholder_text="Client Secret")
        self._sp_secret_entry.grid(row=6, column=0, padx=14, pady=(0,8), sticky="ew")
        if (v := self._get_secret("spotify_client_secret")): self._sp_secret_entry.insert(0, v)
        self._lbl_sp_status = ctk.CTkLabel(sp, text="", font=ctk.CTkFont(size=11), text_color="#888"); self._lbl_sp_status.grid(row=7, column=0, padx=14, pady=(0,4), sticky="w")
        self._btn_sp_save = ctk.CTkButton(sp, text="", height=36, command=self._save_spotify_creds); self._btn_sp_save.grid(row=8, column=0, padx=14, pady=(0,14), sticky="ew")

        # ── Deezer Direct ────────────────────────────────────────────────────
        dzf = ctk.CTkFrame(tab); dzf.grid(row=4, column=0, pady=(0,8), sticky="ew"); dzf.grid_columnconfigure(0, weight=1)
        dz_hdr = ctk.CTkFrame(dzf, fg_color="transparent"); dz_hdr.grid(row=0, column=0, padx=14, pady=(12,2), sticky="w")
        ctk.CTkLabel(dz_hdr, image=self._icon_deezer, text="", width=28, height=28).pack(side="left", padx=(0, 8))
        self._lbl_dz_title = ctk.CTkLabel(dz_hdr, text="", font=ctk.CTkFont(size=13, weight="bold")); self._lbl_dz_title.pack(side="left")
        self._lbl_dz_badge = ctk.CTkLabel(dzf, text="", font=ctk.CTkFont(size=11),
                                          text_color="#2ecc71" if dz.HAS_DEEZER_DIRECT else "#e67e22")
        self._lbl_dz_badge.grid(row=1, column=0, padx=14, pady=(0,4), sticky="w")
        dz_inst = ctk.CTkFrame(dzf, fg_color=DEEZER_PANEL, corner_radius=8)
        dz_inst.grid(row=2, column=0, padx=14, pady=(0,8), sticky="ew")
        self._dz_step_lbls = []
        for step_key in ["dz_step1","dz_step2","dz_step3"]:
            lbl = ctk.CTkLabel(dz_inst, text="", font=ctk.CTkFont(size=11), text_color=TXT_DZ, anchor="w"); lbl.pack(padx=10, pady=2, anchor="w")
            self._dz_step_lbls.append((step_key, lbl))
        self._lbl_dz_arl = ctk.CTkLabel(dzf, text="", font=ctk.CTkFont(size=12)); self._lbl_dz_arl.grid(row=3, column=0, padx=14, pady=(4,2), sticky="w")
        self._dz_arl_entry = ctk.CTkEntry(dzf, height=36, font=ctk.CTkFont(size=11), show="*", placeholder_text=self.t("dz_arl_ph"))
        self._dz_arl_entry.grid(row=4, column=0, padx=14, pady=(0,6), sticky="ew")
        if (v := self._get_secret("deezer_arl")): self._dz_arl_entry.insert(0, v)
        self._lbl_dz_status = ctk.CTkLabel(dzf, text="", font=ctk.CTkFont(size=11), text_color="#888")
        self._lbl_dz_status.grid(row=5, column=0, padx=14, pady=(0,4), sticky="w")
        dz_btn_row = ctk.CTkFrame(dzf, fg_color="transparent"); dz_btn_row.grid(row=6, column=0, padx=14, pady=(0,8), sticky="ew")
        dz_btn_row.grid_columnconfigure((0, 1), weight=1)
        self._btn_dz_save = ctk.CTkButton(dz_btn_row, text="", height=36, command=self._save_deezer_arl); self._btn_dz_save.grid(row=0, column=0, padx=(0,4), sticky="ew")
        self._btn_dz_test = ctk.CTkButton(dz_btn_row, text="", height=36, fg_color="#1a3a5a", hover_color="#2a5a8a",
                                          command=self._test_deezer_arl); self._btn_dz_test.grid(row=0, column=1, padx=(4,0), sticky="ew")

        # Fallback YouTube Music
        fb = ctk.CTkFrame(dzf, fg_color=SUB_PANEL, corner_radius=8)
        fb.grid(row=7, column=0, padx=14, pady=(0, 14), sticky="ew"); fb.grid_columnconfigure(0, weight=1)
        fb_row = ctk.CTkFrame(fb, fg_color="transparent"); fb_row.grid(row=0, column=0, padx=12, pady=(10, 4), sticky="ew"); fb_row.grid_columnconfigure(0, weight=1)
        self._lbl_dz_fallback_title = ctk.CTkLabel(fb_row, text="", font=ctk.CTkFont(size=12, weight="bold")); self._lbl_dz_fallback_title.grid(row=0, column=0, sticky="w")
        self._dz_fallback_var = ctk.BooleanVar(value=self._config.get("deezer_yt_fallback", True))
        ctk.CTkSwitch(fb_row, text="", variable=self._dz_fallback_var, onvalue=True, offvalue=False,
                      width=46, height=24, command=self._save_deezer_fallback_pref).grid(row=0, column=1)
        self._lbl_dz_fallback_desc = ctk.CTkLabel(fb, text="", font=ctk.CTkFont(size=11), text_color="#888", justify="left", anchor="w")
        self._lbl_dz_fallback_desc.grid(row=1, column=0, padx=12, pady=(0, 10), sticky="w")

        # Connexions simultanées
        par = ctk.CTkFrame(dzf, fg_color=SUB_PANEL, corner_radius=8)
        par.grid(row=8, column=0, padx=14, pady=(0, 14), sticky="ew"); par.grid_columnconfigure(0, weight=1)
        par_hdr = ctk.CTkFrame(par, fg_color="transparent"); par_hdr.grid(row=0, column=0, padx=12, pady=(10, 2), sticky="ew"); par_hdr.grid_columnconfigure(0, weight=1)
        self._lbl_dz_par_title = ctk.CTkLabel(par_hdr, text="", font=ctk.CTkFont(size=12, weight="bold")); self._lbl_dz_par_title.grid(row=0, column=0, sticky="w")
        par_init = self._config.get("deezer_parallel", 3)
        self._lbl_dz_par_val = ctk.CTkLabel(par_hdr, text=str(par_init), font=ctk.CTkFont(size=12, weight="bold"), text_color="#4a90d9", width=24)
        self._lbl_dz_par_val.grid(row=0, column=1)
        par_slider = ctk.CTkSlider(par, from_=1, to=10, number_of_steps=9, command=self._on_dz_parallel_change)
        par_slider.set(par_init); par_slider.grid(row=1, column=0, padx=12, pady=(2, 4), sticky="ew")
        self._lbl_dz_par_hint = ctk.CTkLabel(par, text="", font=ctk.CTkFont(size=10), text_color="#666", justify="left", anchor="w")
        self._lbl_dz_par_hint.grid(row=2, column=0, padx=12, pady=(0, 10), sticky="w")

        # ── Limite de vitesse (0 = illimité, 1..20 MB/s) ─────────────────────
        sl_frame = ctk.CTkFrame(tab); sl_frame.grid(row=5, column=0, pady=(0,8), sticky="ew"); sl_frame.grid_columnconfigure(0, weight=1)
        self._lbl_speed_limit_title = ctk.CTkLabel(sl_frame, text="", font=ctk.CTkFont(size=13, weight="bold"))
        self._lbl_speed_limit_title.grid(row=0, column=0, padx=14, pady=(12,4), sticky="w")
        sl_inner = ctk.CTkFrame(sl_frame, fg_color="transparent"); sl_inner.grid(row=1, column=0, padx=14, pady=(0,12), sticky="ew"); sl_inner.grid_columnconfigure(0, weight=1)
        self._speed_limit_var = ctk.IntVar(value=self._speed_limit // 1_048_576 if self._speed_limit > 0 else 0)
        self._lbl_speed_limit_val = ctk.CTkLabel(sl_inner, text="", font=ctk.CTkFont(size=12, weight="bold"), text_color="#4a90d9", width=120, anchor="e")
        self._lbl_speed_limit_val.grid(row=0, column=1, padx=(8,0))
        ctk.CTkSlider(sl_inner, from_=0, to=20, number_of_steps=20, variable=self._speed_limit_var,
                      command=self._on_speed_limit_change).grid(row=0, column=0, sticky="ew")

        # ── Sous-titres ──────────────────────────────────────────────────────
        sub_frame = ctk.CTkFrame(tab); sub_frame.grid(row=6, column=0, pady=(0,8), sticky="ew"); sub_frame.grid_columnconfigure(0, weight=1)
        self._lbl_subtitle_title = ctk.CTkLabel(sub_frame, text="", font=ctk.CTkFont(size=13, weight="bold"))
        self._lbl_subtitle_title.grid(row=0, column=0, padx=14, pady=(12,4), sticky="w")
        sub_inner = ctk.CTkFrame(sub_frame, fg_color="transparent"); sub_inner.grid(row=1, column=0, padx=14, pady=(0,12), sticky="ew")
        self._subtitle_btns = {}
        for col, (val, key) in enumerate(_SUBTITLE_OPTIONS):
            btn = ctk.CTkButton(sub_inner, text="", width=110, height=34, command=lambda v=val: self._on_subtitle_change(v))
            btn.grid(row=0, column=col, padx=4)
            self._subtitle_btns[val] = (btn, key)
        self._highlight_subtitle_btn()

        # ── Aide / tutoriel ──────────────────────────────────────────────────
        help_frame = ctk.CTkFrame(tab); help_frame.grid(row=7, column=0, pady=(0, 8), sticky="ew"); help_frame.grid_columnconfigure(0, weight=1)
        self._lbl_help_title = ctk.CTkLabel(help_frame, text="", font=ctk.CTkFont(size=13, weight="bold")); self._lbl_help_title.grid(row=0, column=0, padx=14, pady=(12, 6), sticky="w")
        self._lbl_help_desc = ctk.CTkLabel(help_frame, text="", font=ctk.CTkFont(size=11), text_color="#888"); self._lbl_help_desc.grid(row=1, column=0, padx=14, pady=(0, 6), sticky="w")
        self._btn_help = ctk.CTkButton(help_frame, text="", height=38, fg_color="#1a3a5a", hover_color="#2a5a8a",
                                       command=self._show_onboarding); self._btn_help.grid(row=2, column=0, padx=14, pady=(0, 14), sticky="ew")

        # ── Options : presse-papier / synchro / paroles ──────────────────────
        op = ctk.CTkFrame(tab); op.grid(row=11, column=0, pady=(0, 8), sticky="ew"); op.grid_columnconfigure(0, weight=1)
        self._opt_switches = []
        for i, (key, title_key, lbl_key) in enumerate([("clipboard_watch", "clipwatch_title", "clipwatch_lbl"),
                                                        ("playlist_sync", "sync_title", "sync_lbl"),
                                                        ("lyrics", "lyrics_title", "lyrics_lbl")]):
            var = ctk.BooleanVar(value=self._config.get(key, True))
            ttl = ctk.CTkLabel(op, text="", font=ctk.CTkFont(size=13, weight="bold"))
            ttl.grid(row=i * 2, column=0, padx=14, pady=(12 if i == 0 else 6, 0), sticky="w")
            sw = ctk.CTkSwitch(op, text="", variable=var, command=lambda k=key, v=var: self._set_option(k, v.get()))
            sw.grid(row=i * 2 + 1, column=0, padx=14, pady=(2, 12 if i == 2 else 4), sticky="w")
            self._opt_switches.append((ttl, title_key, sw, lbl_key))

        # ── Cookies du navigateur ────────────────────────────────────────────
        ck = ctk.CTkFrame(tab); ck.grid(row=8, column=0, pady=(0, 8), sticky="ew"); ck.grid_columnconfigure(0, weight=1)
        self._lbl_ck_title = ctk.CTkLabel(ck, text="", font=ctk.CTkFont(size=13, weight="bold")); self._lbl_ck_title.grid(row=0, column=0, padx=14, pady=(12, 4), sticky="w")
        self._lbl_ck_hint = ctk.CTkLabel(ck, text="", font=ctk.CTkFont(size=11), text_color="#888", justify="left"); self._lbl_ck_hint.grid(row=1, column=0, padx=14, pady=(0, 6), sticky="w")
        ck_row = ctk.CTkFrame(ck, fg_color="transparent"); ck_row.grid(row=2, column=0, padx=14, pady=(0, 12), sticky="ew"); ck_row.grid_columnconfigure(1, weight=1)
        self._ck_var = ctk.StringVar()
        self._ck_menu = ctk.CTkOptionMenu(ck_row, variable=self._ck_var, values=[""], width=180, command=self._on_cookies_change)
        self._ck_menu.grid(row=0, column=0)
        self._lbl_ck_file = ctk.CTkLabel(ck_row, text="", font=ctk.CTkFont(size=11), text_color="#888", anchor="w")
        self._lbl_ck_file.grid(row=0, column=1, padx=8, sticky="ew")
        self._btn_ck_file = ctk.CTkButton(ck_row, text="", width=90, height=30, command=self._choose_cookies_file)
        self._btn_ck_file.grid(row=0, column=2)

        # ── Mises à jour ─────────────────────────────────────────────────────
        up = ctk.CTkFrame(tab); up.grid(row=9, column=0, pady=(0, 8), sticky="ew"); up.grid_columnconfigure(0, weight=1)
        self._lbl_upd_title = ctk.CTkLabel(up, text="", font=ctk.CTkFont(size=13, weight="bold")); self._lbl_upd_title.grid(row=0, column=0, padx=14, pady=(12, 4), sticky="w")
        self._lbl_upd_versions = ctk.CTkLabel(up, text="", font=ctk.CTkFont(size=11), text_color="#888", justify="left"); self._lbl_upd_versions.grid(row=1, column=0, padx=14, pady=(0, 6), sticky="w")
        self._upd_auto_var = ctk.BooleanVar(value=self._config.get("auto_update", True))
        self._sw_upd_auto = ctk.CTkSwitch(up, text="", variable=self._upd_auto_var, command=self._on_auto_update_change)
        self._sw_upd_auto.grid(row=2, column=0, padx=14, pady=(0, 6), sticky="w")
        self._btn_upd_check = ctk.CTkButton(up, text="", height=36, fg_color="#1a3a5a", hover_color="#2a5a8a",
                                            command=lambda: self._check_updates(manual=True))
        self._btn_upd_check.grid(row=3, column=0, padx=14, pady=(0, 4), sticky="ew")
        self._lbl_upd_status = ctk.CTkLabel(up, text="", font=ctk.CTkFont(size=11), text_color="#888", wraplength=600, justify="left")
        self._lbl_upd_status.grid(row=4, column=0, padx=14, pady=(0, 12), sticky="w")

        # ── Diagnostic ───────────────────────────────────────────────────────
        dg = ctk.CTkFrame(tab); dg.grid(row=10, column=0, pady=(0, 8), sticky="ew"); dg.grid_columnconfigure((0, 1), weight=1)
        self._lbl_diag_title = ctk.CTkLabel(dg, text="", font=ctk.CTkFont(size=13, weight="bold")); self._lbl_diag_title.grid(row=0, column=0, columnspan=2, padx=14, pady=(12, 4), sticky="w")
        self._lbl_diag_desc = ctk.CTkLabel(dg, text="", font=ctk.CTkFont(size=11), text_color="#888"); self._lbl_diag_desc.grid(row=1, column=0, columnspan=2, padx=14, pady=(0, 6), sticky="w")
        self._btn_diag_copy = ctk.CTkButton(dg, text="", height=36, command=self._copy_report)
        self._btn_diag_copy.grid(row=2, column=0, padx=(14, 4), pady=(0, 14), sticky="ew")
        self._btn_diag_open = ctk.CTkButton(dg, text="", height=36, fg_color=BTN_GREY2, hover_color=BTN_GREY_HOV,
                                            command=lambda: open_in_explorer(LOG_DIR))
        self._btn_diag_open.grid(row=2, column=1, padx=(4, 14), pady=(0, 14), sticky="ew")

    def _refresh_texts_settings(self):
        t = self.t
        self._lbl_theme_title.configure(text=t("settings_theme")); self._lbl_theme_note.configure(text=t("settings_theme_note"))
        self._lbl_cache_title.configure(text=t("cache_title"))
        self._btn_clr_cache.configure(text=t("settings_cache_clr")); self._btn_mkshortcut.configure(text=t("settings_shortcut"))
        self._lbl_speed_limit_title.configure(text=t("speed_limit_lbl"))
        self._lbl_speed_limit_val.configure(text=self._speed_limit_label())
        self._lbl_subtitle_title.configure(text=t("subtitle_lbl"))
        for val, (btn, key) in self._subtitle_btns.items():
            btn.configure(text=t(key))
        # Spotify
        self._lbl_sp_title.configure(text=t("sp_title")); self._lbl_sp_hint.configure(text=t("sp_hint"))
        self._btn_sp_dev.configure(text=t("sp_open_dev")); self._lbl_sp_id.configure(text=t("sp_client_id"))
        self._lbl_sp_secret_lbl.configure(text=t("sp_client_secret")); self._btn_sp_save.configure(text=t("sp_save"))
        for key, lbl in self._sp_step_lbls: lbl.configure(text=t(key))
        if self._config.get("spotify_client_id") and self._get_secret("spotify_client_secret"):
            self._lbl_sp_status.configure(text=t("sp_status_ok"), text_color="#2ecc71")
        # Deezer
        self._lbl_dz_title.configure(text=t("dz_title")); self._lbl_dz_arl.configure(text=t("dz_arl_lbl"))
        self._lbl_dz_badge.configure(text=t("dz_enabled") if dz.HAS_DEEZER_DIRECT else t("dz_disabled"))
        self._btn_dz_save.configure(text=t("dz_save")); self._btn_dz_test.configure(text=t("dz_test"))
        for key, lbl in self._dz_step_lbls: lbl.configure(text=t(key))
        if self._get_secret("deezer_arl"):
            self._lbl_dz_status.configure(text=t("dz_arl_ok"), text_color="#2ecc71")
        self._lbl_dz_fallback_title.configure(text=t("dz_fallback_title"))
        self._lbl_dz_par_title.configure(text=t("dz_parallel_title")); self._lbl_dz_par_hint.configure(text=t("dz_parallel_hint"))
        self._update_dz_fallback_label()
        # Aide
        self._lbl_help_title.configure(text=t("help_section_title")); self._lbl_help_desc.configure(text=t("help_section_desc"))
        self._btn_help.configure(text=t("help_btn"))
        for ttl, title_key, sw, lbl_key in self._opt_switches:
            ttl.configure(text=t(title_key)); sw.configure(text=t(lbl_key))
        # Cookies
        self._lbl_ck_title.configure(text=t("cookies_title")); self._lbl_ck_hint.configure(text=t("cookies_hint"))
        self._ck_menu.configure(values=[self._cookie_label(k) for k in _COOKIE_SOURCES])
        self._ck_var.set(self._cookie_label(self._config.get("cookies_source", "none")))
        self._btn_ck_file.configure(text=t("cookies_choose"))
        self._update_cookie_widgets()
        # Mises à jour / diagnostic
        self._lbl_upd_title.configure(text=t("upd_title")); self._lbl_upd_versions.configure(text=self._versions_text())
        self._sw_upd_auto.configure(text=t("upd_auto")); self._btn_upd_check.configure(text=t("upd_check_btn"))
        self._lbl_diag_title.configure(text=t("diag_title")); self._lbl_diag_desc.configure(text=t("diag_desc"))
        self._btn_diag_copy.configure(text=t("diag_copy")); self._btn_diag_open.configure(text=t("diag_open"))

    # ── Actions ──────────────────────────────────────────────────────────────

    def _speed_limit_label(self):
        v = self._speed_limit_var.get()
        return self.t("speed_limit_none") if v == 0 else f"{v} MB/s"

    def _on_speed_limit_change(self, val):
        mb = int(float(val))
        self._speed_limit = mb * 1_048_576 if mb > 0 else 0
        self._lbl_speed_limit_val.configure(text=self._speed_limit_label())
        self._save_config()

    def _highlight_subtitle_btn(self):
        for val, (btn, _) in self._subtitle_btns.items():
            btn.configure(fg_color="#4a90d9" if val == self._subtitle_mode else BTN_GREY)

    def _on_subtitle_change(self, val):
        # Avant : la surbrillance comparait des textes de boutons et ne suivait pas toujours le clic
        self._subtitle_mode = val; self._save_config()
        self._highlight_subtitle_btn()

    def _set_theme(self, val):
        self._config["theme"] = val; save_json(CONFIG_FILE, self._config)
        for v, b in self._theme_btns.items():
            b.configure(fg_color="#4a90d9" if v == val else BTN_GREY)
        messagebox.showinfo("Theme", self.t("settings_theme_note"))

    def _clear_cache(self):
        try:
            shutil.rmtree(THUMB_DIR)
        except OSError:
            pass
        os.makedirs(THUMB_DIR, exist_ok=True)
        try: os.remove(INFO_CACHE)
        except OSError: pass
        self._info_cache = {}
        self._lbl_cache_size.configure(text=_fmt_size(get_cache_size_kb()))
        messagebox.showinfo("Cache", self.t("settings_cache_cleared"))

    def _recreate_shortcut(self):
        ok = create_desktop_shortcut()
        messagebox.showinfo(APP_NAME, self.t("settings_shortcut_ok") if ok else self.t("shortcut_fail"))

    def _save_spotify_creds(self):
        cid = self._sp_id_entry.get().strip(); sec = self._sp_secret_entry.get().strip()
        self._config["spotify_client_id"] = cid
        self._set_secret("spotify_client_secret", sec)
        save_json(CONFIG_FILE, self._config)
        ok = bool(cid and sec)
        self._lbl_sp_status.configure(text=self.t("sp_status_ok") if ok else self.t("dz_arl_empty"),
                                      text_color="#2ecc71" if ok else "#f0a500")

    def _save_deezer_arl(self):
        arl = self._dz_arl_entry.get().strip()
        self._set_secret("deezer_arl", arl)
        save_json(CONFIG_FILE, self._config)
        self._lbl_dz_status.configure(text=self.t("dz_arl_ok") if arl else self.t("dz_arl_empty"),
                                      text_color="#2ecc71" if arl else "#f0a500")

    def _test_deezer_arl(self):
        arl = self._dz_arl_entry.get().strip()
        if not arl:
            self._lbl_dz_status.configure(text=self.t("dz_arl_missing"), text_color="#e74c3c"); return
        if not dz.HAS_DEEZER_DIRECT:
            self._lbl_dz_status.configure(text=self.t("dz_crypto_missing"), text_color="#e74c3c"); return
        self._lbl_dz_status.configure(text=self.t("dz_connecting"), text_color="#f0a500")
        def _test():
            try:
                dz.session(arl)
                self.after(0, lambda: self._lbl_dz_status.configure(text=self.t("dz_connected"), text_color="#2ecc71"))
            except Exception as e:
                msg = self.t("dz_connect_fail") + str(e)
                self.after(0, lambda: self._lbl_dz_status.configure(text=msg, text_color="#e74c3c"))
        threading.Thread(target=_test, daemon=True).start()

    def _save_deezer_fallback_pref(self):
        self._config["deezer_yt_fallback"] = self._dz_fallback_var.get()
        save_json(CONFIG_FILE, self._config)
        self._update_dz_fallback_label()

    def _update_dz_fallback_label(self):
        on = self._dz_fallback_var.get()
        self._lbl_dz_fallback_desc.configure(text=self.t("dz_fallback_on" if on else "dz_fallback_off"),
                                             text_color="#888" if on else "#e67e22")

    # ── Cookies ──────────────────────────────────────────────────────────────

    def _cookie_label(self, key):
        if key == "none": return self.t("cookies_none")
        if key == "file": return self.t("cookies_file")
        return _COOKIE_SOURCES.get(key, key)

    def _on_cookies_change(self, label):
        key = next((k for k in _COOKIE_SOURCES if self._cookie_label(k) == label), "none")
        self._config["cookies_source"] = key
        save_json(CONFIG_FILE, self._config)
        if key == "file" and not self._config.get("cookies_file"):
            self._choose_cookies_file()
        self._update_cookie_widgets()

    def _choose_cookies_file(self):
        p = filedialog.askopenfilename(filetypes=[("cookies.txt", "*.txt"), ("All files", "*.*")])
        if p:
            self._config["cookies_file"] = p; self._config["cookies_source"] = "file"
            save_json(CONFIG_FILE, self._config)
            self._ck_var.set(self._cookie_label("file"))
        self._update_cookie_widgets()

    def _update_cookie_widgets(self):
        is_file = self._config.get("cookies_source") == "file"
        path = self._config.get("cookies_file", "")
        self._lbl_ck_file.configure(text=(os.path.basename(path) if path else self.t("cookies_file_missing")) if is_file else "")
        if is_file: self._btn_ck_file.grid()
        else: self._btn_ck_file.grid_remove()

    # ── Mises à jour / diagnostic ────────────────────────────────────────────

    def _set_option(self, key, value):
        self._config[key] = bool(value)
        save_json(CONFIG_FILE, self._config)
        if key == "clipboard_watch" and not value:
            self._hide_toast()

    def _on_auto_update_change(self):
        self._config["auto_update"] = bool(self._upd_auto_var.get())
        save_json(CONFIG_FILE, self._config)

    def _copy_report(self):
        info = [f"{APP_NAME} {VERSION}", self._versions_text().replace("\n", " "),
                f"Windows : {platform.platform()}", f"Python : {platform.python_version()}",
                f"exe : {getattr(sys, 'frozen', False)} | installé : {is_installed_copy()}",
                f"ffmpeg : {self._ffmpeg} | Deezer Direct : {dz.HAS_DEEZER_DIRECT}",
                f"cookies : {self._config.get('cookies_source', 'none')}"]
        self.clipboard_clear()
        self.clipboard_append(build_report(info))
        messagebox.showinfo(APP_NAME, self.t("diag_copied"))

    def _on_dz_parallel_change(self, val):
        n = int(float(val))
        self._config["deezer_parallel"] = n
        save_json(CONFIG_FILE, self._config)
        self._lbl_dz_par_val.configure(text=str(n))
