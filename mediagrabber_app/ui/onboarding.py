"""Tutoriel de bienvenue (premier lancement, ou Paramètres → Aide)."""

from datetime import datetime

import customtkinter as ctk

from ..paths import ONBOARDING_FLAG
from ..storage import save_json
from .constants import BTN_GREY2, BTN_GREY_HOV


class OnboardingMixin:

    def _show_onboarding(self):
        """
        Fenêtre modale en 4 pages (Bienvenue / YouTube & sites / Spotify / Deezer ARL).
        Bouton "Ne plus afficher" disponible sur toutes les pages.
        """
        pop = ctk.CTkToplevel(self)
        pop.title(self.t("onb_window_title"))
        pop.resizable(False, False)

        # Centré sur la fenêtre principale
        self.update_idletasks()
        x = self.winfo_x() + (self.winfo_width()  - 600) // 2
        y = self.winfo_y() + (self.winfo_height() - 520) // 2
        pop.geometry(f"600x520+{x}+{y}")
        pop.transient(self)
        # grab_set échoue si la fenêtre n'est pas encore affichée : on attend qu'elle le soit
        pop.after(50, lambda: (pop.grab_set(), pop.lift(), pop.focus_force()))

        pages = [{"icon": self.t(f"onb_p{i}_icon"), "title": self.t(f"onb_p{i}_title"),
                  "body": self.t(f"onb_p{i}_body")} for i in range(4)]
        page_idx = [0]

        pop.grid_columnconfigure(0, weight=1)
        pop.grid_rowconfigure(1, weight=1)

        # En-tête colorée
        hdr = ctk.CTkFrame(pop, fg_color="#1a2a4a", corner_radius=0, height=90)
        hdr.grid(row=0, column=0, sticky="ew")
        hdr.grid_columnconfigure(0, weight=1)
        hdr.grid_propagate(False)

        lbl_icon  = ctk.CTkLabel(hdr, text="", font=ctk.CTkFont(size=36))
        lbl_icon.grid(row=0, column=0, pady=(14, 0))
        lbl_title = ctk.CTkLabel(hdr, text="", font=ctk.CTkFont(size=16, weight="bold"),
                                 text_color="white")
        lbl_title.grid(row=1, column=0, pady=(2, 14))

        # Corps
        body_frame = ctk.CTkFrame(pop, fg_color="transparent")
        body_frame.grid(row=1, column=0, sticky="nsew", padx=30, pady=20)
        body_frame.grid_columnconfigure(0, weight=1)
        body_frame.grid_rowconfigure(0, weight=1)
        lbl_body = ctk.CTkLabel(body_frame, text="", font=ctk.CTkFont(size=13),
                                justify="left", anchor="nw", wraplength=520)
        lbl_body.grid(row=0, column=0, sticky="nw")

        # Indicateurs de page (points)
        dots_frame = ctk.CTkFrame(pop, fg_color="transparent")
        dots_frame.grid(row=2, column=0, pady=(0, 6))
        dot_labels = []
        for i in range(len(pages)):
            d = ctk.CTkLabel(dots_frame, text="●", font=ctk.CTkFont(size=14), text_color="#333")
            d.grid(row=0, column=i, padx=4)
            dot_labels.append(d)

        # Barre de boutons
        btn_bar = ctk.CTkFrame(pop, fg_color="transparent")
        btn_bar.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 16))
        btn_bar.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(btn_bar, text=self.t("onb_btn_skip"), width=140, height=36,
                      fg_color=BTN_GREY2, hover_color=BTN_GREY_HOV, font=ctk.CTkFont(size=11),
                      command=lambda: _close(done=True)).grid(row=0, column=0)
        btn_prev = ctk.CTkButton(btn_bar, text=self.t("onb_btn_prev"), width=110, height=36,
                                 fg_color=BTN_GREY2, hover_color=BTN_GREY_HOV, state="disabled",
                                 command=lambda: _go(-1))
        btn_prev.grid(row=0, column=2, padx=(0, 6))
        btn_next = ctk.CTkButton(btn_bar, text=self.t("onb_btn_next"), width=110, height=36,
                                 command=lambda: _go(1))
        btn_next.grid(row=0, column=3)

        def _render(idx):
            p = pages[idx]
            lbl_icon.configure(text=p["icon"])
            lbl_title.configure(text=p["title"])
            lbl_body.configure(text=p["body"])
            for i, d in enumerate(dot_labels):
                d.configure(text_color="#4a90d9" if i == idx else "#333")
            btn_prev.configure(state="normal" if idx > 0 else "disabled")
            is_last = idx == len(pages) - 1
            btn_next.configure(
                text=self.t("onb_btn_finish") if is_last else self.t("onb_btn_next"),
                fg_color="#2ecc71" if is_last else ["#3B8ED0", "#1F6AA5"],
                hover_color="#27ae60" if is_last else ["#36719F", "#144870"],
                command=(lambda: _close(done=True)) if is_last else (lambda: _go(1))
            )

        def _go(delta):
            page_idx[0] = max(0, min(len(pages) - 1, page_idx[0] + delta))
            _render(page_idx[0])

        def _close(done=False):
            if done:
                save_json(ONBOARDING_FLAG, {"seen": datetime.now().isoformat()})
            try: pop.grab_release()
            except Exception: pass
            pop.destroy()

        pop.protocol("WM_DELETE_WINDOW", _close)
        _render(0)
