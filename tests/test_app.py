"""Tests automatiques de MediaGrabber (APPDATA redirigé : la vraie config n'est pas touchée)."""
import os, sys, json, tempfile, urllib.request, time

SANDBOX = tempfile.mkdtemp(prefix="mg_test_")
os.environ["APPDATA"] = SANDBOX
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT)
os.chdir(PROJECT)

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  ({extra})" if extra and not cond else ""))
    if not cond: fails.append(name)

# ── Modules purs ─────────────────────────────────────────────────────────────
from mediagrabber_app import i18n, storage, utils, deezer, share, paths
from mediagrabber_app.logs import setup_logging; setup_logging()   # comme mediagrabber.py
check("APPDATA sandbox", paths.CONFIG_DIR.startswith(SANDBOX))
check("FR/EN mêmes clés", set(i18n.STRINGS["FR"]) == set(i18n.STRINGS["EN"]),
      str(set(i18n.STRINGS["FR"]) ^ set(i18n.STRINGS["EN"])))
check("format FR->clé", i18n.format_key_from_label("🎬 MP4 — Meilleure qualité") == "fmt_mp4_best")
check("format EN->clé", i18n.format_key_from_label("🎵 WAV — Lossless") == "fmt_wav")
check("toutes les clés de format ont des données", all(k in i18n.FORMATS_DATA for k in i18n.FORMAT_KEYS))

enc = storage.protect("mon-cookie-arl-secret")
check("DPAPI chiffre", enc.startswith("dpapi:") and "mon-cookie" not in enc)
check("DPAPI déchiffre", storage.unprotect(enc) == "mon-cookie-arl-secret")
check("ancienne valeur en clair lisible", storage.unprotect("abc") == "abc")
check("vide", storage.protect("") == "" and storage.unprotect("") == "")

p = os.path.join(SANDBOX, "x", "t.json"); storage.save_json(p, {"a": "é"})
check("save/load json", storage.load_json(p, None) == {"a": "é"})
open(p, "w").write("{corrompu"); check("json corrompu -> défaut", storage.load_json(p, 42) == 42)

check("safe_name", utils.safe_name('a/b:c*?"<>|.') == "a_b_c______")
check("extract_domain yt", utils.extract_domain("https://www.youtube.com/watch?v=x") == "YouTube")
check("extract_domain vide", utils.extract_domain("deezer/123") == "?")
check("deezer id fr", deezer._extract_id("https://www.deezer.com/fr/playlist/123456", "playlist") == "123456")
check("deezer id sans langue", deezer._extract_id("https://deezer.com/album/42", "album") == "42")
check("lien court", deezer.is_short_link("https://link.deezer.com/s/abc") and deezer.is_short_link("https://deezer.page.link/xyz"))
check("ffmpeg trouvé", os.path.isabs(paths.FFMPEG_EXE) and utils.check_ffmpeg(), paths.FFMPEG_EXE)

# ── Partage QR : seuls les fichiers choisis sont servis ─────────────────────
d = tempfile.mkdtemp(dir=SANDBOX)
ok_f = os.path.join(d, "chanson été.mp3"); open(ok_f, "wb").write(b"A" * 1000)
secret_f = os.path.join(d, "secret.txt"); open(secret_f, "w").write("prive")
sh = share.LocalShare([ok_f]); url = sh.start()
try:
    with urllib.request.urlopen(url, timeout=5) as r: body = r.read()
    check("QR sert le fichier", body == b"A" * 1000)
    base = url.split("/0/")[0]
    host = base.rsplit("/", 1)[0]
    def code(u):
        try: return urllib.request.urlopen(u, timeout=5).status
        except urllib.error.HTTPError as e: return e.code
    check("QR racine sans jeton = 404", code(host + "/") == 404)
    check("QR mauvais jeton = 404", code(host + "/mauvais/0/x") == 404)
    check("QR index hors liste = 404", code(base + "/1/secret.txt") == 404)
    check("QR traversée = 404", code(base + "/../secret.txt") == 404)
    with urllib.request.urlopen(base + "/", timeout=5) as r: idx = r.read().decode()
    check("QR index ne liste que le fichier partagé", "secret" not in idx and "chanson" in idx)
