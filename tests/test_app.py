"""Tests automatiques de MediaGrabber (APPDATA redirigé : la vraie config n'est pas touchée)."""
import os, sys, json, tempfile, urllib.request, time, threading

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
L = i18n.STRINGS; CODES = [c for c, _ in i18n.LANGUAGES]
check("25 langues, toutes proposées", CODES == "FR EN ES DE IT PT NL PL TR RU UK AR FA UR HI BN TA ZH JA KO VI TH ID TL SW".split() and set(CODES) == set(L))
check("chaque langue a son nom à elle", len({n for _, n in i18n.LANGUAGES}) == 25)
for c, m in i18n._MORE.items(): check(f"{c} : aucun texte oublié ni en trop", set(m.TEXTS) == set(L["FR"]), str(set(m.TEXTS) ^ set(L["FR"])))
check("format FR->clé", i18n.format_key_from_label("🎬 MP4 — Meilleure qualité") == "fmt_mp4_best")
check("format EN->clé", i18n.format_key_from_label("🎵 WAV — Lossless") == "fmt_wav")
check("nouveaux libellés -> clé", all(i18n.format_key_from_label(i18n.STRINGS[l][k]) == k for l in CODES for k in i18n.FORMAT_KEYS))
import re
names = lambda s: sorted(re.findall(r"{(\w+)}", s))
for c in CODES[1:]:
    bad = [k for k, v in L[c].items() if names(v) != names(L["FR"][k]) or v.count("\n") != L["FR"][k].count("\n") or v != v.strip()]; check(f"{c} : mêmes variables et mêmes lignes", not bad, str(bad))
check("aucun emoji dans les textes", not [k for c in CODES for k, v in L[c].items() if re.search(r"[\u2190-\u2bff\U0001f000-\U0001ffff\ufe0f]", v)])
# Langue choisie dans l'installateur : elle compte une fois, ensuite les Réglages décident
i18n.INSTALL_LANG = os.path.join(SANDBOX, "langue.txt"); start = i18n.start_language
check("sans installateur : français, ou la langue gardée", start({}) == ("FR", None) and start({"lang": "IT"}) == ("IT", None) and start({"lang": "XX"}) == ("FR", None))
open(i18n.INSTALL_LANG, "w").write("ES 2026-12-24 10:00:00")
check("langue de l'installateur", start({}) == ("ES", "ES 2026-12-24 10:00:00") and start({"lang": "EN", "install_lang": "FR 2026-01-01 00:00:00"})[0] == "ES")
check("déjà prise en compte : les Réglages décident", start({"lang": "DE", "install_lang": "ES 2026-12-24 10:00:00"}) == ("DE", None))
open(i18n.INSTALL_LANG, "wb").write(b"\xff\xfe??"); check("fichier de langue abîmé", start({"lang": "PT"}) == ("PT", None)); os.remove(i18n.INSTALL_LANG)
iss = open(os.path.join(PROJECT, "installer.iss"), encoding="utf-8-sig").read()
check("désinstaller n'efface que l'application, même après une mise à jour", "UninstallLogMode=overwrite" in iss and 'Name: "{app}"' not in iss.split("[UninstallDelete]")[1].replace('dirifempty; Name: "{app}"', ""))
check("installateur : mêmes langues que l'application", re.findall(r"^\w+\.AppLang=(\w+)", iss, re.M) == CODES and len(re.findall(r'^Name: "\w+"; MessagesFile', iss, re.M)) == len(CODES))
check("ancien libellé affiché proprement", i18n.format_display("🎬 MP4 — 720p", "EN") == "MP4, 720p" and i18n.format_display("🎵 FLAC — Deezer", "FR") == "FLAC, Deezer")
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
check("iss autodesktop", "{autodesktop}" in iss and "{commondesktop}" not in iss)
check("iss accents", "Téléchargeur" in iss)
check("iss CRLF", "\r\n" in open(os.path.join(PROJECT, "installer.iss"), "rb").read().decode("utf-8-sig"))

# ── Moteur : démarrage, migration des réglages ──────────────────────────────
from mediagrabber_app.paths import CONFIG_FILE, HISTORY_FILE, ONBOARDING_FLAG
storage.save_json(ONBOARDING_FLAG, {"seen": 1})
# Ancienne config v2 : format en libellé FR, secret Spotify en clair, ancien cookie Deezer (ARL)
storage.save_json(CONFIG_FILE, {"format": "🎬 MP4 — Meilleure qualité", "spotify_client_secret": "SPCLAIR",
                                "deezer_arl": "ARLCLAIR", "deezer_yt_fallback": False, "theme": "blue"})
storage.save_json(HISTORY_FILE, [
    {"title": "recent", "url": "https://youtu.be/a", "format": "🎬 MP4 — 720p", "folder": d, "date": "18/10/2026 10:00"},
    {"title": "ancien", "url": "deezer/999", "format": "mp3", "folder": d, "date": "01/01/2025 10:00"},
])
from mediagrabber_app.engine import Engine, Host
from mediagrabber_app.engine import updates as updates_mod, history as history_mod, downloads as dl_mod

