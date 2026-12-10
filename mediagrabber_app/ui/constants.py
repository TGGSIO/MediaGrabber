"""Clés des onglets (les libellés affichés dépendent de la langue)."""

TAB_DL       = "tab_dl"
TAB_CONV     = "tab_conv"
TAB_HIST     = "tab_hist"
TAB_SETTINGS = "tab_settings"
TAB_ORDER    = [TAB_DL, TAB_CONV, TAB_HIST, TAB_SETTINGS]

BTN_BLUE     = ["#3B8ED0", "#1F6AA5"]
BTN_BLUE_HOV = ["#36719F", "#144870"]

# ── Palette (mode clair, mode sombre) ────────────────────────────────────────
# Avant, ces couleurs étaient sombres en dur : en mode clair on obtenait des
# blocs noirs, et du texte foncé illisible sur des boutons gris foncé.
BTN_GREY      = ("#8a9099", "#3a3a3a")   # texte blanc lisible dans les deux modes
BTN_GREY2     = ("#9aa0a8", "#2a2a2a")
BTN_GREY_HOV  = ("#6f757d", "#555555")
PANEL         = ("#e4e9f0", "#111827")   # graphe de vitesse, mini-stats
CARD_INFO     = ("#dde7f3", "#1e2a3a")   # aperçu de la vidéo
SUB_PANEL     = ("#e8e8e8", "#1a1a1a")
SPOTIFY_PANEL = ("#dcefdc", "#1a2a1a")
DEEZER_PANEL  = ("#dbe7f2", "#0d1f2d")
WARN_BG       = ("#ffe2c4", "#4a2000")
WARN_TXT      = ("#a14d00", "#ffaa55")
TXT_SOFT      = ("#333333", "#cccccc")
TXT_DZ        = ("#1d4f7a", "#aac8e4")
TOAST_BG      = ("#d6e8fa", "#16324f")

# tk.Canvas n'accepte pas les couples de couleurs : valeurs par mode
CANVAS_BG   = {"light": "#e4e9f0", "dark": "#111827"}
CANVAS_FILL = {"light": "#bcd3ea", "dark": "#1a3a5a"}