finally:
    sh.stop()

# ── Fichiers de build générés ───────────────────────────────────────────────
iss = open(os.path.join(PROJECT, "installer.iss"), encoding="utf-8-sig").read()
from mediagrabber_app.version import VERSION as _V
check("iss version", f"AppVersion={_V}" in iss, f"attendu {_V}")
check("iss onedir", 'dist\\MediaGrabber\\*' in iss and "WizardSilent" in iss)
import tkinter.messagebox as mb
mb.showinfo = mb.showerror = mb.showwarning = lambda *a, **k: None
mb.askyesno = lambda *a, **k: False
check("iss autodesktop", "{autodesktop}" in iss and "{commondesktop}" not in iss)
check("iss accents", "Téléchargeur" in iss)
check("iss CRLF", "\r\n" in open(os.path.join(PROJECT, "installer.iss"), "rb").read().decode("utf-8-sig"))

# ── Interface : construction, langue, migration config ──────────────────────
from mediagrabber_app.paths import CONFIG_FILE, HISTORY_FILE, ONBOARDING_FLAG
storage.save_json(ONBOARDING_FLAG, {"seen": 1})
# Ancienne config v2 : format en libellé FR, secret Spotify en clair, ancien cookie Deezer (ARL)
storage.save_json(CONFIG_FILE, {"format": "🎬 MP4 — Meilleure qualité", "spotify_client_secret": "SPCLAIR",
                                "deezer_arl": "ARLCLAIR", "deezer_yt_fallback": False, "theme": "blue"})
storage.save_json(HISTORY_FILE, [
    {"title": "recent", "url": "https://youtu.be/a", "format": "🎬 MP4 — 720p", "folder": d, "date": "18/10/2026 10:00"},
    {"title": "ancien", "url": "deezer/999", "format": "mp3", "folder": d, "date": "01/01/2025 10:00"},
])
import customtkinter as ctk
from mediagrabber_app.ui.app import MediaGrabber
app = MediaGrabber(); app.update()
cfg = json.load(open(CONFIG_FILE, encoding="utf-8"))
check("migration format -> clé", cfg.get("format_key") == "fmt_mp4_best", cfg)
check("migration secret Spotify chiffré", cfg.get("spotify_client_secret", "").startswith("dpapi:") and "SPCLAIR" not in json.dumps(cfg))
check("secret Spotify relu", app._get_secret("spotify_client_secret") == "SPCLAIR")
check("ancien cookie Deezer effacé", "deezer_arl" not in cfg and "ARLCLAIR" not in json.dumps(cfg) and "deezer_yt_fallback" not in cfg)
check("plus de code de déchiffrement Deezer", not any(hasattr(deezer, n) for n in ("stream_decrypt", "calc_key", "session", "make_opener", "cdn_url")))
check("format affiché", app._fmt_var.get() == "🎬 MP4 — Meilleure qualité")
app._hist_build_filtered()
check("historique : plus récent en premier", [e["title"] for e in app._hist_filtered] == ["recent", "ancien"])
app._toggle_lang(); app.update()
check("langue EN", app._lang == "EN" and app._fmt_var.get() == "🎬 MP4 — Best quality")
check("format conservé après langue", app._current_format_key() == "fmt_mp4_best")
check("langue sauvegardée", json.load(open(CONFIG_FILE, encoding="utf-8")).get("lang") == "EN")
app._is_downloading = True
import tkinter.messagebox as mb; mb.showinfo = lambda *a, **k: None
app._toggle_lang(); check("langue bloquée pendant un DL", app._lang == "EN")
app._is_downloading = False
app._toggle_lang(); app.update(); check("retour FR", app._lang == "FR")
app._on_subtitle_change("auto"); check("sous-titres", app._subtitle_mode == "auto")
for k in ("tab_dl", "tab_conv", "tab_hist", "tab_settings"):
    app._tabs.set(app._tab(k)); app.update()