class FakeHost(Host):
    files, folder, save, clip, seq, closed, copied = [], "", "", "", 0, False, ""
    def pick_files(self, title, types, multiple=False): return self.files
    def pick_folder(self, start=""): return self.folder
    def save_file(self, name, types): return self.save
    def clipboard_text(self): return self.clip
    def clipboard_seq(self): return self.seq
    def set_clipboard(self, text): self.copied = text
    def close(self): self.closed = True

host = FakeHost()
app = Engine(host)
opened = []
dl_mod.open_in_explorer = history_mod.open_in_explorer = opened.append     # n'ouvre pas de vraies fenêtres
cfg = lambda: json.load(open(CONFIG_FILE, encoding="utf-8"))
c = cfg()
check("migration format -> clé", c.get("format_key") == "fmt_mp4_best", c)
check("migration secret Spotify chiffré", c.get("spotify_client_secret", "").startswith("dpapi:") and "SPCLAIR" not in json.dumps(c))
check("secret Spotify relu", app._get_secret("spotify_client_secret") == "SPCLAIR")
check("secret Spotify jamais envoyé à l'écran", "SPCLAIR" not in json.dumps(app.boot()) and app.settings()["spotify_secret_set"])
check("ancien cookie Deezer effacé", "deezer_arl" not in c and "ARLCLAIR" not in json.dumps(c) and "deezer_yt_fallback" not in c)
check("plus de code de déchiffrement Deezer", not any(hasattr(deezer, n) for n in ("stream_decrypt", "calc_key", "session", "make_opener", "cdn_url")))
b = app.boot()
check("démarrage : tout est sérialisable", json.loads(json.dumps(b))["name"] == "MediaGrabber" and len(b["formats"]) == 9)
check("guide déjà vu", b["guide"] is False)
os.remove(ONBOARDING_FLAG); check("guide au premier lancement", app.boot()["guide"] is True)
app.guide_done(); check("guide terminé retenu", app.boot()["guide"] is False)

# ── Réglages ────────────────────────────────────────────────────────────────
check("langue EN", app.set_option("lang", "EN")["lang"] == "EN" and app.strings()["nav_dl"] == "Download" and cfg()["lang"] == "EN")
check("format conservé après langue", app._current_format_key() == "fmt_mp4_best")
app.set_option("lang", "FR")
for k, v, want in (("appearance", "light", "light"), ("theme", "green", "green"), ("theme", "dark-blue", "dark-blue"),
                   ("subtitle_mode", "auto", "auto"), ("subtitle_mode", "all", "all"), ("subtitle_lang", "JA", "JA"), ("subtitle_lang", "xx", "JA"), ("speed_limit", 5, 5),
                   ("deezer_parallel", 8, 8), ("deezer_parallel", 99, 10), ("clipboard_watch", False, False),
                   ("playlist_sync", False, False), ("lyrics", False, False), ("auto_update", False, False)):
    check(f"réglage {k} = {v}", app.set_option(k, v)[k] == want and Engine(FakeHost()).settings()[k] == want)
check("limite de vitesse en octets", app._speed_limit == 5 * 1048576)
before = cfg()
for k, v in (("theme", "rouge"), ("lang", "XX"), ("spotify_client_secret", "x"), ("out_folder", "C:/"), ("cookies_source", "safari")):
    app.set_option(k, v)
check("valeurs inconnues refusées", cfg() == before)
for k, v in (("clipboard_watch", True), ("playlist_sync", True), ("lyrics", True), ("speed_limit", 0), ("subtitle_mode", "none"), ("theme", "blue")):
    app.set_option(k, v)
app.spotify_save(" ID1 ", " SEC1 ")
check("clé Spotify enregistrée", app.settings()["spotify_id"] == "ID1" and app._get_secret("spotify_client_secret") == "SEC1" and "SEC1" not in json.dumps(cfg()))
app.spotify_save("ID2"); check("secret gardé si non ressaisi", app._get_secret("spotify_client_secret") == "SEC1")
app.spotify_save("", ""); check("clé Spotify effacée", not app.settings()["spotify_secret_set"])
os.makedirs(paths.THUMB_DIR, exist_ok=True); open(os.path.join(paths.THUMB_DIR, "x.jpg"), "wb").write(b"0" * 5000)
check("taille du cache", app.settings()["cache_kb"] > 4); check("cache vidé", app.cache_clear()["cache_kb"] == 0)
check("raccourci : seulement avec l'exe", app.shortcut()["ok"] is False)
host.folder = os.path.join(SANDBOX, "x"); check("dossier choisi", app.choose_folder()["name"] == "x" and cfg()["out_folder"] == host.folder)
host.folder = ""; check("choix de dossier annulé", app.choose_folder()["name"] == "x")

