"""Onglet Télécharger : saisie URL, aperçu, journal, vitesse, import .txt, partage QR."""

import hashlib
import os
import subprocess
import sys
import threading
import time
import tkinter as tk
import urllib.request
from datetime import datetime
from io import BytesIO
from tkinter import filedialog, messagebox

import customtkinter as ctk
import yt_dlp
from PIL import Image

from ..i18n import format_labels
from ..logs import log
from ..media_info import available_text, estimate, fmt_size, fmt_time, parse_time, quality_summary
from ..utils import cache_key, is_media_url
from ..paths import HISTORY_FILE, INFO_CACHE, NO_WINDOW, THUMB_DIR
from ..storage import save_json
from ..utils import now_str, open_in_explorer
from ..version import APP_NAME, VERSION_SHORT
from .constants import (BTN_BLUE, BTN_BLUE_HOV, TAB_DL, BTN_GREY, BTN_GREY2, BTN_GREY_HOV, PANEL, CARD_INFO,
                        WARN_BG, WARN_TXT, CANVAS_BG, CANVAS_FILL, TOAST_BG)

try:
    import qrcode as _qrcode
    QRCODE_OK = True
except ImportError:
    QRCODE_OK = False

HISTORY_MAX = 5000


class DownloadTabMixin:

    def _build_tab_dl(self):
        tab = self._tabs.tab(self._tab(TAB_DL)); tab.grid_columnconfigure(0, weight=1); tab.grid_rowconfigure(5, weight=1)
        self._warn_frame = ctk.CTkFrame(tab, fg_color=WARN_BG, corner_radius=8)
        self._warn_frame.grid(row=0, column=0, pady=(0,6), sticky="ew")
        self._lbl_warn = ctk.CTkLabel(self._warn_frame, text="", font=ctk.CTkFont(size=12), text_color=WARN_TXT)
        self._lbl_warn.pack(padx=12, pady=8)
        if self._ffmpeg: self._warn_frame.grid_remove()
        uc = ctk.CTkFrame(tab); uc.grid(row=1, column=0, pady=(0,6), sticky="ew"); uc.grid_columnconfigure(0, weight=1)
        self._lbl_url = ctk.CTkLabel(uc, text="", font=ctk.CTkFont(size=13, weight="bold"))
        self._lbl_url.grid(row=0, column=0, padx=14, pady=(12,4), sticky="w")
        ru = ctk.CTkFrame(uc, fg_color="transparent"); ru.grid(row=1, column=0, padx=14, pady=(0,12), sticky="ew"); ru.grid_columnconfigure(0, weight=1)
        self._url_entry = ctk.CTkEntry(ru, height=42, font=ctk.CTkFont(size=13))
        self._url_entry.grid(row=0, column=0, sticky="ew", padx=(0,6))
        self._url_entry.bind("<Return>", lambda _: self._fetch_info())
        self._url_entry.bind("<FocusOut>", lambda _: self._auto_fetch())
        # Ctrl+V / saisie : aperçu automatique (avant : seulement après Entrée ou un clic ailleurs)
        self._url_entry.bind("<<Paste>>", lambda _: self.after(50, self._auto_fetch))
        self._url_entry.bind("<KeyRelease>", self._on_url_typed)
        self._url_typed_after = None
        self._btn_paste = ctk.CTkButton(ru, width=90, height=42, command=self._paste_url)
        self._btn_paste.grid(row=0, column=1, padx=(0,6))
        ctk.CTkButton(ru, text="X", width=42, height=42, fg_color=BTN_GREY, hover_color=BTN_GREY_HOV,
                      command=lambda: [self._url_entry.delete(0,"end"), self._hide_info()]).grid(row=0, column=2)
        # Bandeau "lien copié" (surveillance du presse-papier)
        self._toast = ctk.CTkFrame(uc, fg_color=TOAST_BG, corner_radius=8)
        self._toast.grid(row=2, column=0, padx=14, pady=(0,12), sticky="ew"); self._toast.grid_columnconfigure(0, weight=1)
        self._lbl_toast = ctk.CTkLabel(self._toast, text="", font=ctk.CTkFont(size=12), anchor="w")
        self._lbl_toast.grid(row=0, column=0, padx=10, pady=6, sticky="ew")
        self._btn_toast_add = ctk.CTkButton(self._toast, width=90, height=28, command=lambda: self._toast_action(False))
        self._btn_toast_add.grid(row=0, column=1, padx=(0,6))
        self._btn_toast_dl = ctk.CTkButton(self._toast, width=110, height=28, command=lambda: self._toast_action(True))
        self._btn_toast_dl.grid(row=0, column=2, padx=(0,6))
        ctk.CTkButton(self._toast, text="✕", width=28, height=28, fg_color=BTN_GREY, hover_color=BTN_GREY_HOV,
                      command=self._hide_toast).grid(row=0, column=3, padx=(0,8))
        self._toast.grid_remove(); self._toast_url = None; self._toast_after = None
        self._info_card = ctk.CTkFrame(tab, fg_color=CARD_INFO, corner_radius=10)
        self._info_card.grid(row=2, column=0, pady=(0,6), sticky="ew"); self._info_card.grid_columnconfigure(1, weight=1); self._info_card.grid_remove()
        self._lbl_thumb = ctk.CTkLabel(self._info_card, text="[vid]", font=ctk.CTkFont(size=20), width=160, height=90)
        self._lbl_thumb.grid(row=0, column=0, padx=12, pady=10, rowspan=4)
        self._lbl_vtitle = ctk.CTkLabel(self._info_card, text="", font=ctk.CTkFont(size=13, weight="bold"), wraplength=490, anchor="w", justify="left")
        self._lbl_vtitle.grid(row=0, column=1, padx=(0,12), pady=(12,2), sticky="ew")
        self._lbl_vmeta = ctk.CTkLabel(self._info_card, text="", font=ctk.CTkFont(size=12), text_color="#888", anchor="w")
        self._lbl_vmeta.grid(row=1, column=1, padx=(0,12), sticky="ew")
        self._lbl_vpl = ctk.CTkLabel(self._info_card, text="", font=ctk.CTkFont(size=12), text_color="#4a90d9", anchor="w")
        self._lbl_vpl.grid(row=2, column=1, padx=(0,12), sticky="ew")
        # Qualités réellement disponibles + ce que donnera le format choisi
        self._lbl_vqual = ctk.CTkLabel(self._info_card, text="", font=ctk.CTkFont(size=11), anchor="w", justify="left")
        self._lbl_vqual.grid(row=3, column=1, padx=(0,12), pady=(0,10), sticky="ew")
        self._shown_q = None
        opt = ctk.CTkFrame(tab); opt.grid(row=3, column=0, pady=(0,6), sticky="ew"); opt.grid_columnconfigure((0,1), weight=1)
        self._lbl_fmt = ctk.CTkLabel(opt, text="", font=ctk.CTkFont(size=13, weight="bold"))
        self._lbl_fmt.grid(row=0, column=0, padx=14, pady=(12,4), sticky="w")
        self._fmt_var = ctk.StringVar(value=self.t(self._config.get("format_key", "fmt_mp4_720")))
        self._fmt_var.trace_add("write", lambda *_: (self._save_config(), self._update_estimate()))
        ctk.CTkOptionMenu(opt, values=format_labels(self._lang), variable=self._fmt_var, height=40, dynamic_resizing=False
                          ).grid(row=1, column=0, padx=14, pady=(0,4), sticky="ew")
        # ── Extrait (début / fin) ──────────────────────────────────────────
        clip = ctk.CTkFrame(opt, fg_color="transparent"); clip.grid(row=2, column=0, padx=14, pady=(0,12), sticky="ew")
        self._lbl_clip = ctk.CTkLabel(clip, text="", font=ctk.CTkFont(size=11), text_color="#888")
        self._lbl_clip.grid(row=0, column=0, padx=(0,6))
        self._clip_start = ctk.CTkEntry(clip, width=80, height=28, font=ctk.CTkFont(size=11))
        self._clip_start.grid(row=0, column=1, padx=(0,4))
        self._clip_end = ctk.CTkEntry(clip, width=80, height=28, font=ctk.CTkFont(size=11))
        self._clip_end.grid(row=0, column=2)
        self._lbl_folder = ctk.CTkLabel(opt, text="", font=ctk.CTkFont(size=13, weight="bold"))
        self._lbl_folder.grid(row=0, column=1, padx=14, pady=(12,4), sticky="w")
        rf = ctk.CTkFrame(opt, fg_color="transparent"); rf.grid(row=1, column=1, padx=14, pady=(0,12), sticky="ew"); rf.grid_columnconfigure(0, weight=1)
        self._lbl_folder_p = ctk.CTkLabel(rf, text="", text_color="#888", font=ctk.CTkFont(size=11), anchor="w")
        self._lbl_folder_p.grid(row=0, column=0, sticky="ew")
        self._btn_choose = ctk.CTkButton(rf, width=94, height=40, command=self._choose_folder)
        self._btn_choose.grid(row=0, column=1, padx=(8,0))
        # ── File d'attente (masquée tant qu'elle est vide) ─────────────────
        self._queue_card = ctk.CTkFrame(tab)
        self._queue_card.grid(row=4, column=0, pady=(0,6), sticky="ew"); self._queue_card.grid_columnconfigure(0, weight=1)
        qh = ctk.CTkFrame(self._queue_card, fg_color="transparent"); qh.grid(row=0, column=0, padx=14, pady=(8,2), sticky="ew"); qh.grid_columnconfigure(0, weight=1)
        self._lbl_queue = ctk.CTkLabel(qh, text="", font=ctk.CTkFont(size=13, weight="bold")); self._lbl_queue.grid(row=0, column=0, sticky="w")
        self._btn_queue_clear = ctk.CTkButton(qh, width=150, height=26, fg_color=BTN_GREY, hover_color=BTN_GREY_HOV,
                                              font=ctk.CTkFont(size=11), command=self._queue_clear_finished)
        self._btn_queue_clear.grid(row=0, column=1)
        self._queue_list = ctk.CTkScrollableFrame(self._queue_card, height=96, fg_color="transparent")
        self._queue_list.grid(row=1, column=0, padx=8, pady=(0,8), sticky="ew"); self._queue_list.grid_columnconfigure(0, weight=1)
        self._queue_card.grid_remove()
        # Journal et graphe de vitesse côte à côte : empilés, le journal n'avait
        # plus de place (hauteur 0) dès que l'aperçu ou la file d'attente s'affichait.
        mid = ctk.CTkFrame(tab, fg_color="transparent"); mid.grid(row=5, column=0, pady=(0,4), sticky="nsew")
        mid.grid_columnconfigure(0, weight=3, uniform="mid"); mid.grid_columnconfigure(1, weight=2, uniform="mid"); mid.grid_rowconfigure(0, weight=1)
        lc = ctk.CTkFrame(mid); lc.grid(row=0, column=0, padx=(0,3), sticky="nsew"); lc.grid_columnconfigure(0, weight=1); lc.grid_rowconfigure(1, weight=1)
        lh = ctk.CTkFrame(lc, fg_color="transparent"); lh.grid(row=0, column=0, padx=14, pady=(10,2), sticky="ew"); lh.grid_columnconfigure(0, weight=1)
        self._lbl_log = ctk.CTkLabel(lh, text="", font=ctk.CTkFont(size=13, weight="bold")); self._lbl_log.grid(row=0, column=0, sticky="w")
        self._btn_clr_log = ctk.CTkButton(lh, width=72, height=28, fg_color=BTN_GREY, hover_color=BTN_GREY_HOV, font=ctk.CTkFont(size=11), command=self._clear_log)
        self._btn_clr_log.grid(row=0, column=1)
        self._log_box = ctk.CTkTextbox(lc, font=ctk.CTkFont(size=12, family="Courier New"), height=90, wrap="word")
        self._log_box.grid(row=1, column=0, padx=14, pady=(0,12), sticky="nsew"); self._log_box.configure(state="disabled")
        sg = ctk.CTkFrame(mid, fg_color=PANEL, corner_radius=6)
        sg.grid(row=0, column=1, padx=(3,0), sticky="nsew"); sg.grid_columnconfigure(0, weight=1); sg.grid_rowconfigure(1, weight=1)
        sg_hdr = ctk.CTkFrame(sg, fg_color="transparent"); sg_hdr.grid(row=0, column=0, padx=10, pady=(6,2), sticky="ew"); sg_hdr.grid_columnconfigure(0, weight=1)
        self._lbl_speed_title = ctk.CTkLabel(sg_hdr, text="", font=ctk.CTkFont(size=11, weight="bold"), text_color="#4a90d9"); self._lbl_speed_title.grid(row=0, column=0, sticky="w")
        self._lbl_speed_cur = ctk.CTkLabel(sg_hdr, text="--", font=ctk.CTkFont(size=11), text_color="#4a90d9"); self._lbl_speed_cur.grid(row=0, column=1, sticky="e")
        self._speed_canvas = tk.Canvas(sg, height=60, bg=CANVAS_BG[self._mode()], highlightthickness=0)
        self._speed_canvas.grid(row=1, column=0, padx=10, pady=(0,8), sticky="nsew")
        self._speed_canvas.bind("<Configure>", lambda _: self._redraw_speed())
        pf = ctk.CTkFrame(tab, fg_color="transparent"); pf.grid(row=7, column=0, pady=(0,4), sticky="ew"); pf.grid_columnconfigure(0, weight=1)
        self._progress = ctk.CTkProgressBar(pf, height=10, corner_radius=6)
        self._progress.grid(row=0, column=0, sticky="ew", pady=(0,3)); self._progress.set(0)
        sr = ctk.CTkFrame(pf, fg_color="transparent"); sr.grid(row=1, column=0, sticky="ew"); sr.grid_columnconfigure(0, weight=1)
        self._lbl_status = ctk.CTkLabel(sr, text="", text_color="#888", font=ctk.CTkFont(size=12)); self._lbl_status.grid(row=0, column=0, sticky="w")
        self._btn_open_folder = ctk.CTkButton(sr, width=150, height=28, fg_color=BTN_GREY2, hover_color=BTN_GREY_HOV,
                                              font=ctk.CTkFont(size=11), command=self._open_dl_folder)
        self._btn_open_folder.grid(row=0, column=1, padx=(8,0)); self._btn_open_folder.grid_remove()
        self._btn_qr = ctk.CTkButton(sr, width=160, height=28, fg_color="#1a4a3a", hover_color="#2a7a5a", font=ctk.CTkFont(size=11), command=self._show_qr)
        self._btn_qr.grid(row=0, column=2, padx=(6,0)); self._btn_qr.grid_remove()
        btn_row = ctk.CTkFrame(tab, fg_color="transparent"); btn_row.grid(row=8, column=0, pady=(0,4), sticky="ew"); btn_row.grid_columnconfigure(0, weight=1)
        self._btn_dl = ctk.CTkButton(btn_row, height=46, font=ctk.CTkFont(size=15, weight="bold"), command=self._toggle_dl)
        self._btn_dl.grid(row=0, column=0, sticky="ew")
        # Ajoute l'URL à la file sans lancer (ou pendant qu'un téléchargement tourne)
        self._btn_queue_add = ctk.CTkButton(btn_row, width=110, height=46, font=ctk.CTkFont(size=13, weight="bold"),
                                            fg_color="#2a3a5a", hover_color="#3a5a8a", command=self._queue_add_from_entry)
        self._btn_queue_add.grid(row=0, column=1, padx=(6,0))
        # ── Import .txt batch ──────────────────────────────────────────────
        txt_row = ctk.CTkFrame(tab, fg_color="transparent")
        txt_row.grid(row=9, column=0, pady=(0,10), sticky="ew")
        txt_row.grid_columnconfigure(0, weight=1)
        self._btn_import_txt = ctk.CTkButton(txt_row, height=34, fg_color="#2a2a3a", hover_color="#3a3a5a",
                                             font=ctk.CTkFont(size=12), command=self._import_txt_batch)
        self._btn_import_txt.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self._lbl_txt_info = ctk.CTkLabel(txt_row, text="", font=ctk.CTkFont(size=11), text_color="#666", anchor="w")
        self._lbl_txt_info.grid(row=0, column=1)
        self._log("=" * 42); self._log(f"  {APP_NAME} {VERSION_SHORT}  -  " + self.t("ready")); self._log("=" * 42)

    def _refresh_texts_dl(self):
        t = self.t
        self._lbl_url.configure(text=t("url_lbl")); self._url_entry.configure(placeholder_text=t("url_ph"))
        self._btn_paste.configure(text=t("paste")); self._lbl_fmt.configure(text=t("fmt_lbl"))
        self._lbl_folder.configure(text=t("folder_lbl")); self._btn_choose.configure(text=t("choose"))
        self._lbl_log.configure(text=t("log_lbl")); self._btn_clr_log.configure(text=t("clr_log"))
        self._lbl_speed_title.configure(text=t("speed_lbl"))
        self._lbl_folder_p.configure(text=self._short(self._out_folder))
        self._btn_qr.configure(text=t("qr_btn"))
        if not self._is_downloading:
            self._lbl_status.configure(text=t("ready")); self._btn_dl.configure(text=t("dl_btn"))
        else:
            self._btn_dl.configure(text=t("cancel_btn"))
        self._lbl_warn.configure(text=t("warn_ffmpeg"))
        self._btn_open_folder.configure(text=t("open_folder"))
        self._btn_import_txt.configure(text=t("import_txt_btn"))
        self._btn_queue_add.configure(text=t("queue_add_btn"))
        self._btn_queue_clear.configure(text=t("queue_clear_done"))
        self._lbl_clip.configure(text=t("clip_lbl"))
        self._clip_start.configure(placeholder_text=t("clip_start")); self._clip_end.configure(placeholder_text=t("clip_end"))
        self._btn_toast_add.configure(text=t("clip_toast_add")); self._btn_toast_dl.configure(text=t("clip_toast_dl"))
        self._queue_render()

    # ── URL / aperçu ─────────────────────────────────────────────────────────

    def _choose_folder(self):
        f = filedialog.askdirectory(initialdir=self._out_folder)
        if f: self._out_folder = f; self._lbl_folder_p.configure(text=self._short(f)); self._save_config()

    def _paste_url(self):
        try:
            txt = self.clipboard_get().strip()
        except tk.TclError:
            return  # presse-papier vide ou non textuel
        self._url_entry.delete(0, "end"); self._url_entry.insert(0, txt); self._fetch_info()

    def _auto_fetch(self):
        url = self._url_entry.get().strip()
        if url.startswith(("http://", "https://")) and url != self._last_url: self._fetch_info()

    def _on_url_typed(self, _event=None):
        # Petit délai : on attend que la saisie soit finie avant de lancer l'aperçu
        if self._url_typed_after: self.after_cancel(self._url_typed_after)
        self._url_typed_after = self.after(400, self._auto_fetch)

    def _hide_info(self): self._info_card.grid_remove(); self._last_url = None

    def _fetch_info(self):
        url = self._url_entry.get().strip()
        if not url or url == self._last_url: return
        self._last_url = url; self._info_card.grid_remove()
        # yt-dlp ne sait pas lire Spotify / Deezer : inutile d'attendre un échec
        if self._is_spotdl_url(url) or self._is_deezer_url(url): return
        threading.Thread(target=self._fetch_info_worker, args=(url,), daemon=True).start()

    def _fetch_info_worker(self, url):
        # Les CTkImage sont créées dans le thread principal (_show_info) : Tk
        # n'est pas thread-safe, on ne passe que des images PIL depuis ce thread.
        cached = self._info_cache.get(cache_key(url))
        if cached:
            self.after(0, self._set_status, self.t("fetching_cached"), "#4a90d9")
            pil = None
            if (tp := cached.get("thumb_path")) and os.path.exists(tp):
                try: pil = Image.open(tp); pil.load()
                except OSError: pil = None
            self.after(0, self._show_info, url, cached["title"], cached["meta"], cached.get("pl_txt",""), pil, cached.get("q"))
            self.after(0, self._set_status, self.t("ready"), "#888"); return
        self.after(0, self._set_status, self.t("fetching"), "#f0a500")
        try:
            # Même règle que le téléchargement : un "watch?v=...&list=" reste une vidéo seule
            is_pl = "/playlist" in url.lower() or "/browse/" in url.lower()
            with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "noplaylist": not is_pl,
                                   "extract_flat": "in_playlist", **self._ytdlp_cookie_opts()}) as ydl:
                info = ydl.extract_info(url, download=False)
                q = quality_summary(info, ydl) if info and "entries" not in info else None
        except Exception as e:
            log.info("Aperçu impossible pour %s : %s", url, str(e).splitlines()[-1] if str(e) else e)
            info = None
        if not info:
            self.after(0, self._set_status, self.t("ready"), "#888"); return
        if "entries" in info:
            entries = [e for e in (info.get("entries") or []) if e]; count = len(entries)
            title = info.get("title", "Playlist"); meta = info.get("uploader") or ""
            pl_txt = f"{self.t('playlist_lbl')} - {count} {self.t('pl_videos')}"
            first = entries[0] if entries else {}
            thumb_url = first.get("thumbnail") or ((first.get("thumbnails") or [{}])[-1].get("url", ""))
        else:
            title = info.get("title", "?"); ch = info.get("uploader") or info.get("channel") or ""
            dur = info.get("duration") or 0; m, s = divmod(int(dur), 60)
            meta = f"{ch}  -  {m}m {s:02d}s"; pl_txt = ""; thumb_url = info.get("thumbnail", "")
        pil = None; thumb_path = None
        if thumb_url:
            try:
                with urllib.request.urlopen(thumb_url, timeout=5) as r: raw = r.read()
                pil = Image.open(BytesIO(raw)).convert("RGB").resize((160,90), Image.LANCZOS)
                h = hashlib.md5(url.encode()).hexdigest(); thumb_path = os.path.join(THUMB_DIR, f"{h}.jpg"); pil.save(thumb_path, "JPEG")
            except (OSError, ValueError):
                pass
        self._info_cache[cache_key(url)] = {"title": title, "meta": meta, "pl_txt": pl_txt, "thumb_path": thumb_path, "q": q,
                                 "cached_at": datetime.now().isoformat()}
        while len(self._info_cache) > 200: del self._info_cache[next(iter(self._info_cache))]
        save_json(INFO_CACHE, self._info_cache)
        self.after(0, self._show_info, url, title, meta, pl_txt, pil, q)
        self.after(0, self._set_status, self.t("ready"), "#888")

    def _show_info(self, url, title, meta, pl_txt, pil, q=None):
        if url != self._last_url: return   # l'utilisateur a changé d'URL entre-temps
        self._lbl_vtitle.configure(text=title); self._lbl_vmeta.configure(text=meta); self._lbl_vpl.configure(text=pl_txt)
        thumb = ctk.CTkImage(pil, size=(160, 90)) if pil else None
        self._thumb_ref = thumb  # toujours mettre à jour (évite miniature de la vidéo précédente)
        if thumb: self._lbl_thumb.configure(image=thumb, text="")
        else: self._lbl_thumb.configure(image=None, text="[vid]")
        self._shown_q = q if q and q.get("h") else None
        self._update_estimate()
        self._info_card.grid(row=2, column=0, pady=(0,6), sticky="ew")

    def _update_estimate(self):
        """Ligne "Dispo : 1080p · 720p … / Avec ce format : 720p · ~45 Mo" de l'aperçu."""
        if not hasattr(self, "_lbl_vqual"):
            return
        q = self._shown_q
        if not q:
            self._lbl_vqual.configure(text=""); return
        res, size, wanted = estimate(q, self._current_format_key())
        res = res or self.t("q_audio")
        line2 = (self.t("q_est_lower").format(want=wanted, res=res, size=fmt_size(size)) if wanted
                 else self.t("q_est").format(res=res, size=fmt_size(size)))
        self._lbl_vqual.configure(text=self.t("q_avail").format(list=available_text(q)) + "\n" + line2,
                                  text_color="#e67e22" if wanted else ("gray20", "gray80"))

    # ── Journal / statut ─────────────────────────────────────────────────────

    def _log(self, msg):
        # Tout le journal visible part aussi dans le fichier de log (rapport d'erreur)
        if msg.strip(" =\n"):
            log.info("journal | %s", msg.strip())
        self._log_box.configure(state="normal")
        self._log_box.insert("end", msg+"\n")
        # Limite a 300 lignes pour eviter que la textbox ralentisse au fil du temps
        line_count = int(self._log_box.index("end-1c").split(".")[0])
        if line_count > 350:
            self._log_box.delete("1.0", f"{line_count - 300}.0")
        self._log_box.see("end")
        self._log_box.configure(state="disabled")

    def _clear_log(self):
        self._log_box.configure(state="normal"); self._log_box.delete("1.0","end"); self._log_box.configure(state="disabled")

    def _set_status(self, txt, color="#888"): self._lbl_status.configure(text=txt, text_color=color)

    # ── Historique (appelé depuis les workers) ───────────────────────────────

    def _history_add(self, title, url, fmt_label, folder, save=True):
        entry = {"title": title, "url": url, "format": fmt_label, "folder": folder, "date": now_str()}
        with self._history_lock:
            self._history.insert(0, entry)
            del self._history[HISTORY_MAX:]
            if save: save_json(HISTORY_FILE, list(self._history))
        if save: self.after(0, self._hist_mark_dirty)

    def _history_save(self):
        with self._history_lock:
            save_json(HISTORY_FILE, list(self._history))
        self.after(0, self._hist_mark_dirty); self.after(0, self._refresh_stats)

    # ── Lancement / annulation ───────────────────────────────────────────────

    def _is_spotdl_url(self, url):
        # YouTube Music n'utilise PLUS spotdl : les playlists YTM passent par yt-dlp
        return "spotify.com" in url

    def _is_deezer_url(self, url):
        return "deezer.com" in url or "deezer.page.link" in url

    def _kill_spotdl(self):
        """Tue spotdl ET ses sous-process (ffmpeg inclus) immédiatement."""
        proc = self._spotdl_proc
        if not proc or proc.poll() is not None:
            return
        if sys.platform == "win32":
            # /T tue l'arbre (spotdl + ses enfants ffmpeg)
            try:
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                               capture_output=True, timeout=3, **NO_WINDOW)
            except (OSError, subprocess.TimeoutExpired):
                pass
        try: proc.kill()
        except OSError: pass

    def _toggle_dl(self):
        if self._is_downloading:
            # Annule l'élément en cours et met la file en pause
            # (les éléments en attente restent : "Télécharger" reprend la file)
            self._stop_queue = True
            self._cancel_event.set()
            self._kill_spotdl()
        else:
            self._start_download()

    def _begin_dl(self):
        """État commun à tous les types de téléchargement."""
        self._is_downloading = True; self._cancel_event.clear()
        self._btn_dl.configure(text=self.t("cancel_btn"), fg_color="#8b2020", hover_color="#c0392b")
        self._progress.set(0)
        self._btn_qr.grid_remove(); self._btn_open_folder.grid_remove()
        self._last_dl_files = []
        self._speed_reset()

    def _start_download(self):
        """Bouton Télécharger : ajoute l'URL saisie (s'il y en a une) puis lance la file."""
        url = self._url_entry.get().strip()
        if url and not self._queue_has(url):
            if not self._queue_add_entry_url(url):
                return
        if url:
            self._url_entry.delete(0, "end"); self._hide_info()
        if not self._queue_pending():
            messagebox.showwarning(APP_NAME, self.t("no_url")); return
        self._queue_start()

    # ── File d'attente ───────────────────────────────────────────────────────
    # Les éléments sont traités un par un : la barre de progression, le journal
    # et le graphe de vitesse sont partagés. Le format est figé à l'ajout, on
    # peut donc mettre un MP3 puis un MP4 à la suite.

    _QUEUE_ICONS = {"pending": ("⏳", "#888"), "running": ("⬇", "#f0a500"), "done": ("✅", "#2ecc71"),
                    "error": ("❌", "#e74c3c"), "cancelled": ("⛔", "#888")}

    def _queue_pending(self):
        return [q for q in self._queue if q["status"] == "pending"]

    def _queue_has(self, url):
        return any(q["url"] == url and q["status"] in ("pending", "running") for q in self._queue)

    def _read_clip(self):
        """(début, fin) en secondes depuis les champs "Extrait", None s'ils sont vides. Lève ValueError."""
        s = parse_time(self._clip_start.get()); e = parse_time(self._clip_end.get())
        if s is None and e is None:
            return None
        s = s or 0.0
        if e is not None and e <= s:
            raise ValueError("fin avant début")
        return (s, e)

    def _queue_add_entry_url(self, url):
        """Ajoute l'URL saisie avec l'extrait éventuel. Retourne le nombre ajouté."""
        try:
            clip = self._read_clip()
        except ValueError:
            messagebox.showwarning(APP_NAME, self.t("clip_invalid")); return 0
        if clip and (self._is_spotdl_url(url) or self._is_deezer_url(url)
                     or "/playlist" in url.lower() or "/browse/" in url.lower()):
            self._log(self.t("clip_unsupported")); clip = None
        added = self._queue_add([url], clip=clip)
        if added:
            self._clip_start.delete(0, "end"); self._clip_end.delete(0, "end")
        return added

    def _queue_make_item(self, url, show_errors):
        fmt_label, fmt = self._current_format()
        if self._is_spotdl_url(url):
            if not self._config.get("spotify_client_id"):
                if show_errors:
                    messagebox.showwarning(APP_NAME, self.t("spot_no_key")); self._tabs.set(self._tab("tab_settings"))
                return None
            fmt_label = "MP3 (spotdl)"
        elif fmt.get("audio_only") and not self._ffmpeg:
            if show_errors: messagebox.showerror(APP_NAME, self.t("no_ffmpeg"))
            return None
        return {"id": next(self._queue_ids), "url": url, "fmt_label": fmt_label, "fmt": fmt, "status": "pending"}

    def _queue_add(self, urls, show_errors=True, clip=None):
        """Ajoute des URLs (doublons ignorés). Retourne le nombre ajouté."""
        added = 0
        with self._queue_lock:
            for url in urls:
                if self._queue_has(url):
                    continue
                item = self._queue_make_item(url, show_errors)
                if item is None:
                    if show_errors: break
                    continue
                item["clip"] = clip
                self._queue.append(item); added += 1
        self._queue_render()
        return added

    def _queue_add_from_entry(self):
        url = self._url_entry.get().strip()
        if not url:
            messagebox.showwarning(APP_NAME, self.t("no_url")); return
        if self._queue_has(url):
            self._set_status(self.t("queue_duplicate"), "#e67e22"); return
        if self._queue_add_entry_url(url):
            self._url_entry.delete(0, "end"); self._hide_info()
            self._set_status(self.t("queue_added").format(n=len(self._queue_pending())), "#4a90d9")

    def _queue_remove(self, item_id):
        with self._queue_lock:
            self._queue[:] = [q for q in self._queue if q["id"] != item_id or q["status"] == "running"]
        self._queue_render()

    def _queue_clear_finished(self):
        with self._queue_lock:
            self._queue[:] = [q for q in self._queue if q["status"] in ("pending", "running")]
        self._queue_render()

    def _queue_render(self):
        if not hasattr(self, "_queue_list"):
            return
        for w in self._queue_list.winfo_children():
            w.destroy()
        if not self._queue:
            self._queue_card.grid_remove(); return
        self._lbl_queue.configure(text=self.t("queue_title").format(n=len(self._queue_pending())))
        for item in self._queue[-100:]:
            icon, color = self._QUEUE_ICONS[item["status"]]
            row = ctk.CTkFrame(self._queue_list, fg_color="transparent")
            row.pack(fill="x", pady=1)
            row.grid_columnconfigure(1, weight=1)
            ctk.CTkLabel(row, text=icon, width=24, text_color=color).grid(row=0, column=0)
            ctk.CTkLabel(row, text=self._short(item["url"], 70), anchor="w", font=ctk.CTkFont(size=11)
                         ).grid(row=0, column=1, sticky="ew", padx=(4, 6))
            fmt_txt = item["fmt_label"]
            if item.get("clip"):
                s, e = item["clip"]
                fmt_txt += f"  ✂ {fmt_time(s)}→{fmt_time(e) if e is not None else '…'}"
            ctk.CTkLabel(row, text=fmt_txt, text_color="#888", font=ctk.CTkFont(size=10)).grid(row=0, column=2, padx=(0, 6))
            if item["status"] != "running":
                ctk.CTkButton(row, text="✕", width=26, height=22, fg_color=BTN_GREY, hover_color="#8b2020",
                              command=lambda i=item["id"]: self._queue_remove(i)).grid(row=0, column=3)
        self._queue_card.grid()

    def _queue_start(self):
        if self._is_downloading or not self._queue_pending():
            return
        self._begin_dl()
        self._stop_queue = False
        self._queue_active = True
        threading.Thread(target=self._queue_runner, daemon=True, name="queue").start()

    def _queue_runner(self):
        all_files = []
        try:
            while not self._stop_queue:
                with self._queue_lock:
                    item = next((q for q in self._queue if q["status"] == "pending"), None)
                    if item: item["status"] = "running"
                if item is None:
                    break
                self.after(0, self._queue_render)
                self._cancel_event.clear()
                self._last_result = "error"; self._last_dl_files = []
                self.after(0, self._progress.set, 0); self.after(0, self._speed_reset)
                url, fmt_label, fmt = item["url"], item["fmt_label"], item["fmt"]
                log.info("Téléchargement : %s [%s]", url, fmt_label)
                # Une URL qui plante ne bloque plus la suite de la file
                try:
                    if self._is_deezer_url(url):
                        self.after(0, self._log, f"\n[Deezer]  {url}")
                        self.after(0, self._set_status, self.t("deezer_dl_start"), "#f0a500")
                        self._deezer_worker(url, fmt_label, fmt)
                    elif self._is_spotdl_url(url):
                        self.after(0, self._log, f"\n[spotdl]  {url}")
                        self.after(0, self._set_status, self.t("spot_dl_start"), "#f0a500")
                        self._spotdl_worker(url)
                    else:
                        self.after(0, self._log, f"\n>>  {url}")
                        self._dl_worker(url, fmt_label, fmt, item.get("clip"))
                except Exception as e:
                    log.exception("Erreur sur %s", url)
                    self.after(0, self._log, self.t("log_batch_item_error").format(url=url, msg=e))
                    self.after(0, self._set_status, self.t("error"), "#e74c3c")
                if self._cancel_event.is_set():
                    item["status"] = "cancelled"
                else:
                    item["status"] = "done" if self._last_result == "ok" else "error"
                log.info("→ %s : %s", url, item["status"])
                all_files.extend(self._last_dl_files)
        finally:
            self._queue_active = False
            self._last_dl_files = [f for f in all_files if os.path.isfile(f)]
            self.after(0, self._queue_finished)

    def _queue_finished(self):
        self._queue_render()
        self._end_dl()
        if self._last_dl_files:
            self._btn_qr.grid(); self._btn_open_folder.grid()

    def _import_txt_batch(self):
        """Ouvre un .txt (une URL par ligne) et ajoute tout à la file."""
        path = filedialog.askopenfilename(title=self.t("import_txt_title"),
                                          filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                urls = [l.strip() for l in f if l.strip().startswith("http")]
        except OSError as e:
            messagebox.showerror(APP_NAME, str(e)); return
        added = self._queue_add(urls, show_errors=False) if urls else 0
        if not added:
            self._lbl_txt_info.configure(text=self.t("import_txt_empty"), text_color="#e74c3c")
            return
        self._lbl_txt_info.configure(text=self.t("import_txt_loaded").format(n=added), text_color="#2ecc71")
        self._log(f"\n📄  {os.path.basename(path)}  →  {added} URL(s)")
        self._queue_start()

    def _finish_ok(self, out_folder, files):
        """À appeler depuis un worker quand un téléchargement a réussi."""
        self._last_result = "ok"
        self._last_dl_path = out_folder
        self._last_dl_files = [f for f in files if os.path.isfile(f)]
        self.after(0, self._btn_open_folder.grid)
        if self._last_dl_files:
            self.after(0, self._btn_qr.grid)

    def _end_dl(self):
        if self._queue_active:
            return   # la file gère elle-même la fin (sinon le bouton clignoterait entre 2 éléments)
        self._is_downloading = False
        self._btn_dl.configure(text=self.t("dl_btn"), fg_color=BTN_BLUE, hover_color=BTN_BLUE_HOV)

    # ── Graphe de vitesse ────────────────────────────────────────────────────

    def _speed_tick(self, bytes_per_sec):
        """Ajoute un point de vitesse (thread principal uniquement, via after)."""
        if not bytes_per_sec or bytes_per_sec < 0: bytes_per_sec = 0
        self._speed_data.append(bytes_per_sec)
        if len(self._speed_data) > 120: self._speed_data.pop(0)
        # Throttle : redessine max 4x/sec
        now = time.monotonic()
        if now - getattr(self, "_last_speed_redraw", 0) >= 0.25:
            self._last_speed_redraw = now
            self._redraw_speed()

    def _speed_reset(self):
        self._speed_data = []
        self._lbl_speed_cur.configure(text="--")
        self._speed_canvas.delete("all")

    def _redraw_speed(self):
        c = self._speed_canvas; c.delete("all")
        c.configure(bg=CANVAS_BG[self._mode()])   # suit le changement clair / sombre
        w = c.winfo_width(); h = c.winfo_height()
        if w < 10 or not self._speed_data: return
        data = self._speed_data[-w:]
        mx = max(max(data), 1)
        pts = []
        for i, v in enumerate(data):
            x = i / max(len(data)-1, 1) * w; y = h - (v/mx) * (h-4); pts.extend([x, y])
        if len(pts) >= 4:
            c.create_polygon([0, h] + pts + [w, h], fill=CANVAS_FILL[self._mode()], outline="")
            c.create_line(pts, fill="#4a90d9", width=2, smooth=True)
        cur = self._speed_data[-1]
        lbl = f"{cur/1048576:.2f} MB/s" if cur > 1048576 else f"{cur/1024:.0f} KB/s"
        c.create_text(w-6, 6, text=lbl, anchor="ne", fill="#4a90d9", font=("Arial",9,"bold"))
        self._lbl_speed_cur.configure(text=lbl)

    # ── Partage QR / dossier ─────────────────────────────────────────────────

    def _stop_share(self):
        share, self._share = self._share, None
        if share:
            try: share.stop()
            except OSError: pass

    def _show_qr(self):
        if not QRCODE_OK: messagebox.showinfo("QR Code", self.t("qr_no_lib")); return
        from ..share import LocalShare
        share = LocalShare(self._last_dl_files)
        if not share.has_files:
            messagebox.showinfo("QR Code", self.t("qr_nothing")); return
        self._stop_share()   # un seul partage à la fois (avant : les anciens restaient ouverts)
        try:
            url = share.start()
        except OSError as e:
            messagebox.showerror("QR Code", str(e)); return
        self._share = share

        qr = _qrcode.QRCode(box_size=5, border=2); qr.add_data(url); qr.make(fit=True)
        qr_pil = qr.make_image(fill_color="black", back_color="white").convert("RGB")
        qr_ctk = ctk.CTkImage(qr_pil, size=(220, 220))
        pop = ctk.CTkToplevel(self); pop.title(self.t("qr_title")); pop.geometry("340x400"); pop.transient(self)
        ctk.CTkLabel(pop, text=self.t("qr_scan"), font=ctk.CTkFont(size=12), wraplength=300, justify="center").pack(pady=(16,8))
        ctk.CTkLabel(pop, image=qr_ctk, text="").pack(pady=4)
        n = len(self._last_dl_files)
        info = os.path.basename(self._last_dl_files[0]) if n == 1 else f"{n} fichiers"
        ctk.CTkLabel(pop, text=info, font=ctk.CTkFont(size=11), wraplength=300, justify="center").pack(pady=(4,0))
        ctk.CTkLabel(pop, text=url, font=ctk.CTkFont(size=9), text_color="#888", wraplength=300, justify="center").pack(pady=(2,8))
        def stop():
            if self._share is share: self._stop_share()
            pop.destroy()
        ctk.CTkButton(pop, text=self.t("qr_stop"), height=36, fg_color="#8b2020", hover_color="#c0392b", command=stop).pack(pady=(0,16), padx=20, fill="x")
        pop.protocol("WM_DELETE_WINDOW", stop)
        pop.after(50, pop.grab_set)

    def _open_dl_folder(self):
        """Ouvre le dossier de destination (sélectionne le fichier s'il n'y en a qu'un)."""
        if len(self._last_dl_files) == 1:
            open_in_explorer(self._last_dl_files[0])
        else:
            open_in_explorer(self._last_dl_path or self._out_folder)

    # ── Presse-papier ────────────────────────────────────────────────────────

    def _clipboard_text(self):
        try:
            return self.clipboard_get().strip()
        except tk.TclError:
            return ""   # vide, image, ou presse-papier occupé par une autre appli

    def _clip_poll(self):
        """Toutes les secondes : un nouveau lien média copié ? -> bandeau "Télécharger ?"."""
        try:
            if self._config.get("clipboard_watch", True):
                txt = self._clipboard_text()
                if txt != self._clip_last:
                    self._clip_last = txt
                    if (is_media_url(txt) and not self._queue_has(txt)
                            and txt != self._url_entry.get().strip()):
                        self._show_toast(txt)
        finally:
            self.after(1000, self._clip_poll)

    def _show_toast(self, url):
        self._toast_url = url
        self._lbl_toast.configure(text=self.t("clip_toast").format(url=self._short(url, 60)))
        self._toast.grid()
        if self._toast_after: self.after_cancel(self._toast_after)
        self._toast_after = self.after(20_000, self._hide_toast)

    def _hide_toast(self):
        self._toast.grid_remove(); self._toast_url = None
        if self._toast_after:
            try: self.after_cancel(self._toast_after)
            except ValueError: pass
            self._toast_after = None

    def _toast_action(self, start_now):
        url = self._toast_url
        self._hide_toast()
        if not url:
            return
        self._tabs.set(self._tab(TAB_DL))
        if self._queue_add([url]):
            self._set_status(self.t("queue_added").format(n=len(self._queue_pending())), "#4a90d9")
        if start_now:
            self._queue_start()

    # ── Glisser-déposer (liens, fichiers .txt, fichiers à convertir) ─────────

    def _on_drop(self, event):
        try:
            items = list(self.tk.splitlist(event.data))
        except tk.TclError:
            items = [event.data]
        urls, txts, media = [], [], []
        for it in items:
            it = it.strip()
            if os.path.isfile(it):
                (txts if it.lower().endswith(".txt") else media).append(it)
            else:
                # Texte déposé depuis un navigateur : une ou plusieurs URLs
                urls += [w for w in it.split() if w.startswith(("http://", "https://"))]
        for p in txts:
            try:
                with open(p, encoding="utf-8", errors="ignore") as f:
                    urls += [l.strip() for l in f if l.strip().startswith("http")]
            except OSError:
                pass
        if urls:
            n = self._queue_add(urls, show_errors=False)
            self._tabs.set(self._tab(TAB_DL))
            self._set_status(self.t("dnd_added").format(n=n), "#4a90d9")
            if n and self._config.get("dnd_autostart", True):
                self._queue_start()
        if media:
            self._conv_set_files(media)
            self._tabs.set(self._tab("tab_conv"))
            self._lbl_cstatus.configure(text=self.t("dnd_conv").format(n=len(media)), text_color="#4a90d9")
        return getattr(event, "action", "copy")