check("onglets OK", True)

# Faux téléchargement réussi -> boutons QR/dossier, fichiers retenus
app._begin_dl(); app._finish_ok(d, [ok_f, os.path.join(d, "absent.mp4")]); app._end_dl(); app.update()
check("fichiers produits retenus", app._last_dl_files == [ok_f])

# ── File d'attente ──────────────────────────────────────────────────────────
def run_loop(start, timeout=8):
    t0 = time.monotonic()
    def poll():
        if (not app._is_downloading and time.monotonic() - t0 > 0.3) or time.monotonic() - t0 > timeout:
            app.quit()
        else:
            app.after(50, poll)
    app.after(10, start); app.after(100, poll); app.mainloop()

calls = []
def fake_ok(url, fl, fmt, clip=None):
    calls.append((url, fl)); time.sleep(0.2)
    if "bad" in url: raise RuntimeError("boom")
    if "fail" in url: return          # échec "propre" (pas de fichier produit)
    app._finish_ok(d, [ok_f])
app._dl_worker = fake_ok
app._fmt_var.set(app.t("fmt_mp3_192"))
check("ajout file", app._queue_add(["https://example.com/a"]) == 1)
check("doublon ignoré", app._queue_add(["https://example.com/a"]) == 0)
app._fmt_var.set(app.t("fmt_mp4_720"))
app._queue_add(["https://example.com/bad", "https://example.com/fail", "https://example.com/c"])
app._queue_remove(app._queue[-1]["id"])
check("retrait d'un élément", [q["url"] for q in app._queue][-1].endswith("/fail"))
app.update()
check("carte file visible", app._queue_card.winfo_ismapped() or app._queue_card.grid_info() != {})
run_loop(app._queue_start)
st = {q["url"].rsplit("/", 1)[1]: q["status"] for q in app._queue}
check("statuts file", st == {"a": "done", "bad": "error", "fail": "error"}, st)
check("format figé à l'ajout", calls[0][1] == app.t("fmt_mp3_192") and calls[1][1] == app.t("fmt_mp4_720"), calls)
check("UI débloquée après la file", not app._is_downloading and not app._queue_active)
journal = app._log_box.get("1.0", "end")
check("erreur journalisée", "boom" in journal)
app._queue_clear_finished(); check("retirer les terminés", app._queue == [])

# Annulation : pause de la file, les éléments en attente restent
def fake_slow(url, fl, fmt, clip=None):
    for _ in range(100):
        if app._cancel_event.is_set(): return
        time.sleep(0.05)
    app._finish_ok(d, [ok_f])
app._dl_worker = fake_slow
app._queue_add(["https://example.com/s1", "https://example.com/s2"])
def start_then_cancel():
    app._queue_start(); app.after(400, app._toggle_dl)
run_loop(start_then_cancel)
st = [q["status"] for q in app._queue]
check("annulation = pause", st == ["cancelled", "pending"], st)
app._queue.clear()

# Lot .txt -> file
app._dl_worker = fake_ok
txt = os.path.join(SANDBOX, "urls.txt"); open(txt, "w").write("https://example.com/t1\nhttps://example.com/bad2\n")
import tkinter.filedialog as fd; fd.askopenfilename = lambda **k: txt
run_loop(app._import_txt_batch)
check("lot .txt via la file", [q["status"] for q in app._queue] == ["done", "error"])

# ── Cookies / conseils ──────────────────────────────────────────────────────
check("cookies aucun", app._ytdlp_cookie_opts() == {})
app._config["cookies_source"] = "firefox"; check("cookies firefox", app._ytdlp_cookie_opts() == {"cookiesfrombrowser": ("firefox",)})
app._config.update(cookies_source="file", cookies_file=txt); check("cookies fichier", app._ytdlp_cookie_opts() == {"cookiefile": txt})
app._config["cookies_source"] = "none"
check("conseil bot", app._hint_for_error("ERROR: Sign in to confirm you're not a bot") == app.t("log_hint_cookies"))
check("conseil cookies illisibles", app._hint_for_error("Could not copy Chrome cookie database") == app.t("log_hint_cookie_fail"))
check("pas de conseil", app._hint_for_error("HTTP Error 404") is None)