# ── Événements ──────────────────────────────────────────────────────────────
s0 = app.events(0, 0)["seq"]
for i in range(50): app._set_progress(value=i / 50)
app._log("un"); app._log("deux")
ev = app.events(s0, 1)["events"]
check("progression : seul le dernier état", [e["data"]["value"] for e in ev if e["type"] == "progress"] == [0.98])
check("journal : toutes les lignes", [e["data"] for e in ev if e["type"] == "log"] == ["un", "deux"])
t0 = time.monotonic(); r = app.events(app._last_seq, 0.3)
check("attente sans événement", r["events"] == [] and 0.25 < time.monotonic() - t0 < 1)

# ── Historique ──────────────────────────────────────────────────────────────
h = app.history()
check("historique : plus récent en premier", [e["title"] for e in h["entries"]] == ["recent", "ancien"])
check("historique : libellé sans emoji", h["entries"][0]["format"] == "MP4, 720p")
check("historique : ancien lien Deezer réparé", h["entries"][1]["url"] == "https://www.deezer.com/track/999")
check("filtre vidéo", [e["title"] for e in app.history(kind="video")["entries"]] == ["recent"])
check("filtre audio", [e["title"] for e in app.history(kind="audio")["entries"]] == ["ancien"])
check("filtre Deezer / YouTube / Spotify", [app.history(source=x)["found"] for x in ("deezer", "youtube", "spotify")] == [1, 1, 0])
check("recherche", app.history(search="REC")["found"] == 1 and app.history(search="rien")["found"] == 0 and app.history(search="rec")["total"] == 2)
check("résumé", h["total"] == 2 and h["top"] in ("YouTube", "Deezer"), h)
check("ouverture : dossier de l'historique seulement", app.history_open(d) and not app.history_open("C:\\Windows") and opened == [d], opened)
opened.clear()
app._history_add("=cmd()", "https://youtu.be/z", "MP3, 320 kbit/s", d)
host.save = os.path.join(SANDBOX, "export.csv"); check("export CSV", app.history_export()["ok"])
csv = open(host.save, encoding="utf-8-sig").read()
check("export : contenu", csv.startswith("Date;Titre") and csv.count("\n") == 4 and "\"'=cmd()\"" in csv, csv)
host.save = ""; check("export annulé", app.history_export()["ok"] is False)
app.history_delete(app.history(search="cmd")["entries"][0]["key"])
check("suppression d'une ligne", app.history()["total"] == 2 and len(json.load(open(HISTORY_FILE, encoding="utf-8"))) == 2)
big = [{"title": f"t{i}", "url": f"https://youtu.be/{i}", "format": "mp4", "folder": d, "date": "18/10/2026 10:00"} for i in range(5000)]
old, app._history = app._history, big
t0 = time.monotonic(); p1, p2 = app.history(limit=40), app.history(offset=4980, limit=40)
check("5000 lignes : rapide, par pages", len(p1["entries"]) == 40 and len(p2["entries"]) == 20 and time.monotonic() - t0 < 1, time.monotonic() - t0)
app._history = old

# ── File d'attente ──────────────────────────────────────────────────────────
def wait_idle(timeout=8):
    t0 = time.monotonic()
    while app._is_downloading and time.monotonic() - t0 < timeout: time.sleep(0.02)
    return not app._is_downloading
def statuses(): return {q["url"].rsplit("/", 1)[1]: q["status"] for q in app._queue}

app._fill_titles = lambda urls: None          # pas de réseau ici
calls = []
def fake_ok(url, fl, fmt, clip=None):
    calls.append((url, fl)); time.sleep(0.15)
    if "bad" in url: raise RuntimeError("boom")
    if "fail" in url: return          # échec "propre" (pas de fichier produit)
    app._finish_ok(d, [ok_f, os.path.join(d, "absent.mp4")])
app._dl_worker = fake_ok
app.set_format("fmt_mp3_192")
check("ajout sans lancer", app.add("https://example.com/a", start=False)["ok"] and not app._is_downloading)
check("doublon refusé", app.add("https://example.com/a", start=False)["code"] == "queue_dup")
check("texte refusé", app.add("bonjour")["code"] == "bad_link" and app.add("")["code"] == "bad_link" and app.add("https://a b")["code"] == "bad_link")
app.set_format("fmt_mp4_720")
for x in ("bad", "fail", "c"): app.add(f"https://example.com/{x}", start=False)
app.queue_remove(app._queue[-1]["id"])
check("retrait d'un élément", list(statuses()) == ["a", "bad", "fail"])
app.queue_start(); time.sleep(0.05)
check("ajout pendant un téléchargement", app.add("https://example.com/plus", start=False)["ok"])
check("élément en cours non retirable", app.queue_remove(app._queue[0]["id"]) and "a" in statuses())
wait_idle()
check("statuts file", statuses() == {"a": "done", "bad": "error", "fail": "error", "plus": "done"}, statuses())
check("format figé à l'ajout", calls[0][1] == "MP3, 192 kbit/s" and calls[1][1] == "MP4, 720p", calls)
check("bilan", (app._result["ok"], app._result["bad"], app._result["files"]) == (2, 2, 2) and app._result["bytes"] == 2000, app._result)
check("fichiers produits retenus", app._last_dl_files == [ok_f, ok_f])
check("erreur journalisée", any("boom" in l for l in app._log_lines))
check("erreur sur l'élément", "boom" in app._queue_state()["items"][1]["error"]["text"])
calls.clear(); app.queue_retry(app._queue[1]["id"]); wait_idle(); check("réessayer", [c[0][-3:] for c in calls] == ["bad"])
app.queue_clear_finished(); check("retirer les terminés", app._queue == [])

