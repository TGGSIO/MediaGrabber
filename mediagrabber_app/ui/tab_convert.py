"""Onglet Convertir (ffmpeg)."""

import os
import subprocess
import threading
from tkinter import filedialog, messagebox

import customtkinter as ctk

from ..i18n import CONV_FMTS
from ..logs import log
from ..paths import FFMPEG_EXE, MEDIA_EXTS, NO_WINDOW
from ..utils import list_media
from ..version import APP_NAME
from .constants import TAB_CONV, BTN_GREY, BTN_GREY_HOV


class ConvertTabMixin:

    def _build_tab_conv(self):
        tab = self._tabs.tab(self._tab(TAB_CONV)); tab.grid_columnconfigure(0, weight=1); tab.grid_rowconfigure(2, weight=1)
        sc = ctk.CTkFrame(tab); sc.grid(row=0, column=0, pady=(0,8), sticky="ew"); sc.grid_columnconfigure(0, weight=1)
        self._lbl_csrc = ctk.CTkLabel(sc, text="", font=ctk.CTkFont(size=13, weight="bold")); self._lbl_csrc.grid(row=0, column=0, padx=14, pady=(12,4), sticky="w")
        rs = ctk.CTkFrame(sc, fg_color="transparent"); rs.grid(row=1, column=0, padx=14, pady=(0,12), sticky="ew"); rs.grid_columnconfigure(0, weight=1)
        self._lbl_cfile = ctk.CTkLabel(rs, text="", text_color="#888", font=ctk.CTkFont(size=12), anchor="w"); self._lbl_cfile.grid(row=0, column=0, sticky="ew")
        self._btn_cbrowse = ctk.CTkButton(rs, width=108, height=38, command=self._browse_conv); self._btn_cbrowse.grid(row=0, column=1, padx=(8,0))
        self._btn_cfolder = ctk.CTkButton(rs, width=96, height=38, fg_color=BTN_GREY, hover_color=BTN_GREY_HOV,
                                          command=self._browse_conv_folder)
        self._btn_cfolder.grid(row=0, column=2, padx=(6,0))
        opt2 = ctk.CTkFrame(tab); opt2.grid(row=1, column=0, pady=(0,8), sticky="ew"); opt2.grid_columnconfigure((0,1), weight=1)
        self._lbl_cfmt = ctk.CTkLabel(opt2, text="", font=ctk.CTkFont(size=13, weight="bold")); self._lbl_cfmt.grid(row=0, column=0, padx=14, pady=(12,4), sticky="w")
        self._cfmt_var = ctk.StringVar(value="MP3")
        ctk.CTkOptionMenu(opt2, values=CONV_FMTS, variable=self._cfmt_var, height=38).grid(row=1, column=0, padx=14, pady=(0,12), sticky="ew")
        self._lbl_cdir = ctk.CTkLabel(opt2, text="", font=ctk.CTkFont(size=13, weight="bold")); self._lbl_cdir.grid(row=0, column=1, padx=14, pady=(12,4), sticky="w")
        rcd = ctk.CTkFrame(opt2, fg_color="transparent"); rcd.grid(row=1, column=1, padx=14, pady=(0,12), sticky="ew"); rcd.grid_columnconfigure(0, weight=1)
        self._lbl_cdir_p = ctk.CTkLabel(rcd, text="", text_color="#888", font=ctk.CTkFont(size=11), anchor="w"); self._lbl_cdir_p.grid(row=0, column=0, sticky="ew")
        ctk.CTkButton(rcd, text="[..]", width=42, height=38, command=self._choose_conv_folder).grid(row=0, column=1, padx=(8,0))
        clc = ctk.CTkFrame(tab); clc.grid(row=2, column=0, pady=(0,8), sticky="nsew"); clc.grid_columnconfigure(0, weight=1); clc.grid_rowconfigure(1, weight=1)
        self._lbl_conv_log_title = ctk.CTkLabel(clc, text=self.t("conv_log_title"), font=ctk.CTkFont(size=13, weight="bold")); self._lbl_conv_log_title.grid(row=0, column=0, padx=14, pady=(10,2), sticky="w")
        self._conv_log_box = ctk.CTkTextbox(clc, font=ctk.CTkFont(size=12, family="Courier New"), height=160, wrap="word")
        self._conv_log_box.grid(row=1, column=0, padx=14, pady=(0,12), sticky="nsew"); self._conv_log_box.configure(state="disabled")
        self._conv_prog = ctk.CTkProgressBar(tab, height=10, corner_radius=6)
        self._conv_prog.grid(row=3, column=0, pady=(0,4), sticky="ew"); self._conv_prog.set(0)
        self._lbl_cstatus = ctk.CTkLabel(tab, text="", text_color="#888", font=ctk.CTkFont(size=12)); self._lbl_cstatus.grid(row=4, column=0, pady=(0,4), sticky="w")
        self._btn_conv = ctk.CTkButton(tab, height=46, font=ctk.CTkFont(size=15, weight="bold"), command=self._start_convert)
        self._btn_conv.grid(row=5, column=0, pady=(0,10), sticky="ew")

    def _refresh_texts_conv(self):
        t = self.t
        self._lbl_csrc.configure(text=t("conv_src_lbl")); self._btn_cbrowse.configure(text=t("conv_browse"))
        self._lbl_cfmt.configure(text=t("conv_fmt_lbl")); self._lbl_cdir.configure(text=t("conv_dir_lbl"))
        self._btn_conv.configure(text=t("conv_btn")); self._lbl_cdir_p.configure(text=self._short(self._conv_folder))
        self._btn_cfolder.configure(text=t("conv_folder_btn"))
        self._conv_show_files()
        self._lbl_conv_log_title.configure(text=t("conv_log_title"))

    def _conv_show_files(self):
        # Couleur adaptée au thème (avant : texte blanc invisible en mode clair)
        n = len(self._conv_files)
        if not n:
            self._lbl_cfile.configure(text=self.t("no_file"), text_color="#888")
        else:
            txt = os.path.basename(self._conv_files[0]) if n == 1 else self.t("conv_n_files").format(n=n)
            self._lbl_cfile.configure(text=txt, text_color=("gray10", "gray90"))

    def _conv_set_files(self, files):
        self._conv_files = [f for f in files if os.path.isfile(f) and f.lower().endswith(MEDIA_EXTS)]
        self._conv_show_files()

    def _browse_conv(self):
        exts = " ".join("*" + e for e in MEDIA_EXTS)
        files = filedialog.askopenfilenames(filetypes=[("Video/Audio", exts), (self.t("hist_filter_all"), "*.*")])
        if files: self._conv_set_files(list(files))

    def _browse_conv_folder(self):
        d = filedialog.askdirectory()
        if d: self._conv_set_files(sorted(list_media(d)))

    def _choose_conv_folder(self):
        f = filedialog.askdirectory(initialdir=self._conv_folder)
        if f: self._conv_folder = f; self._lbl_cdir_p.configure(text=self._short(f)); self._save_config()

    def _conv_log(self, msg):
        self._conv_log_box.configure(state="normal"); self._conv_log_box.insert("end", msg+"\n")
        self._conv_log_box.see("end"); self._conv_log_box.configure(state="disabled")

    def _start_convert(self):
        if not self._conv_files: messagebox.showwarning(APP_NAME, self.t("no_file")); return
        if not self._ffmpeg: messagebox.showerror(APP_NAME, self.t("no_ffmpeg")); return
        ext = self._cfmt_var.get().lower()
        jobs = []
        for src in self._conv_files:
            base = os.path.splitext(os.path.basename(src))[0]
            dst = os.path.join(self._conv_folder, f"{base}.{ext}")
            # Même format + même dossier : ffmpeg -y écrasait le fichier source pendant
            # qu'il le lisait (fichier détruit)
            if os.path.normcase(os.path.abspath(dst)) == os.path.normcase(os.path.abspath(src)):
                dst = os.path.join(self._conv_folder, f"{base}_converted.{ext}")
            jobs.append((src, dst))
        self._btn_conv.configure(state="disabled", text="..."); self._conv_prog.set(0)
        self._lbl_cstatus.configure(text=self.t("conv_ing"), text_color="#f0a500")
        self._conv_log(f"\n>>  {len(jobs)} fichier(s) -> .{ext.upper()}")
        threading.Thread(target=self._conv_worker, args=(jobs,), daemon=True, name="convert").start()

    def _conv_worker(self, jobs):
        ok = 0
        try:
            for i, (src, dst) in enumerate(jobs, 1):
                self.after(0, self._lbl_cstatus.configure,
                           {"text": self.t("conv_progress").format(i=i, n=len(jobs), name=os.path.basename(src)),
                            "text_color": "#f0a500"})
                try:
                    proc = subprocess.run([FFMPEG_EXE, "-nostdin", "-i", src, "-y", dst],
                                          capture_output=True, text=True, encoding="utf-8", errors="replace", **NO_WINDOW)
                except OSError as e:
                    self.after(0, self._conv_log, self.t("log_error").format(msg=e)); continue
                if proc.returncode == 0:
                    ok += 1
                    self.after(0, self._conv_log, f"  OK  {os.path.basename(dst)}")
                else:
                    lines = (proc.stderr or "").strip().splitlines(); err = lines[-1] if lines else self.t("error")
                    log.warning("Conversion échouée %s : %s", src, err)
                    self.after(0, self._conv_log, f"  {os.path.basename(src)} : " + self.t("log_error").format(msg=err))
                self.after(0, self._conv_prog.set, i / len(jobs))
        finally:
            n = len(jobs)
            msg = self.t("conv_done") if n == 1 and ok == 1 else (
                self.t("conv_err") if n == 1 else self.t("conv_done_n").format(ok=ok, n=n))
            color = "#2ecc71" if ok == n else ("#e67e22" if ok else "#e74c3c")
            self.after(0, lambda: (self._lbl_cstatus.configure(text=msg, text_color=color),
                                   self._btn_conv.configure(state="normal", text=self.t("conv_btn"))))