# ── Logs / rapport ──────────────────────────────────────────────────────────
from mediagrabber_app import logs as L
L.setup_logging(); L.log.info("test %s", os.path.expanduser("~"))
for h in L.log.handlers: h.flush()
rep = L.build_report(["entete"])
check("fichier log écrit", os.path.getsize(L.LOG_FILE) > 0)
check("rapport anonymisé", os.path.expanduser("~") not in rep and "entete" in rep)
check("journal visible -> log", "journal |" in open(L.LOG_FILE, encoding="utf-8").read())
app.report_callback_exception(ValueError, ValueError("x"), None)
check("erreur UI loggée", "Erreur dans l'interface" in open(L.LOG_FILE, encoding="utf-8").read())

# ── Mise à jour application (dépôt public de test) ──────────────────────────
from mediagrabber_app import app_update
app_update.UPDATE_REPO = "yt-dlp/yt-dlp"
rel = app_update.latest_release()
check("lecture release GitHub", rel and rel["version"] and rel["asset_url"] is None, rel)

# ── Qualités réelles ────────────────────────────────────────────────────────
from mediagrabber_app import media_info as MI
check("temps 80", MI.parse_time("80") == 80)
check("temps 1:20", MI.parse_time("1:20") == 80)
check("temps 1:02:03", MI.parse_time("1:02:03") == 3723)
check("temps 1m20", MI.parse_time("1m20") == 80)
check("temps vide", MI.parse_time("") is None)
try: MI.parse_time("abc"); check("temps invalide refusé", False)
except ValueError: check("temps invalide refusé", True)
check("format temps", MI.fmt_time(83) == "1:23" and MI.fmt_time(3723, ".") == "1.02.03")
fake_info = {"duration": 100, "formats": [
    {"height": 720, "vcodec": "avc1", "acodec": "none", "filesize": 50_000_000},
    {"height": 480, "vcodec": "avc1", "acodec": "none", "filesize": 20_000_000},
    {"vcodec": "none", "acodec": "opus", "filesize": 2_000_000}]}
q = MI.quality_summary(fake_info)
check("qualités détectées", q["h"] == [[720, 52_000_000], [480, 22_000_000]] and q["a"] == 2_000_000, q)
check("1080 indispo -> 720", MI.estimate(q, "fmt_mp4_1080") == ("720p", 52_000_000, "1080p"))
check("480 dispo", MI.estimate(q, "fmt_mp4_480") == ("480p", 22_000_000, None))
check("2K indispo -> 720", MI.estimate(q, "fmt_mp4_1440") == ("720p", 52_000_000, "1440p"))
check("2K dans le menu", "🎬 MP4 — 2K (1440p)" in i18n.format_labels("FR") and i18n.format_labels("FR")[1].endswith("(1440p)"))
check("taille mp3 192", MI.estimate(q, "fmt_mp3_192") == (None, 2_400_000, None))
# Flux HLS sans taille : valeurs RÉELLES mesurées (njX2bu-_Vw4, 127 s) — HLS 623 = 130 Mo une fois
# téléchargé, alors que débit x durée annonçait 223 Mo. Il faut prendre la version classique (131 Mo).
hls_info = {"duration": 127, "formats": [
    {"format_id": "623", "height": 1440, "vcodec": "vp09.00.50.08", "acodec": "none", "protocol": "m3u8_native", "tbr": 14050},
    {"format_id": "308", "height": 1440, "vcodec": "vp9", "acodec": "none", "protocol": "https", "filesize": 130_810_752},
    {"format_id": "336", "height": 1440, "vcodec": "vp9.2", "acodec": "none", "protocol": "https", "filesize": 238_691_937},
    {"format_id": "700", "height": 1440, "vcodec": "av01.0.12M.08", "acodec": "none", "protocol": "https", "filesize": 214_782_074},
    {"format_id": "999", "height": 2160, "vcodec": "vp09.00.51.08", "acodec": "none", "protocol": "m3u8_native", "tbr": 28000}]}