# Annulation : pause de la file, les éléments en attente restent
def fake_slow(url, fl, fmt, clip=None):
    for _ in range(100):
        if app._cancel_event.is_set(): return
        time.sleep(0.05)
app._dl_worker = fake_slow
app.add("https://example.com/s1", start=False); app.add("https://example.com/s2")
time.sleep(0.3); app.cancel(); check("annulation rapide", wait_idle(2))
check("annulation = pause", list(statuses().values()) == ["cancelled", "pending"], statuses())
app._queue.clear()

# Clé Spotify, ffmpeg
check("Spotify sans clé", app.add("https://open.spotify.com/track/x")["code"] == "spot_no_key")
app._config["spotify_client_id"] = "x"; check("Spotify avec clé", app.add("https://open.spotify.com/track/x", start=False)["ok"] and app._queue[-1]["audio"])
app._queue.clear(); app._ffmpeg = False; app.set_format("fmt_wav")
check("audio sans ffmpeg refusé", app.add("https://example.com/w")["code"] == "no_ffmpeg"); app._ffmpeg = True

# Liste .txt
app.set_format("fmt_mp4_720"); app._dl_worker = fake_ok
txt = os.path.join(SANDBOX, "urls.txt"); open(txt, "w", encoding="utf-8-sig").write("https://example.com/t1\nnote\nhttps://example.com/bad2\n")
host.files = [txt]; check("import .txt", app.import_list()["ok"]); wait_idle()
check("liste .txt via la file", [q["status"] for q in app._queue] == ["done", "error"])
open(txt, "w").write("rien ici"); check("liste vide", app.import_list()["code"] == "import_empty")
host.files = []; check("import annulé", app.import_list()["code"] == "none"); app._queue.clear()

# ── Partage QR, dossier ─────────────────────────────────────────────────────
app._last_dl_files = [ok_f]; sh = app.share_start()
check("partage QR", sh["ok"] and sh["image"].startswith("data:image/png") and urllib.request.urlopen(sh["url"], timeout=5).status == 200)
app.share_stop()
try: urllib.request.urlopen(sh["url"], timeout=2); check("partage arrêté", False)
except OSError: check("partage arrêté", True)
app._last_dl_files = []; check("rien à partager", app.share_start()["code"] == "qr_none")
app._last_dl_files = [ok_f]; app.open_result(); app._last_dl_files = [ok_f, txt]; app._last_dl_path = d; app.open_result()
check("ouvrir le dossier", opened == [ok_f, d], opened)

# ── Cookies / conseils ──────────────────────────────────────────────────────
check("cookies aucun", app._ytdlp_cookie_opts() == {})
for b_ in ("firefox", "chrome", "edge", "brave", "opera", "vivaldi"):
    app.set_option("cookies_source", b_); check(f"cookies {b_}", app._ytdlp_cookie_opts() == {"cookiesfrombrowser": (b_,)})
host.files = [txt]; st = app.cookies_choose()
check("cookies fichier", app._ytdlp_cookie_opts() == {"cookiefile": txt} and st["cookies_source"] == "file" and st["cookies_file"] == "urls.txt")
host.files = []; app.set_option("cookies_source", "none")
check("conseil bot", app._hint_for_error("ERROR: Sign in to confirm you're not a bot") == app.t("hint_cookies"))
check("conseil cookies illisibles", app._hint_for_error("Could not copy Chrome cookie database") == app.t("hint_cookie_fail"))
check("pas de conseil", app._hint_for_error("HTTP Error 404") is None)

# ── Logs / rapport ──────────────────────────────────────────────────────────
from mediagrabber_app import logs as L
L.setup_logging(); L.log.info("test %s", os.path.expanduser("~")); app.page_error("Erreur JS test")
for h_ in L.log.handlers: h_.flush()
app.report_copy()
check("rapport copié et anonymisé", os.path.expanduser("~") not in host.copied and "MediaGrabber" in host.copied and "ffmpeg" in host.copied)
logtxt = open(L.LOG_FILE, encoding="utf-8").read()
check("journal visible -> log", "journal |" in logtxt); check("erreur de la page loggée", "Erreur JS test" in logtxt)

