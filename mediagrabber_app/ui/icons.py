"""Icônes / logos générés par PIL (pas de fichiers externes)."""

import math

import customtkinter as ctk
from PIL import Image, ImageDraw


class IconsMixin:

    def _make_icons(self):
        """Crée toutes les CTkImage utilisées dans l'UI via PIL pur."""

        def _img(pil):
            return ctk.CTkImage(pil, size=(pil.width, pil.height))

        # ── Drapeau Français (40 × 26) ───────────────────────────────────────
        fr = Image.new("RGBA", (40, 26), (0, 0, 0, 0))
        d  = ImageDraw.Draw(fr)
        d.rectangle([0,  0, 12, 25], fill="#002395")
        d.rectangle([13, 0, 26, 25], fill="#FFFFFF")
        d.rectangle([27, 0, 39, 25], fill="#ED2939")
        self._icon_flag_fr = _img(fr)

        # ── Drapeau UK (40 × 26) ─────────────────────────────────────────────
        en = Image.new("RGBA", (40, 26), "#012169")
        W, H = 40, 26
        cx, cy = W // 2, H // 2
        # Diagonales blanches (X) puis rouges fines
        for width, color in ((3, (255, 255, 255, 255)), (1, (200, 16, 46, 255))):
            for x in range(W):
                for y in range(H):
                    if abs(y - H * x / W) < width or abs(y - H + H * x / W) < width:
                        en.putpixel((x, y), color)
        d = ImageDraw.Draw(en)
        d.rectangle([cx - 3, 0,    cx + 3, H - 1], fill="white")
        d.rectangle([0,      cy-2, W - 1,  cy + 2], fill="white")
        d.rectangle([cx - 2, 0,    cx + 2, H - 1], fill="#C8102E")
        d.rectangle([0,      cy-1, W - 1,  cy + 1], fill="#C8102E")
        self._icon_flag_en = _img(en)

        # ── Logo Deezer (28 × 28) – barres EQ violet ─────────────────────────
        S = 28
        dz = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        d  = ImageDraw.Draw(dz)
        bw = 4
        for i, hr in enumerate([0.40, 0.62, 1.00, 0.62, 0.40]):
            bh = max(3, int(S * hr))
            x  = i * (bw + 1)
            d.rounded_rectangle([x, S - bh, x + bw, S - 1], radius=1, fill="#A238FF")
        self._icon_deezer = _img(dz)

        # ── Logo Spotify (28 × 28) – cercle vert + 3 arcs blancs ─────────────
        sp = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        d  = ImageDraw.Draw(sp)
        d.ellipse([1, 1, S - 2, S - 2], fill="#1DB954")
        cx2, cy2 = S // 2, S // 2
        for i, (ar, th) in enumerate([(10, 2), (7, 2), (4, 1)]):
            y_off = cy2 - 2 + i * 4
            pts = []
            for a in range(-155, -25, 4):
                rad = math.radians(a)
                pts.append((int(cx2 + ar * math.cos(rad)),
                            int(y_off + ar * 0.5 * math.sin(rad))))
            for j in range(len(pts) - 1):
                d.line([pts[j], pts[j + 1]], fill="white", width=th)
        self._icon_spotify = _img(sp)