check("taille HLS = version classique même codec", MI._size(hls_info["formats"][0], 127, hls_info["formats"]) == 130_810_752)
check("taille HLS sans équivalent = inconnue (pas un faux chiffre)", MI._size(hls_info["formats"][4], 127, hls_info["formats"]) == 0)
check("taille inconnue affichée ?", MI.fmt_size(0) == "?")
check("clé de cache : lien de partage = même vidéo",
      utils.cache_key("https://youtu.be/abcdefghijk?si=AAA") == utils.cache_key("https://www.youtube.com/watch?v=abcdefghijk&si=BBB")
      == utils.cache_key("https://youtube.com/shorts/abcdefghijk"))
check("clé de cache : vidéos différentes", utils.cache_key("https://youtu.be/abcdefghijk") != utils.cache_key("https://youtu.be/abcdefghijz"))
check("clé de cache : playlist", utils.cache_key("https://www.youtube.com/playlist?list=PL1&si=x") == "v2|ytpl:PL1")
check("clé de cache : autres sites sans pistage",
      utils.cache_key("https://vimeo.com/123?utm_source=a&x=1") == utils.cache_key("https://vimeo.com/123?x=1"))

app._shown_q = q; app._fmt_var.set(app.t("fmt_mp4_1080")); app.update()
check("avertissement qualité affiché", "⚠" in app._lbl_vqual.cget("text") and "720p" in app._lbl_vqual.cget("text"))
app._fmt_var.set(app.t("fmt_mp4_480")); app.update()
check("estimation affichée", "480p" in app._lbl_vqual.cget("text") and "⚠" not in app._lbl_vqual.cget("text"))

# ── Aperçu instantané après Ctrl+V (cache) ──────────────────────────────────
app._info_cache[utils.cache_key("https://youtu.be/abcdefghijk")] = {"title": "Depuis le cache", "meta": "m", "pl_txt": "", "q": q}
app._tabs.set(app._tab("tab_dl")); app.update()
app._hide_info(); app._url_entry.delete(0, "end")
app._url_entry.insert(0, "https://www.youtube.com/watch?v=abcdefghijk&si=autre")   # comme un Ctrl+V
t_paste = time.monotonic(); shown_at = [None]
def poll_card():
    if app._lbl_vtitle.cget("text") == "Depuis le cache" and app._info_card.winfo_ismapped():
        shown_at[0] = time.monotonic() - t_paste; app.quit()
    elif time.monotonic() - t_paste > 5: app.quit()
    else: app.after(20, poll_card)
check("Ctrl+V et frappe reliés au champ URL", bool(app._url_entry._entry.bind("<<Paste>>")) and bool(app._url_entry._entry.bind("<KeyRelease>")))
app.after(0, app._on_url_typed)   # ce que déclenche la frappe / le collage
app.after(20, poll_card); app.mainloop()
check("aperçu après Ctrl+V depuis le cache, sans Entrée", shown_at[0] is not None and shown_at[0] < 1.0, (shown_at[0], app._last_url, app._lbl_vtitle.cget("text"), app._tabs.get(), app._info_card.winfo_ismapped()))
app._tabs.set(app._tab("tab_dl")); app.update()
app._hide_info(); app._url_entry.delete(0, "end")

# ── Extrait ─────────────────────────────────────────────────────────────────
app._queue.clear()
app._clip_start.insert(0, "1:20"); app._clip_end.insert(0, "2:45")
check("lecture extrait", app._read_clip() == (80, 165))
app._queue_add_entry_url("https://www.youtube.com/watch?v=clip1")
check("extrait dans la file", app._queue[-1]["clip"] == (80, 165))
check("champs extrait vidés", app._clip_start.get() == "" and app._clip_end.get() == "")
app._clip_start.insert(0, "2:00"); app._clip_end.insert(0, "1:00")
try: app._read_clip(); check("fin avant début refusée", False)
except ValueError: check("fin avant début refusée", True)
app._clip_start.delete(0, "end"); app._clip_end.delete(0, "end")
app._clip_start.insert(0, "10")
app._queue_add_entry_url("https://www.youtube.com/playlist?list=PLx")
check("pas d'extrait sur une playlist", app._queue[-1]["clip"] is None)
app._queue.clear()