# ── Mises à jour ────────────────────────────────────────────────────────────
from mediagrabber_app import app_update, ytdlp_update
app_update.UPDATE_REPO = "yt-dlp/yt-dlp"
rel = app_update.latest_release()
check("lecture release GitHub", rel and rel["version"] and rel["asset_url"] is None, rel)
# Linux : ses fichiers sortent à part, en bêta. Une version sans fichier Linux n'y est pas annoncée
import io
def seen_by(platform, version, *found):
    rels = [{"tag_name": t, "html_url": "page " + t, "assets": [{"name": n, "browser_download_url": n} for n in names]} for t, *names in found]; asked = []
    keep = sys.platform, app_update.VERSION, app_update.urllib.request.urlopen
    app_update.urllib.request.urlopen = lambda req, **k: asked.append(req.full_url) or io.BytesIO(json.dumps(rels[0] if req.full_url.endswith("/latest") else rels).encode())
    sys.platform, app_update.VERSION = platform, version
    try: r = app_update.latest_release()
    finally: sys.platform, app_update.VERSION, app_update.urllib.request.urlopen = keep
    return r and (r["version"], r["page"], r["asset_url"])
WIN, LIN = ("v2.6.3", "MediaGrabber_Setup_v2.6.3.exe"), ("v2.6.2-linux-beta", "MediaGrabber_v2.6.2_Linux.AppImage")
check("Linux : version sans fichier Linux passée sous silence", seen_by("linux", "2.6.2", WIN, LIN) is None and seen_by("linux", "2.6.2", WIN) is None and seen_by("linux", "2.6.2") is None)
check("Linux : version avec un fichier Linux annoncée", seen_by("linux", "2.6.2", WIN, LIN, ("v2.6.10-linux-beta", "MediaGrabber_v2.6.10_Linux.AppImage")) == ("2.6.10", "page v2.6.10-linux-beta", None))
check("Windows : toujours la version principale", seen_by("win32", "2.6.2", WIN, LIN) == ("2.6.3", "page v2.6.3", "MediaGrabber_Setup_v2.6.3.exe") and seen_by("win32", "2.6.3", WIN, LIN) is None)
saved = ytdlp_update.check_and_download, app_update.latest_release
def run_check(engine, release):
    def e(): 
        if isinstance(engine, Exception): raise engine
        return engine
    ytdlp_update.check_and_download = e; app_update.latest_release = lambda: release
    app.check_updates(True)
    while app._update_checking: time.sleep(0.01)
    time.sleep(0.05); return app._update_state
check("tout est à jour", run_check(None, None)["text"] == app.t("u_ok") and cfg()["last_update_check"] > 0)
check("nouveau yt-dlp", "2099" in run_check("2099.1", None)["text"])
check("échec de vérification", run_check(OSError("réseau"), None)["kind"] == "error")
fake_rel = {"version": "9.9.9", "page": "https://exemple.invalid", "asset_url": None}
st = run_check(None, fake_rel); check("nouvelle version proposée", st["offer"]["version"] == "9.9.9" and st["offer"]["install"] is False)
web = []; utils.webbrowser.open = web.append
app._is_downloading = True; check("pas de mise à jour pendant un téléchargement", app.update_accept()["code"] == "u_busy" and not web); app._is_downloading = False
app.update_accept(); check("page de la nouvelle version", web == ["https://exemple.invalid"])
# Au lancement : l'app est vérifiée à chaque fois, yt-dlp une fois par demi-journée, et rien si le réglage est coupé
from mediagrabber_app.engine import core as core_mod
class NowTimer(threading.Thread):
    def __init__(self, delay, fn): super().__init__(target=fn, daemon=True)
def launch(hours, auto=True):
    seen = []; ytdlp_update.check_and_download = lambda *a, **k: seen.append("yt-dlp"); app_update.latest_release = lambda: seen.append("app") or fake_rel
    app._save_config(last_update_check=time.time() - hours * 3600, auto_update=auto); app._set_update("")
    keep = core_mod.threading.Timer, app._warm_up, app._clip_watch, app._extension_refresh
    core_mod.threading.Timer = NowTimer; app._warm_up = app._clip_watch = app._extension_refresh = lambda: None
    before = cfg()["last_update_check"]
    try: app.start(); time.sleep(0.5)
    finally: core_mod.threading.Timer, app._warm_up, app._clip_watch, app._extension_refresh = keep
    return seen, (app._update_state["offer"] or {}).get("version"), cfg()["last_update_check"] > before
