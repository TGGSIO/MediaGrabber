"""Onglet Historique : recherche, filtres, pagination, export CSV, mini-stats."""

import os
from datetime import datetime, timedelta
from tkinter import filedialog, messagebox

import customtkinter as ctk

from ..paths import HISTORY_FILE
from ..storage import save_json
from ..utils import extract_domain, open_in_explorer
from .constants import TAB_DL, TAB_HIST, BTN_GREY, BTN_GREY2, BTN_GREY_HOV, PANEL

_DATE_FMT = "%d/%m/%Y %H:%M"


def _parse_date(s):
    for fmt in (_DATE_FMT, "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt)
        except (ValueError, TypeError):
            continue
    return None


def _fmt_icon(fmt_str):
    f = (fmt_str or "").lower()
    if "spotify" in f or "spotdl" in f: return "🎧", "#1db954"
    if "deezer"  in f:  return "🎵", "#a238ff"
    if "flac"    in f:  return "🎼", "#f0a500"
    if any(x in f for x in ("mp3","wav","m4a","ogg")): return "🎵", "#4a90d9"
    if any(x in f for x in ("mp4","mkv","avi","webm")): return "🎬", "#e74c3c"
    return "📥", "#888"


class HistoryTabMixin:

    _HIST_PAGE_SIZE = 20   # entrées rendues par page

    def _build_tab_hist(self):
        tab = self._tabs.tab(self._tab(TAB_HIST))
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(2, weight=1)

        # ── Barre de recherche (debounce : on annule le timer précédent) ─────
        search_bar = ctk.CTkFrame(tab, fg_color="transparent")
        search_bar.grid(row=0, column=0, pady=(0, 4), sticky="ew")
        search_bar.grid_columnconfigure(0, weight=1)
        self._hist_search_var = ctk.StringVar()
        self._hist_debounce_id = None
        self._hist_search_var.trace_add("write", self._hist_search_changed)
        self._hist_search_entry = ctk.CTkEntry(search_bar, height=38, font=ctk.CTkFont(size=13),
                                               placeholder_text=self.t("hist_search_ph"),
                                               textvariable=self._hist_search_var)
        self._hist_search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ctk.CTkButton(search_bar, text="✕", width=38, height=38, fg_color=BTN_GREY, hover_color=BTN_GREY_HOV,
                      command=lambda: self._hist_search_var.set("")).grid(row=0, column=1)

        # ── Filtres ───────────────────────────────────────────────────────────
        filter_bar = ctk.CTkFrame(tab, fg_color="transparent")
        filter_bar.grid(row=1, column=0, pady=(0, 6), sticky="ew")
        self._hist_filter_var = ctk.StringVar(value="all")
        self._hist_filter_btns = {}
        # (clé interne fixe, clé de traduction ou None)
        filters = [("all", "hist_filter_all"), ("Video", "hist_filter_video"), ("Audio", "hist_filter_audio"),
                   ("Spotify", None), ("Deezer", None), ("YouTube", None)]
        for i, (key, lbl_key) in enumerate(filters):
            btn = ctk.CTkButton(filter_bar, text=self.t(lbl_key) if lbl_key else key, width=82, height=30,
                                font=ctk.CTkFont(size=11),
                                fg_color="#4a90d9" if key == "all" else BTN_GREY2, hover_color="#5aa0e9",
                                command=lambda k=key: self._hist_set_filter(k))
            btn.grid(row=0, column=i, padx=3)
            self._hist_filter_btns[key] = btn

        self._hist_scroll = ctk.CTkScrollableFrame(tab)
        self._hist_scroll.grid(row=2, column=0, sticky="nsew", pady=(0, 6))
        self._hist_scroll.grid_columnconfigure(0, weight=1)

        # ── Barre du bas ──────────────────────────────────────────────────────
        hist_btns = ctk.CTkFrame(tab, fg_color="transparent")
        hist_btns.grid(row=3, column=0, pady=(0, 10), sticky="ew")
        hist_btns.grid_columnconfigure(0, weight=1)
        self._lbl_hist_count = ctk.CTkLabel(hist_btns, text="", font=ctk.CTkFont(size=11), text_color="#666")
        self._lbl_hist_count.grid(row=0, column=0, sticky="w", padx=4)
        self._btn_export_hist = ctk.CTkButton(hist_btns, height=36, width=140, fg_color="#1a4a1a", hover_color="#2a7a2a",
                                              command=self._export_history)
        self._btn_export_hist.grid(row=0, column=1, padx=(6, 6))
        self._btn_clr_hist = ctk.CTkButton(hist_btns, height=36, width=140, fg_color="#8b2020", hover_color="#c0392b",
                                           command=self._clear_history)
        self._btn_clr_hist.grid(row=0, column=2)

        # ── Mini barre de stats ───────────────────────────────────────────────
        stats_bar = ctk.CTkFrame(tab, fg_color=PANEL, corner_radius=8)
        stats_bar.grid(row=4, column=0, pady=(0, 6), sticky="ew")
        stats_bar.grid_columnconfigure((0, 1, 2), weight=1)
        def _stat(col, color, size, init):
            val = ctk.CTkLabel(stats_bar, text=init, font=ctk.CTkFont(size=size, weight="bold"), text_color=color)
            val.grid(row=0, column=col, padx=10, pady=(8, 2))
            lbl = ctk.CTkLabel(stats_bar, text="", font=ctk.CTkFont(size=10), text_color="#555")
            lbl.grid(row=1, column=col, padx=10, pady=(0, 8))
            return val, lbl
        self._mini_total_val, self._mini_total_lbl = _stat(0, "#4a90d9", 20, "0")
        self._mini_week_val,  self._mini_week_lbl  = _stat(1, "#2ecc71", 20, "0")
        self._mini_site_val,  self._mini_site_lbl  = _stat(2, "#e67e22", 16, "—")

        self._hist_page = 0
        self._hist_filtered = []
        self._hist_dirty = True
        self._hist_folder_cache = {}   # cache os.path.isdir par dossier
        self._refresh_hist_tab()

    def _refresh_texts_hist(self):
        t = self.t
        self._btn_clr_hist.configure(text=t("hist_clr"))
        self._btn_export_hist.configure(text=t("hist_export"))
        self._mini_total_lbl.configure(text=t("mini_total"))
        self._mini_week_lbl.configure(text=t("mini_week"))
        self._mini_site_lbl.configure(text=t("mini_top"))
        for key, lbl_key in {"all": "hist_filter_all", "Video": "hist_filter_video", "Audio": "hist_filter_audio"}.items():
            self._hist_filter_btns[key].configure(text=t(lbl_key))

    def _hist_mark_dirty(self):
        """Historique modifié : rafraîchit si l'onglet est visible, sinon au prochain affichage."""
        self._hist_dirty = True
        self._hist_folder_cache = {}
        if hasattr(self, "_tabs") and self._tabs.get() == self._tab(TAB_HIST):
            self._refresh_hist_tab()

    def _hist_search_changed(self, *_):
        """Debounce 350 ms : chaque refresh recrée des dizaines de widgets."""
        if self._hist_debounce_id:
            self.after_cancel(self._hist_debounce_id)
        self._hist_debounce_id = self.after(350, self._refresh_hist_tab)

    def _hist_set_filter(self, key):
        self._hist_filter_var.set(key)
        for k, btn in self._hist_filter_btns.items():
            btn.configure(fg_color="#4a90d9" if k == key else BTN_GREY2)
        self._refresh_hist_tab()

    def _hist_matches_filter(self, entry):
        key = self._hist_filter_var.get()
        if key == "all": return True
        f = (entry.get("format","") + " " + entry.get("url","")).lower()
        u = entry.get("url","").lower()
        if key == "Video":   return any(x in f for x in ("mp4","mkv","avi","webm"))
        if key == "Audio":   return any(x in f for x in ("mp3","wav","m4a","ogg","flac"))
        if key == "Spotify": return "spotify" in u or "spotify" in f
        if key == "Deezer":  return "deezer" in u or "deezer" in f
        if key == "YouTube": return "youtube" in u or "youtu.be" in u
        return True

    def _hist_build_filtered(self):
        search = self._hist_search_var.get().lower().strip()
        with self._history_lock:
            history = list(self._history)
        # L'historique est déjà du plus récent au plus ancien (insert(0, …)).
        # Avant : reversed() ici affichait les PLUS ANCIENS en premier.
        self._hist_filtered = [
            e for e in history
            if self._hist_matches_filter(e)
            and (not search or search in (e.get("title","") + e.get("format","") + e.get("url","")).lower())
        ]

    def _hist_render_entry(self, parent, entry):
        icon, icon_color = _fmt_icon(entry.get("format",""))
        row = ctk.CTkFrame(parent, corner_radius=8, fg_color=("#e8e8f0", "#1e1e2e"))
        row.pack(fill="x", pady=2, padx=2)
        row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(row, text=icon, font=ctk.CTkFont(size=22), text_color=icon_color, width=44
                     ).grid(row=0, column=0, padx=(10, 4), pady=(10,2), rowspan=2, sticky="ns")
        ctk.CTkLabel(row, text=entry.get("title","?"), font=ctk.CTkFont(size=13, weight="bold"),
                     anchor="w", wraplength=380).grid(row=0, column=1, sticky="ew", padx=(0, 4), pady=(10, 0))

        meta_parts = []
        if entry.get("format"): meta_parts.append(entry["format"])
        d = _parse_date(entry.get("date",""))
        if d: meta_parts.append(d.strftime("%H:%M"))
        folder = entry.get("folder","")
        if folder: meta_parts.append(f"📁 {os.path.basename(folder)}")
        ctk.CTkLabel(row, text="  ·  ".join(meta_parts), font=ctk.CTkFont(size=11), text_color="#666", anchor="w"
                     ).grid(row=1, column=1, sticky="ew", padx=(0, 4), pady=(0, 8))

        btns = ctk.CTkFrame(row, fg_color="transparent")
        btns.grid(row=0, column=2, rowspan=2, padx=8, pady=8, sticky="ns")

        url = entry.get("url", "")
        # Anciennes entrées Deezer Direct : "deezer/123" n'était pas une URL valide
        if url.startswith("deezer/"):
            url = "https://www.deezer.com/track/" + url.split("/", 1)[1]

        def _redl():
            self._url_entry.delete(0, "end")
            self._url_entry.insert(0, url)
            self._tabs.set(self._tab(TAB_DL))
            self._fetch_info()
        ctk.CTkButton(btns, text=self.t("hist_redl_btn"), width=80, height=28, font=ctk.CTkFont(size=11),
                      fg_color="#1a4a1a", hover_color="#2a7a2a", command=_redl).pack(pady=(0, 4))

        folder_exists = self._hist_folder_cache.get(folder)
        if folder_exists is None and folder:
            folder_exists = self._hist_folder_cache[folder] = os.path.isdir(folder)
        if folder_exists:
            ctk.CTkButton(btns, text=self.t("hist_open_folder"), width=80, height=28, font=ctk.CTkFont(size=11),
                          fg_color=BTN_GREY2, hover_color=BTN_GREY_HOV,
                          command=lambda p=folder: open_in_explorer(p)).pack(pady=(0, 4))

        def _delete():
            with self._history_lock:
                if entry in self._history:
                    self._history.remove(entry)
                save_json(HISTORY_FILE, list(self._history))
            self._hist_folder_cache.clear()
            self._refresh_hist_tab()
        ctk.CTkButton(btns, text=self.t("hist_del_btn"), width=80, height=28, font=ctk.CTkFont(size=11),
                      fg_color="#3a1a1a", hover_color="#8b2020", command=_delete).pack()
        return row

    def _refresh_hist_tab(self):
        if not hasattr(self, "_hist_scroll"):
            return
        self._hist_debounce_id = None
        self._hist_build_filtered()
        entries = self._hist_filtered
        self._hist_dirty = False
        self._hist_page = 0

        total = len(self._history)
        search_active = bool(self._hist_search_var.get().strip())
        filter_active = self._hist_filter_var.get() != "all"
        if search_active or filter_active:
            self._lbl_hist_count.configure(text=self.t("hist_results").format(shown=len(entries), total=total))
        else:
            self._lbl_hist_count.configure(text=self.t("hist_count").format(total=total))

        for w in self._hist_scroll.winfo_children():
            w.destroy()
        self.update_idletasks()
        # Mini-stats mises à jour même quand la liste est vide (avant : restaient
        # sur les anciennes valeurs après "Effacer l'historique")
        self._refresh_stats()

        if not entries:
            msg = self.t("hist_no_results") if (search_active or filter_active) else self.t("hist_empty")
            ctk.CTkLabel(self._hist_scroll, text=msg, text_color="#888", font=ctk.CTkFont(size=13)).pack(pady=24)
            return
        self._hist_render_page()

    def _hist_render_page(self):
        """Rend une tranche de _HIST_PAGE_SIZE entrées + bouton "Charger plus" si besoin."""
        PAGE = self._HIST_PAGE_SIZE
        entries = self._hist_filtered
        start = self._hist_page * PAGE
        end   = min(start + PAGE, len(entries))

        children = self._hist_scroll.winfo_children()
        if children and getattr(children[-1], "_is_load_more_btn", False):
            children[-1].destroy()

        today     = datetime.now().strftime("%d/%m/%Y")
        yesterday = (datetime.now() - timedelta(days=1)).strftime("%d/%m/%Y")
        def _day_label(d):
            if d == today:     return self.t("hist_today")
            if d == yesterday: return self.t("hist_yesterday")
            return d

        last_day = None if self._hist_page == 0 else getattr(self, "_hist_last_day_rendered", None)
        for entry in entries[start:end]:
            d = _parse_date(entry.get("date",""))
            day = d.strftime("%d/%m/%Y") if d else (entry.get("date","")[:10] or "—")
            if day != last_day:
                sep = ctk.CTkFrame(self._hist_scroll, fg_color="transparent")
                sep.pack(fill="x", pady=(10, 2), padx=4)
                sep.grid_columnconfigure(1, weight=1)
                ctk.CTkLabel(sep, text=_day_label(day), font=ctk.CTkFont(size=11, weight="bold"),
                             text_color="#666").grid(row=0, column=0, sticky="w")
                ctk.CTkFrame(sep, height=1, fg_color="#333").grid(row=0, column=1, padx=(8, 0), sticky="ew")
                last_day = day
            self._hist_render_entry(self._hist_scroll, entry)
        self._hist_last_day_rendered = last_day

        if end < len(entries):
            remaining = len(entries) - end
            btn = ctk.CTkButton(self._hist_scroll,
                                text=self.t("hist_load_more").format(n=min(PAGE, remaining), rem=remaining),
                                height=36, fg_color=BTN_GREY2, hover_color=BTN_GREY_HOV,
                                font=ctk.CTkFont(size=12), command=self._hist_load_more)
            btn._is_load_more_btn = True
            btn.pack(fill="x", padx=2, pady=(6, 2))

    def _hist_load_more(self):
        self._hist_page += 1
        self._hist_render_page()

    def _export_history(self):
        if not self._history:
            messagebox.showinfo("Export", self.t("hist_empty")); return
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            filetypes=[("CSV", "*.csv"), (self.t("export_text_filetype"), "*.txt")],
                                            initialfile="mediagrabber_history.csv")
        if not path: return
        def _esc(s): return '"' + str(s).replace('"', '""') + '"'
        try:
            with open(path, "w", encoding="utf-8-sig", newline="") as f:
                f.write(self.t("hist_csv_header"))
                for e in list(self._history):
                    f.write(";".join(_esc(e.get(k, "")) for k in ("date", "title", "format", "folder", "url")) + "\n")
            messagebox.showinfo("Export", self.t("hist_exported"))
        except OSError as ex:
            messagebox.showerror("Export", str(ex))

    def _clear_history(self):
        # Avant : tout l'historique partait en un clic, sans confirmation
        if not self._history or not messagebox.askyesno("MediaGrabber", self.t("hist_clr") + " ?"):
            return
        with self._history_lock:
            self._history.clear()
            save_json(HISTORY_FILE, [])
        self._refresh_hist_tab()

    def _refresh_stats(self):
        """Met à jour la mini barre de stats de l'onglet Historique."""
        if not hasattr(self, "_mini_total_val"):
            return
        with self._history_lock:
            h = list(self._history)
        week_ago = datetime.now() - timedelta(days=7)
        week = sum(1 for e in h if (d := _parse_date(e.get("date",""))) is not None and d >= week_ago)
        domains = {}
        for e in h:
            dom = extract_domain(e.get("url",""))
            if dom != "?": domains[dom] = domains.get(dom, 0) + 1
        self._mini_total_val.configure(text=str(len(h)))
        self._mini_week_val.configure(text=str(week))
        self._mini_site_val.configure(text=max(domains, key=domains.get) if domains else "—")