# ── Options yt-dlp réelles (synchro + extrait) avec un faux YoutubeDL ──────
import yt_dlp as _real_ytdlp
from mediagrabber_app.ui import worker_ytdlp as W
class FakeYDL:
    calls = []
    def __init__(s, opts): s.opts = opts; FakeYDL.calls.append(opts)
    def __enter__(s): return s
    def __exit__(s, *a): pass
    def extract_info(s, url, download=False):
        return {"title": "Ma PL", "entries": [{"id": 1}]} if "playlist" in url else {"title": "Vidéo"}
RealYDL = _real_ytdlp.YoutubeDL
_real_ytdlp.YoutubeDL = FakeYDL
try:
    del app._dl_worker                       # retour au vrai worker
    app._out_folder = os.path.join(SANDBOX, "dl"); os.makedirs(app._out_folder, exist_ok=True)
    app._queue_add(["https://www.youtube.com/playlist?list=PLsync"])
    run_loop(app._queue_start)
    dl_opts = FakeYDL.calls[-1]
    check("synchro : archive dans le dossier de la playlist",
          dl_opts.get("download_archive", "").endswith(os.path.join("Ma PL", ".mediagrabber_archive.txt")), dl_opts.get("download_archive"))
    check("synchro : playlist à jour = succès", app._queue[-1]["status"] == "done")
    check("synchro : message à jour", app.t("log_sync_uptodate") in app._log_box.get("1.0", "end"))
    app._queue.clear(); FakeYDL.calls.clear()
    app._clip_start.insert(0, "1:20"); app._clip_end.insert(0, "2:45")
    app._queue_add_entry_url("https://www.youtube.com/watch?v=clip2")
    run_loop(app._queue_start)
    o = FakeYDL.calls[-1]
    check("extrait : download_ranges", o["download_ranges"]({"duration": 300}, None) == [{"start_time": 80, "end_time": 165}])
    check("extrait : coupe précise", o.get("force_keyframes_at_cuts") is True)
    check("extrait : nom de fichier", "[1.20-2.45]" in o["outtmpl"], o["outtmpl"])
    check("cookies dans les options", o.get("cookiefile") is None)   # cookies désactivés plus haut
finally:
    _real_ytdlp.YoutubeDL = RealYDL
app._queue.clear()

# ── Presse-papier ───────────────────────────────────────────────────────────
check("lien média reconnu", utils.is_media_url("https://www.youtube.com/watch?v=x") and utils.is_media_url("https://youtu.be/x")
      and utils.is_media_url("https://music.youtube.com/watch?v=x") and utils.is_media_url("https://vm.tiktok.com/x"))
check("autres liens ignorés", not utils.is_media_url("https://google.com") and not utils.is_media_url("bonjour")
      and not utils.is_media_url("https://youtube.com/a b") and not utils.is_media_url("https://notyoutube.com/x"))
clip_txt = ["https://youtu.be/copie1"]
app._clipboard_text = lambda: clip_txt[0]       # ne touche pas au vrai presse-papier
app._clip_last = ""
app._clip_poll(); app.update()
check("bandeau lien copié", app._toast_url == "https://youtu.be/copie1")
app._toast_action(False)
check("bandeau -> file", app._queue_has("https://youtu.be/copie1") and app._toast_url is None)
app._clip_poll(); check("pas de 2e bandeau pour le même lien", app._toast_url is None)
clip_txt[0] = "https://google.com/x"; app._clip_poll(); check("pas de bandeau hors site média", app._toast_url is None)
app._config["clipboard_watch"] = False
clip_txt[0] = "https://youtu.be/copie2"; app._clip_poll(); check("surveillance désactivable", app._toast_url is None)
app._config["clipboard_watch"] = True
app._queue.clear()