check("relancée 2 h après : nouvelle version proposée", launch(2) == (["app"], "9.9.9", False), launch(2))
check("relancée 13 h après : yt-dlp aussi", launch(13) == (["yt-dlp", "app"], "9.9.9", True))
check("vérification automatique coupée : rien", launch(13, False) == ([], None, False))
# « Plus tard » : la même version ne se représente qu'une semaine après, une plus récente tout de suite
quiet = lambda: (launch(2), app._update_state["offer"]["quiet"])[1]
check("jamais refusée : message", quiet() is False)
app.update_later(); check("refusée : plus de message au lancement suivant", quiet() is True)
check("refusée : toujours proposée dans les Réglages", app._update_state["offer"]["version"] == "9.9.9" and app._update_state["kind"] == "ok")
def refused(days, v="9.9.9"): app._save_config(update_later={"version": v, "time": time.time() - days * 86400})
refused(6.9); check("6 jours après : pas de message", quiet() is True)
refused(7.1); check("une semaine après : message", quiet() is False)
refused(-3); check("horloge reculée : message", quiet() is False)
refused(1, "9.9.8"); check("version plus récente que la refusée : message", quiet() is False)
app._save_config(update_later="abîmé"); check("réglage abîmé : message", quiet() is False)
refused(1); st = run_check(None, fake_rel); check("vérification demandée à la main : message", st["offer"]["quiet"] is False)
ytdlp_update.check_and_download, app_update.latest_release = saved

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
check("2K dans le menu", i18n.FORMAT_KEYS[1] == "fmt_mp4_1440" and "1440p" in i18n.STRINGS["FR"]["fmt_mp4_1440"])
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
check("clé de cache : playlist", utils.cache_key("https://www.youtube.com/playlist?list=PL1&si=x") == "v3|ytpl:PL1")
check("clé de cache : autres sites sans pistage",
      utils.cache_key("https://vimeo.com/123?utm_source=a&x=1") == utils.cache_key("https://vimeo.com/123?x=1"))


# ── Aperçu ──────────────────────────────────────────────────────────────────
from PIL import Image
thumb = os.path.join(SANDBOX, "th.jpg"); Image.new("RGB", (640, 360), "red").save(thumb)
app._info_cache[utils.cache_key("https://youtu.be/abcdefghijk")] = {"title": "<b>Titre</b>", "author": "A", "duration": 100, "q": q, "thumb_path": thumb, "film": None, "langs": []}
t0 = time.monotonic(); pv = app.preview("https://www.youtube.com/watch?v=abcdefghijk&si=autre")
check("aperçu depuis le cache", pv["found"] and pv["title"] == "<b>Titre</b>" and pv["best"] == "720p" and pv["thumb"].startswith("data:image/jpeg") and time.monotonic() - t0 < 0.5)
check("aperçu : 1080p indisponible signalé", pv["formats"]["fmt_mp4_1080"] == {"res": "720p", "size": 52_000_000, "wanted": "1080p"})
check("aperçu : 480p", pv["formats"]["fmt_mp4_480"]["size"] == 22_000_000 and pv["formats"]["fmt_mp4_480"]["wanted"] is None)
check("aperçu Spotify / Deezer sans attente", [app.preview(u)["source"] for u in ("https://open.spotify.com/x", "https://www.deezer.com/x")] == ["spotify", "deezer"])
check("petites miniatures", len(app.thumbs(["https://youtu.be/abcdefghijk", "https://youtu.be/zzzzzzzzzzz"])["https://youtu.be/abcdefghijk"]) < 9000)
app._info_cache["v2|yt:ancienneabc"] = {"title": "Vieux", "thumb_path": thumb}
check("miniatures de la version 2.x encore utilisées", app.thumbs(["https://youtu.be/ancienneabc"])["https://youtu.be/ancienneabc"] != "")
check("taille attendue (barre qui ne recule pas)", app._expected_size("https://youtu.be/abcdefghijk", i18n.FORMATS_DATA["fmt_mp4_480"]) == 22_000_000)

# ── Extrait ─────────────────────────────────────────────────────────────────
app._queue.clear()
app.add("https://www.youtube.com/watch?v=clip1", "1:20", "2:45", start=False)
check("extrait dans la file", app._queue[-1]["clip"] == (80, 165))
check("fin avant début refusée", app.add("https://www.youtube.com/watch?v=clip3", "2:00", "1:00")["code"] == "clip_invalid")
check("temps illisible refusé", app.add("https://www.youtube.com/watch?v=clip3", "abc", "")["code"] == "clip_invalid")
app.add("https://www.youtube.com/playlist?list=PLx", "10", "", start=False)
check("pas d'extrait sur une playlist", app._queue[-1]["clip"] is None)
app._queue.clear()

# ── Options yt-dlp réelles (synchro, extrait, progression) avec un faux YoutubeDL ──
import yt_dlp as _real_ytdlp
class FakeYDL:
    calls = []; steps = []; cookiejar = ()
    def __init__(s, opts): s.opts = opts; FakeYDL.calls.append(opts)
    def __enter__(s): return s
    def __exit__(s, *a): pass
    def add_post_processor(s, *a, **k): pass
    def extract_info(s, url, download=False):
        for st in FakeYDL.steps if download else []:
            time.sleep(0.27); s.opts["progress_hooks"][0]({**st, "info_dict": {"id": "v"}})
        return {"title": "Ma PL", "entries": [{"id": 1}]} if "playlist" in url else {"title": "Vidéo"}
RealYDL = _real_ytdlp.YoutubeDL
_real_ytdlp.YoutubeDL = FakeYDL
try:
    del app._dl_worker                       # retour au vrai téléchargeur
    app._out_folder = os.path.join(SANDBOX, "dl"); os.makedirs(app._out_folder, exist_ok=True)
    app.add("https://www.youtube.com/playlist?list=PLsync"); wait_idle()
    dl_opts = FakeYDL.calls[-1]
    check("synchro : archive dans le dossier de la playlist",
          dl_opts.get("download_archive", "").endswith(os.path.join("Ma PL", ".mediagrabber_archive.txt")), dl_opts.get("download_archive"))
    check("synchro : playlist à jour = succès", app._queue[-1]["status"] == "done")
    check("synchro : message à jour", app.t("log_uptodate") in app._log_lines)
    app._queue.clear(); FakeYDL.calls.clear()
    app.add("https://www.youtube.com/watch?v=clip2", "1:20", "2:45"); wait_idle()
    o = FakeYDL.calls[-1]
    check("extrait : download_ranges", o["download_ranges"]({"duration": 300}, None) == [{"start_time": 80, "end_time": 165}])
    check("extrait : coupe précise", o.get("force_keyframes_at_cuts") is True)
    check("extrait : nom de fichier", "[1.20-2.45]" in o["outtmpl"], o["outtmpl"])
    check("rien produit = échec expliqué", app._queue[-1]["status"] == "error" and app._queue[-1]["error"]["text"] == app.t("log_no_file"))
    app._queue.clear(); FakeYDL.calls.clear()
    app.set_option("subtitle_mode", "auto"); app.set_option("speed_limit", 3)
    M = 1_000_000; seen = []
    real_prog = app._set_progress; app._set_progress = lambda **k: (seen.append(k.get("value")), real_prog(**k))
    FakeYDL.steps = [{"status": "downloading", "downloaded_bytes": 10*M, "total_bytes": 20*M, "speed": 2*M},
                     {"status": "finished", "downloaded_bytes": 20*M, "total_bytes": 20*M},
                     {"status": "downloading", "downloaded_bytes": 0, "total_bytes": 2*M, "speed": 2*M},
                     {"status": "downloading", "downloaded_bytes": 1*M, "total_bytes": 2*M, "speed": 2*M}]
    app.set_format("fmt_mp4_480"); app.add("https://youtu.be/abcdefghijk"); wait_idle()
    o = FakeYDL.calls[-1]; vals = [v for v in seen if v is not None]
    check("sous-titres et limite transmis à yt-dlp", o["writesubtitles"] and o["writeautomaticsub"] and o["ratelimit"] == 3 * 1048576)
    check("barre : image puis son, sans recul", vals == sorted(vals) and abs(vals[0] - 10/22) < .01 and abs(vals[-1] - 21/22) < .01, vals)
    app._set_progress = real_prog; app.set_option("subtitle_mode", "none"); app.set_option("speed_limit", 0)
    FakeYDL.steps = []; covers = {}
    for key in ("fmt_wav", "fmt_mp3_320"):
        app._queue.clear(); app.set_format(key); app.add("https://example.com/son"); wait_idle(); o = FakeYDL.calls[-1]
        covers[key] = (bool(o.get("writethumbnail")), "EmbedThumbnail" in [p["key"] for p in o["postprocessors"]])
    check("pochette : pas en WAV, qui n'en accepte pas", covers == {"fmt_wav": (False, False), "fmt_mp3_320": (True, True)}, covers)
finally:
    _real_ytdlp.YoutubeDL = RealYDL
app._queue.clear()

# ── Presse-papier ───────────────────────────────────────────────────────────
check("lien média reconnu", utils.is_media_url("https://www.youtube.com/watch?v=x") and utils.is_media_url("https://youtu.be/x")
      and utils.is_media_url("https://music.youtube.com/watch?v=x") and utils.is_media_url("https://vm.tiktok.com/x"))
check("autres liens ignorés", not utils.is_media_url("https://google.com") and not utils.is_media_url("bonjour")
      and not utils.is_media_url("https://youtube.com/a b") and not utils.is_media_url("https://notyoutube.com/x"))
def clip_events(text):
    s = app._last_seq; host.clip = text; app._clip_check()
    return [e["data"]["url"] for e in app.events(s, 0)["events"] if e["type"] == "clip"]
check("lien copié proposé", clip_events("https://youtu.be/copie1") == ["https://youtu.be/copie1"])
check("pas proposé deux fois", clip_events("https://youtu.be/copie1") == [])
check("hors site média ignoré", clip_events("https://google.com/x") == [])
app.set_option("clipboard_watch", False); check("surveillance désactivable", clip_events("https://youtu.be/copie2") == [])
app.set_option("clipboard_watch", True); check("bouton Coller", app.paste() == "https://youtu.be/copie2")