# ── Glisser-déposer ─────────────────────────────────────────────────────────
check("glisser-déposer initialisé", hasattr(app, "TkdndVersion"))
media_f = os.path.join(SANDBOX, "mon son.mp3"); open(media_f, "wb").write(b"x")
drop_txt = os.path.join(SANDBOX, "liens.txt"); open(drop_txt, "w").write("https://youtu.be/d1\nhttps://youtu.be/d2\n")
app._config["dnd_autostart"] = False
class Ev: data = "{%s} {%s} https://youtu.be/d3" % (media_f.replace("\\", "/"), drop_txt.replace("\\", "/"))
app._on_drop(Ev())
check("dépôt de liens + .txt -> file", sorted(q["url"] for q in app._queue) == ["https://youtu.be/d1", "https://youtu.be/d2", "https://youtu.be/d3"])
check("dépôt d'un fichier -> Convertir", [os.path.normcase(f) for f in app._conv_files] == [os.path.normcase(media_f)])
app._queue.clear()

# ── Conversion par lot (vrai ffmpeg) ────────────────────────────────────────
import subprocess
srcs = []
for i in (1, 2):
    p = os.path.join(SANDBOX, f"son{i}.wav")
    subprocess.run([paths.FFMPEG_EXE, "-v", "quiet", "-f", "lavfi", "-i", "sine=duration=1", "-y", p], check=True, **paths.NO_WINDOW)
    srcs.append(p)
conv_out = os.path.join(SANDBOX, "conv"); os.makedirs(conv_out)
app._conv_folder = conv_out; app._conv_set_files(srcs); app._cfmt_var.set("MP3")
check("2 fichiers sélectionnés", "2" in app._lbl_cfile.cget("text"))
t0 = time.monotonic()
def poll_conv():
    if (app._btn_conv.cget("state") == "normal" and time.monotonic() - t0 > 0.5) or time.monotonic() - t0 > 30: app.quit()
    else: app.after(100, poll_conv)
app.after(10, app._start_convert); app.after(200, poll_conv); app.mainloop()
check("conversion par lot", sorted(os.listdir(conv_out)) == ["son1.mp3", "son2.mp3"], os.listdir(conv_out))
check("statut 2/2", "2/2" in app._lbl_cstatus.cget("text"), app._lbl_cstatus.cget("text"))

# ── Paroles (LRCLIB, réseau) ────────────────────────────────────────────────
from mediagrabber_app import lyrics
synced, plain = lyrics.fetch("Daft Punk", "One More Time", "", 320)
check("paroles trouvées", synced.startswith("[") and "One more time" in synced)
mp3 = os.path.join(conv_out, "son1.mp3")
check("paroles ajoutées au fichier", lyrics.add_to_file(mp3, "Daft Punk", "One More Time", "", 320))
check("fichier .lrc créé", os.path.isfile(os.path.join(conv_out, "son1.lrc")))
from mutagen.id3 import ID3
check("paroles dans le MP3", "One more time" in str(ID3(mp3).getall("USLT")[0]))
check("pas de paroles inventées", lyrics.fetch("zzqxj artiste inconnu", "zzqxj titre") == ("", ""))

# ── Mode clair ──────────────────────────────────────────────────────────────
from mediagrabber_app.ui.constants import CANVAS_BG
app._toggle_theme(); app._redraw_speed(); app.update()
check("mode clair", app._dark is False and app._speed_canvas.cget("bg") == CANVAS_BG["light"])
app._toggle_theme(); app._redraw_speed(); app.update()
check("retour mode sombre", app._dark is True and app._speed_canvas.cget("bg") == CANVAS_BG["dark"])

app._on_close()
print()
print("RESULTAT:", "TOUT OK" if not fails else f"{len(fails)} ECHEC(S): {fails}")
sys.exit(1 if fails else 0)