# ── Glisser-déposer ─────────────────────────────────────────────────────────
media_f = os.path.join(SANDBOX, "mon son.mp3"); open(media_f, "wb").write(b"x")
drop_txt = os.path.join(SANDBOX, "liens.txt"); open(drop_txt, "w").write("https://youtu.be/d1\nhttps://youtu.be/d2\n")
app._config["dnd_autostart"] = False
r = app.drop([media_f, drop_txt], "https://youtu.be/d3")
check("dépôt de liens + .txt -> file", sorted(q["url"] for q in app._queue) == ["https://youtu.be/d1", "https://youtu.be/d2", "https://youtu.be/d3"] and r["links"] == 3)
check("dépôt d'un fichier -> Convertir", [f["path"] for f in app._conv_files] == [os.path.normpath(media_f)] and r["files"] == 1)
check("dépôt inutile expliqué", app.drop([os.path.join(PROJECT, "LICENSE")])["text"] == app.t("conv_none"))
app._queue.clear(); app.conv_clear()

# ── Conversion (vrai ffmpeg) ────────────────────────────────────────────────
import subprocess
srcs = []
for i in (1, 2):
    p = os.path.join(SANDBOX, "src", f"son{i}.wav"); os.makedirs(os.path.dirname(p), exist_ok=True)
    subprocess.run([paths.FFMPEG_EXE, "-v", "quiet", "-f", "lavfi", "-i", "sine=duration=1", "-y", p], check=True, **paths.NO_WINDOW)
    srcs.append(p)
def wait_conv(t=30):
    t0 = time.monotonic()
    while app._conv_running and time.monotonic() - t0 < t: time.sleep(0.02)
conv_out = os.path.join(SANDBOX, "conv"); host.folder = conv_out; os.makedirs(conv_out)
check("dossier de sortie", app.conv_choose_folder()["name"] == "conv" and cfg()["conv_folder"] == conv_out)
check("rien à convertir", app.conv_start()["code"] == "conv_none")
host.folder = os.path.dirname(srcs[0]); check("choisir un dossier entier", app.conv_pick_folder()["added"] == 2)
host.files = srcs; check("doublons ignorés", app.conv_pick()["code"] == "conv_none" and len(app._conv_files) == 2)
app.conv_start(); wait_conv()
check("conversion par lot", sorted(os.listdir(conv_out)) == ["son1.mp3", "son2.mp3"], os.listdir(conv_out))
check("bilan 2 sur 2", app._conv_result == {"ok": 2, "n": 2, "cancelled": False} and all(f["value"] == 1 for f in app._conv_files))
for fmt in i18n.CONV_FMTS[2:]:                       # WAV M4A AVI MKV WEBM OGG FLAC
    app.conv_set_format(fmt); app.conv_clear(); app.conv_add([srcs[0]]); app.conv_start(); wait_conv()
    check(f"conversion vers {fmt}", app._conv_result["ok"] == 1 and os.path.getsize(os.path.join(conv_out, "son1." + fmt.lower())) > 0, app._conv_files)
app.conv_set_format("MP4"); app.conv_clear(); app.conv_add([srcs[0]]); app.conv_start(); wait_conv(); check("conversion vers MP4", app._conv_result["ok"] == 1)
app._conv_folder = os.path.dirname(srcs[0]); app.conv_set_format("WAV"); app.conv_clear(); app.conv_add([srcs[0]]); app.conv_start(); wait_conv()
check("jamais le fichier d'origine écrasé", os.path.isfile(srcs[0].replace(".wav", "_converted.wav")))
bad = os.path.join(SANDBOX, "casse.mp3"); open(bad, "w").write("pas un son")
app._conv_folder = conv_out; app.conv_set_format("OGG"); app.conv_add([bad]); app.conv_start(); wait_conv()
check("fichier abîmé = échec expliqué", app._conv_files[-1]["status"] == "error" and app._conv_files[-1]["error"] and not os.path.exists(os.path.join(conv_out, "casse.ogg")))
long = os.path.join(SANDBOX, "long.wav")
subprocess.run([paths.FFMPEG_EXE, "-v", "quiet", "-f", "lavfi", "-i", "sine=duration=3000", "-y", long], check=True, **paths.NO_WINDOW)
app.conv_set_format("MP3"); app.conv_add([long]); app.conv_start(); time.sleep(0.8)
check("avancement dans un fichier", 0 < app._conv_files[0]["value"] < 1, app._conv_files[0]["value"])
check("fermeture : conversion signalée", app.busy() == "conv")
app.conv_cancel(); wait_conv(3); check("conversion annulée, rien d'incomplet", app._conv_result["cancelled"] and not os.path.exists(os.path.join(conv_out, "long.mp3")))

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

# ── Fermeture ───────────────────────────────────────────────────────────────
app._dl_worker = fake_slow; app.add("https://example.com/fin"); time.sleep(0.2)
check("fermeture : téléchargement signalé", app.busy() == "dl")
app.close(); check("fermeture propre", wait_idle(2) and app.events(app._last_seq, 5)["closing"])
print()
print("RESULTAT:", "TOUT OK" if not fails else f"{len(fails)} ECHEC(S): {fails}")
sys.stdout.flush(); os._exit(1 if fails else 0)
