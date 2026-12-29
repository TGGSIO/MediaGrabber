"""
Les fichiers de l'utilisateur : jamais effacés, jamais écrasés, jamais pris pour un autre.
De vrais téléchargements et de vraies conversions, depuis un petit site ouvert sur cette machine. Environ 40 secondes.
"""
import hashlib, http.server, os, shutil, subprocess, sys, tempfile, threading, time, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANDBOX = tempfile.mkdtemp(prefix="mg_fichiers_")
os.environ["APPDATA"] = os.environ["LOCALAPPDATA"] = os.environ["MEDIAGRABBER_HOME"] = SANDBOX
sys.path.insert(0, ROOT)
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from mediagrabber_app import app_update, deezer, logs, lyrics, utils
from mediagrabber_app.engine import core, worker_deezer, worker_spotdl, worker_ytdlp
from mediagrabber_app.paths import FFMPEG_EXE, HISTORY_FILE, NO_WINDOW, QUEUE_FILE
from mediagrabber_app.storage import load_json, save_json

for m in (worker_ytdlp, worker_deezer, worker_spotdl): m.send_notification = lambda *a: None
_lyrics = lyrics.add_to_file; lyrics.add_to_file = lambda *a, **k: False
_find, _fetch = deezer.find_on_youtube, deezer.fetch_tracks
bad = 0
def check(name, ok, info=""):
    global bad
    bad += not ok; print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"   -> {info}"), flush=True)

SITE = os.path.join(SANDBOX, "site"); os.makedirs(SITE)
def ff(*a): subprocess.run([FFMPEG_EXE, "-v", "error", "-y", *a], check=True, **NO_WINDOW)
def film(name, h=180, freq=300, dur=2):
    p = os.path.join(SITE, name); os.makedirs(os.path.dirname(p), exist_ok=True)
    ff("-f", "lavfi", "-i", f"testsrc=s={h * 16 // 9 // 2 * 2}x{h}:d={dur}", "-f", "lavfi", "-i", f"sine={freq}:d={dur}",
       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", p)
    return p
def streams(p):
    r = subprocess.run([FFMPEG_EXE, "-hide_banner", "-i", p], capture_output=True, **NO_WINDOW).stderr.decode("utf-8", "replace")
    return [l for l in r.splitlines() if "Stream #" in l]

class Site(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a): super().__init__(*a, directory=SITE)
    def log_message(self, *a): pass
    def do_GET(self):
        if not self.path.startswith("/lent/"): return super().do_GET()
        self.send_response(200); self.send_header("Content-Type", "video/mp4"); self.send_header("Content-Length", "8000000"); self.end_headers()
        try:
            for _ in range(400): self.wfile.write(b"x" * 20000); time.sleep(.05)
        except OSError: pass
    def translate_path(self, path):
        if path.startswith("/tout/"): return os.path.join(SITE, "a", "Live.mp4")       # n'importe quel titre
        return super().translate_path(path)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site); threading.Thread(target=srv.serve_forever, daemon=True).start()
B = f"http://127.0.0.1:{srv.server_address[1]}/"

film("a/Live.mp4"); film("b/Live.mp4", 240, 900)
e = core.Engine(); e._save_config(auto_update=False, clipboard_watch=False)

def folder(name):
    d = os.path.join(SANDBOX, "sortie", name); os.makedirs(d, exist_ok=True); e._out_folder = d; return d
def wait():
    t = time.monotonic()
    while e._is_downloading and time.monotonic() - t < 60: time.sleep(.03)
def get(url, key="fmt_mp4_best", **k):
    e.set_format(key); r = e.add(url, **k)
    if not r["ok"]: return r["code"]
    wait(); return e._queue[-1]["status"]
def files(d): return sorted(os.listdir(d))
def text(path, s="à moi"):
    with open(path, "w", encoding="utf-8") as f: f.write(s)
def read(path):
    with open(path, encoding="utf-8", errors="replace") as f: return f.read()

# ── Télécharger ──
d = folder("video puis son")
r = [get(B + "a/Live.mp4"), get(B + "a/Live.mp4", "fmt_mp3_320"), get(B + "a/Live.mp4", "fmt_wav"), get(B + "a/Live.mp4", "fmt_m4a")]
check("demander le son n'efface pas la vidéo", r == ["done"] * 4 and files(d) == ["Live.m4a", "Live.mp3", "Live.mp4", "Live.wav"], (r, files(d)))
check("et chacun est le bon", len(streams(os.path.join(d, "Live.mp4"))) == 2 and "mp3" in streams(os.path.join(d, "Live.mp3"))[0])

d = folder("meme titre")
r = [get(B + "a/Live.mp4"), get(B + "b/Live.mp4")]
check("deux vidéos du même titre : deux fichiers", r == ["done"] * 2 and files(d) == ["Live (2).mp4", "Live.mp4"] and "x240" in "".join(streams(os.path.join(d, "Live (2).mp4"))), files(d))
r = [get(B + "a/Live.mp4"), get(B + "b/Live.mp4")]
check("les redemander ne fait pas de copie", r == ["done"] * 2 and files(d) == ["Live (2).mp4", "Live.mp4"] and os.path.basename(e._last_dl_files[0]) == "Live (2).mp4", (files(d), e._last_dl_files))
get(B + "a/Live.mp4", "fmt_mp4_480"); check("autre qualité : un autre fichier", files(d) == ["Live (2).mp4", "Live (3).mp4", "Live.mp4"], files(d))

d = folder("fichiers a moi"); text(os.path.join(d, "Live.jpg")); text(os.path.join(d, "Live.mp3")); text(os.path.join(d, "Live.mp4"))
r = [get(B + "a/Live.mp4", "fmt_mp3_320"), get(B + "a/Live.mp4")]
check("les fichiers de l'utilisateur restent intacts", r == ["done"] * 2 and [read(os.path.join(d, "Live" + x)) for x in (".jpg", ".mp3", ".mp4")] == ["à moi"] * 3
      and files(d) == ["Live (2).mp3", "Live (2).mp4", "Live.jpg", "Live.mp3", "Live.mp4"], files(d))

ff("-f", "lavfi", "-i", "color=blue:s=320x180:d=1", "-frames:v", "1", os.path.join(SITE, "p.jpg"))
with open(os.path.join(SITE, "page.html"), "w") as f: f.write(f'<html><head><title>Page</title></head><body><video poster="{B}p.jpg" src="{B}a/Live.mp4"></video></body></html>')
d = folder("pochette"); r = [get(B + "page.html", "fmt_mp3_320"), get(B + "page.html", "fmt_m4a")]; seen = files(d); stem = os.path.splitext(seen[0])[0] if seen else "?"
check("pochette dans le MP3 et le M4A, rien ne traîne", r == ["done"] * 2 and seen == [stem + ".m4a", stem + ".mp3"] and all("attached pic" in "".join(streams(os.path.join(d, f))) for f in seen), (r, seen))
for k in (".jpg", ".png", ".webp"):
    d = folder("pochette" + k); text(os.path.join(d, stem + k)); r = [get(B + "page.html", "fmt_mp3_320"), get(B + "page.html", "fmt_m4a")]
    check(f"l'image {k} du même nom reste", r == ["done"] * 2 and files(d) == sorted([stem + k, stem + ".m4a", stem + ".mp3"]) and read(os.path.join(d, stem + k)) == "à moi"
          and all("attached pic" in "".join(streams(os.path.join(d, stem + x))) for x in (".mp3", ".m4a")), (r, files(d)))

d = folder("ancien"); shutil.copy(os.path.join(SITE, "a", "Live.mp4"), d)
e._history_add("Live", B + "a/Live.mp4", "🎬 MP4 — 720p", d); get(B + "a/Live.mp4", "fmt_mp4_720")
check("historique d'avant 2.6.4 : reconnu, pas de copie", files(d) == ["Live.mp4"], files(d))

for name in ("100% Hits", "50%% x", "%(title)s y"):
    d = folder(name); check(f"dossier « {name} »", get(B + "a/Live.mp4") == "done" and files(d) == ["Live.mp4"], files(d))
d = folder("longs")
for t in ("a" * 240, "日本" * 60, "😀" * 60): check(f"titre de {len(t)} caractères", get(B + "tout/" + urllib.parse.quote(t) + ".mp4") == "done")
check("trois fichiers", len(files(d)) == 3, files(d))

d = folder("extrait")
check("extrait après la fin : refusé, sans fichier vide", get(B + "a/Live.mp4", clip_start="0:30", clip_end="0:40") == "error" and files(d) == [], files(d))
r = [get(B + "a/Live.mp4", k, clip_start="0", clip_end="1") for k in ("fmt_mp4_best", "fmt_mp3_320", "fmt_wav", "fmt_m4a")]
check("extrait dans quatre formats", r == ["done"] * 4 and len(files(d)) == 4, (r, files(d)))
e._info_cache[utils.cache_key("https://ex.com/v")] = {"title": "v", "duration": 60}
check("durée connue : refusé tout de suite", e.add("https://ex.com/v", "1:00", "1:10", start=False)["code"] == "clip_invalid")

# ── Sous-titres : ceux de la langue choisie, et la vidéo arrive même s'ils sont refusés ──
def with_subs(name, *codes, dead=()):
    tracks = "".join(f'<track kind="subtitles" src="{B}{"rien" if c in dead else "st"}/{c}.vtt" srclang="{c}">' for c in codes)
    with open(os.path.join(SITE, name + ".html"), "w") as f: f.write(f'<html><head><title>{name}</title></head><body><video src="{B}a/Live.mp4">{tracks}</video></body></html>')
    return B + name + ".html"
os.makedirs(os.path.join(SITE, "st"))
for c in ("fr", "en-US", "en-GB", "pt", "pt-BR", "zh-Hant", "zh-Hans", "ger", "es-419"): text(os.path.join(SITE, "st", c + ".vtt"), f"WEBVTT\n\n00:00.000 --> 00:01.000\n{c}\n")
every = with_subs("Film", "fr", "en-US", "en-GB", "pt", "pt-BR", "zh-Hant", "zh-Hans", "ger", "es-419")
subs = lambda d: [".".join(f.split(".")[-2:]) for f in files(d) if f.endswith(".vtt")]
d = folder("sous-titres aucun"); get(every); check("sans le demander : pas de sous-titres", subs(d) == [], files(d))
e.set_option("subtitle_mode", "all"); d = folder("sous-titres app"); get(every); check("au départ : la langue de l'app", e.settings()["subtitle_lang"] == "FR" and subs(d) == ["fr.vtt"], files(d))
for code, want in (("EN", "en-US"), ("PT", "pt-BR"), ("ZH", "zh-Hans"), ("DE", "ger"), ("ES", "es-419")):
    e.set_option("subtitle_lang", code); d = folder("sous-titres " + code); r = get(every)
    check(f"sous-titres {code} : le bon fichier, un seul", r == "done" and subs(d) == [want + ".vtt"] and want in read(os.path.join(d, next((f for f in files(d) if f.endswith(".vtt")), ""))), files(d))
e.set_option("subtitle_lang", "JA"); d = folder("sous-titres absents"); e._log_lines.clear(); r = get(every)
check("langue absente : la vidéo arrive, et c'est dit", r == "done" and len(files(d)) == 1 and e.t("log_subs_no") in e._log_lines, (r, files(d), list(e._log_lines)))
e.set_option("subtitle_lang", "FR"); d = folder("sous-titres refuses"); e._log_lines.clear(); r = get(with_subs("Refus", "fr", dead=("fr",)))
check("sous-titres refusés : la vidéo arrive, et c'est dit", r == "done" and len(files(d)) == 1 and e.t("log_subs_no") in e._log_lines, (r, files(d), list(e._log_lines)))
with open(os.path.join(SITE, "liste.xml"), "w") as f:
    f.write('<rss version="2.0"><channel><title>Liste</title>' + "".join(f"<item><title>{u}</title><link>{u}</link></item>" for u in (B + "Refus.html", every)) + "</channel></rss>")
d = folder("sous-titres liste"); e.preview(B + "liste.xml"); r = get(B + "liste.xml")
check("dans une liste non plus, aucune vidéo sautée", r == "done" and len([f for f in files(d) if f.endswith(".mp4")]) == 2 and subs(d) == ["fr.vtt"], (r, files(d)))
e.set_option("subtitle_lang", "xx"); check("langue inconnue refusée", e.settings()["subtitle_lang"] == "FR")
e.set_option("subtitle_mode", "none")

with open(os.path.join(SITE, "flux.xml"), "w") as f:
    f.write('<rss version="2.0"><channel><title>Flux</title>' + "".join(f'<item><title>{t}</title><link>{B}tout/{t}.mp4</link><enclosure url="{B}{p}/{t}.mp4" type="video/mp4"/></item>'
            for p, t in (("tout", "Un"), ("rien", "Mort"), ("tout", "Deux"))).replace(f"{B}tout/Mort.mp4", f"{B}rien/Mort.mp4") + "</channel></rss>")
d = folder("flux"); e.preview(B + "flux.xml")
check("page avec une vidéo morte : les autres arrivent", get(B + "flux.xml") == "done" and files(d) == ["Deux.mp4", "Un.mp4"], files(d))

# Pause entre la réception et la conversion : le son déjà reçu est repris, pas laissé de côté
d = folder("pause"); real = e._set_status
def stop_once(text_, kind="work"):
    real(text_, kind)
    if text_ == e.t("w_audio"): e._set_status = real; e.pause()
e._set_status = stop_once; r = get(B + "a/Live.mp4", "fmt_mp3_320"); it = e._queue[-1]
e._set_status = real; e.queue_retry(it["id"]); wait()
check("pause pendant la conversion, puis reprise", r == "paused" and it["status"] == "done" and files(d) == ["Live.mp3"], (r, it["status"], files(d)))

# Annulé puis retiré : aucun morceau ne traîne. En pause : tout est gardé pour la reprise
def start_slow(name, key):
    e.set_format(key); e.add(B + "lent/" + name); t = time.monotonic()
    while not e._progress.get("done") and time.monotonic() - t < 20: time.sleep(.02)
    return e._queue[-1]
d = folder("morceaux"); text(os.path.join(d, "Lent.jpg")); text(os.path.join(d, "Autre.mp4.part"))
it = start_slow("Lent.mp4", "fmt_mp4_best"); e.pause(); wait(); mid = files(d); e.queue_clear_finished()
check("en pause : le morceau reste", it["status"] == "paused" and mid == ["Autre.mp4.part", "Lent.jpg", "Lent.mp4.part"] == files(d), files(d))
e.queue_remove(it["id"]); check("retiré : le morceau part, pas les fichiers voisins", files(d) == ["Autre.mp4.part", "Lent.jpg"], files(d))
it = start_slow("Lent.mp4", "fmt_mp3_320"); e.cancel(); wait(); mid = files(d); e.queue_clear_finished()
check("son annulé : pareil", it["status"] == "cancelled" and len(mid) == 3 and files(d) == ["Autre.mp4.part", "Lent.jpg"], (mid, files(d)))
real = e._finish_ok
def late(*a): real(*a); e.cancel()
e._finish_ok = late; r = get(B + "a/Live.mp4"); e._finish_ok = real
check("« Annuler » juste après la fin : terminé", r == "done" and e._result["files"] == 1, (r, e._result))
item = {"id": -1, "url": "https://ex.com/liste", "status": "cancelled", "tracks": [({}, os.path.join(d, "Lent.mp3"))], "raw": [os.path.join(d, "Lent")], "temp": set()}
e._sweep([item]); check("titre déjà arrivé : son image n'est pas touchée", "Lent.jpg" in files(d))

# ── Deezer et Spotify ──
d = folder("deezer"); row = lambda t, i: ("Artiste", t, "", 2, "", str(i))
deezer.fetch_tracks = lambda url, on=None: ([row("Un", 1), row("Un", 2), row("Deux", 3)], "100% Liste")
deezer.find_on_youtube = lambda a, t, *x: (B + ("tout/x.mp4" if t == "Un" else "b/Live.mp4"), "test")
os.makedirs(os.path.join(d, "100% Liste")); text(os.path.join(d, "100% Liste", "Artiste - Deux.mp4"))
r = get("https://www.deezer.com/playlist/1", "fmt_mp3_320"); L = os.path.join(d, "100% Liste")
check("Deezer : titre en double, vidéo du même nom gardée", r == "done" and files(L) == ["Artiste - Deux.mp3", "Artiste - Deux.mp4", "Artiste - Un.mp3"] and read(os.path.join(L, "Artiste - Deux.mp4")) == "à moi", files(L))
pages = [{"data": [{"title": str(i)} for i in range(100)], "total": 150, "next": "x"}, None]
api, deezer.public_api = deezer.public_api, lambda path: pages.pop(0) if "/tracks" in path else {"title": "L"}
keep, deezer.fetch_tracks = deezer.fetch_tracks, _fetch; folder("deezer coupé"); r = get("https://www.deezer.com/playlist/3", "fmt_mp3_320"); deezer.public_api, deezer.fetch_tracks = api, keep
check("Deezer coupé au milieu d'une playlist : dit, pas « terminé »", r == "error" and not pages, (r, pages))
find = _find; answers = {}
def fake_search(q, extra=None): return answers["code" if "music.youtube" in q else "texte"]
deezer._search = fake_search; song = lambda i, title, dur=None, ch=None: {"id": i, "url": "https://www.youtube.com/watch?v=" + i, "title": title, "duration": dur, "channel": ch}
answers = {"code": [song("faux", "Autre chose"), song("bon", "Été (Radio Edit)")], "texte": [song("remix", "Artiste - Ete x Onizuka", 180, "copies"), song("copie", "Ete", 181, "copies"), song("vrai", "Artiste - Ete", 186, "Artiste")]}
check("Deezer : le code du morceau, titre vérifié", find("Artiste", "Ete (feat. X)", 180, "FR1") == ("https://www.youtube.com/watch?v=bon", "ISRC"), find("Artiste", "Ete (feat. X)", 180, "FR1"))
answers["code"] = [song("faux", "Autre chose")]; check("code inconnu : la chaîne de l'artiste d'abord", find("Artiste", "Ete", 180, "FR1")[0].endswith("vrai"))
answers["texte"].pop(); check("sinon pas le remix", find("Artiste", "Ete", 180, "")[0].endswith("copie")); check("sauf s'il est demandé", find("Artiste", "Ete x Onizuka", 180, "")[0].endswith("remix"))
answers["texte"] = []; check("rien trouvé", find("Artiste", "Ete", 180, "FR1") == (None, None)); L2 = folder("deezer sans synchro"); e._config["playlist_sync"] = False
deezer.fetch_tracks = lambda url, on=None: ([row("Un", 1)], ""); deezer.find_on_youtube = lambda *x: (B + "tout/x.mp4", "test"); text(os.path.join(L2, "Artiste - Un.mp3"))
r = [get("https://www.deezer.com/track/1", "fmt_mp3_320") for _ in range(2)]; e._config["playlist_sync"] = True
check("Deezer sans synchro : le fichier de l'utilisateur reste", r == ["done"] * 2 and files(L2) == ["Artiste - Un (2).mp3", "Artiste - Un.mp3"] and read(os.path.join(L2, "Artiste - Un.mp3")) == "à moi", (r, files(L2)))
def refuse(*a): raise OSError("Sign in to confirm you're not a bot. Use --cookies-from-browser or --cookies")
deezer.find_on_youtube = refuse; folder("deezer refus"); get("https://www.deezer.com/playlist/2", "fmt_mp3_320")
check("Deezer refusé par YouTube : le bon conseil", e._queue[-1]["error"]["hint"] == e.t("hint_cookies"), e._queue[-1].get("error"))

class Out:
    def __init__(self, lines): self.stdout = iter(l + "\n" for l in lines); self.returncode = 0; self.pid = 0
    def poll(self): return 0
    def wait(self, timeout=None): return 0
    def kill(self): pass
fake = lambda lines: type("P", (), {**vars(subprocess), "run": staticmethod(lambda *a, **k: None), "Popen": staticmethod(lambda *a, **k: Out(lines))})
folder("spotify"); e._save_config(spotify_client_id="x"); keep = worker_spotdl.subprocess
from types import SimpleNamespace as NS
def computer(system, chip, tool=None):
    worker_spotdl.sys, worker_spotdl.platform, worker_spotdl.shutil = NS(platform=system), NS(machine=lambda: chip), NS(which=lambda name: tool)
    e._save_config(spotify_client_id=""); r = e.add("https://open.spotify.com/track/9"); e._save_config(spotify_client_id="x"); return r["code"], r["text"]
real = worker_spotdl.sys, getattr(worker_spotdl, "platform", None), getattr(worker_spotdl, "shutil", None)
intel = "sp_intel", "Les liens Spotify ne marchent pas sur un Mac avec un processeur Intel."; key = "spot_no_key", e.t("spot_no_key")
r = computer("darwin", "x86_64"); check("Spotify sur Mac Intel : la vraie raison, sans demander de clé", r == intel, r)
r = [computer("darwin", "arm64"), computer("win32", "AMD64"), computer("linux", "x86_64"), computer("darwin", "x86_64", "/usr/local/bin/spotdl")]
check("Spotify ailleurs : rien ne change", r == [key] * 4, r); worker_spotdl.sys, worker_spotdl.platform, worker_spotdl.shutil = real
e._no_spotdl = lambda: False      # la suite simule spotDL, même sur un Mac Intel
worker_spotdl.subprocess = fake(["Found 1 songs", "LookupError: No results found"]); r = get("https://open.spotify.com/track/1")
check("Spotify : rien d'arrivé n'est pas un succès", r == "error" and e._queue[-1]["error"]["text"] == e.t("sp_failed"), r)
worker_spotdl.subprocess = fake(["Found 1 songs", "Skipping X - Y (file already exists)"])
check("Spotify : déjà là n'est pas un échec", get("https://open.spotify.com/track/2") == "done")
runs = [["Found 2 songs", 'Downloaded "A - B": https://x', "AudioProviderError: YT-DLP download error - https://y"], ["Found 2 songs", "Skipping A - B (file already exists)", 'Downloaded "C - D": https://y']]
class Turns:                                    # spotDL lancé plusieurs fois de suite, une réponse par lancement
    def __getattr__(self, name): return getattr(keep, name)
    def Popen(self, *a, **k): return fake(runs.pop(0)).Popen(*a, **k)
worker_spotdl.subprocess = Turns(); r = get("https://open.spotify.com/album/3"); names = [h["title"] for h in e._history_copy()]
check("Spotify : refus de YouTube, relancé et complet", r == "done" and not runs and "A - B" in names and "C - D" in names, (r, runs, names[:3]))
no = ["Found 1 songs", "Skipping A - B (file already exists)", "AudioProviderError: YT-DLP download error - https://y"]; worker_spotdl._TRIES = 2; runs[:] = [no, no]
check("Spotify : refusé à chaque fois, dit et pas « déjà là »", get("https://open.spotify.com/album/4") == "error" and not runs, runs); worker_spotdl._TRIES = 5
A = folder("spotify annulé"); TMP = os.path.join(SANDBOX, "spotdl"); os.makedirs(TMP); worker_spotdl._TEMP = (TMP,)
def mp3(name, *tags): ff("-f", "lavfi", "-i", "sine=300:d=1", *tags, os.path.join(A, name))
mp3("Moi - Avant.mp3"); text(os.path.join(TMP, "ancien.webm")); os.utime(os.path.join(TMP, "ancien.webm"), (1, 1))
def cut():                                      # un titre fini, un coupé en route, un tout juste commencé, puis « Annuler »
    yield "Found 3 songs\n"
    mp3("A - Fini.mp3", "-metadata", "title=Fini"); mp3("B - Coupé.mp3"); open(os.path.join(A, "C - Vide.mp3"), "w").close(); text(os.path.join(A, "D - à moi.mp3")); text(os.path.join(TMP, "abc.webm"))
    e.cancel(); yield "x\n"
class Cut(Out):
    def __init__(self): super().__init__([]); self.stdout = cut()
worker_spotdl.subprocess = type("P", (), {**vars(subprocess), "run": staticmethod(lambda *a, **k: None), "Popen": staticmethod(lambda *a, **k: Cut())}); r = get("https://open.spotify.com/album/5")
check("Spotify annulé : les titres coupés partent, les autres restent", r == "cancelled" and files(A) == ["A - Fini.mp3", "D - à moi.mp3", "Moi - Avant.mp3"], (r, files(A)))
check("et ses restes de travail aussi", files(TMP) == ["ancien.webm"], files(TMP)); worker_spotdl.subprocess = keep

# ── Deux fois le même titre, ou deux formats de la même vidéo ──
film("meme1/v.mp4", 180, 300); film("meme2/v.mp4", 240, 900); D2 = folder("même titre"); e.set_format("fmt_mp4_best")
def paused(url, name):
    q, _ = e._make_item(url, "fmt_mp4_best", None); part = os.path.join(D2, name); text(part); q.update(status="paused", temp={part}); e._queue.append(q); return q, part
for name in ("v.mp4.part", "v.f140.m4a.part"):
    q, part = paused(B + "meme1/v.mp4", name); r = get(B + "meme2/v.mp4", "fmt_mp4_best"); r2 = get(B + "meme2/v.mp4", "fmt_mp3_320")
    check(f"même titre qu'une vidéo en pause ({name}) : chacun ses morceaux", (r, r2) == ("done", "done") and read(part) == "à moi" and "v (2).mp4" in files(D2) and "v.mp4" not in files(D2) and "v.mp3" in files(D2), (r, r2, files(D2)))
    e._queue_save(); back = [s["temp"] for s in load_json(QUEUE_FILE, []) if s["paused"]]; check("et la file s'en souvient", back == [[part]], back)
    e.queue_remove(q["id"]); check("retirée de la file : son morceau part", not os.path.exists(part)); shutil.rmtree(D2); os.makedirs(D2)
n = len(e._queue); added = [e._queue_add([B + "meme1/v.mp4"], fmt_key=k) for k in ("fmt_mp3_320", "fmt_mp4_720", "fmt_mp3_320")]
check("la même vidéo dans un autre format n'est pas un doublon", added == [(1, None), (1, None), (0, "queue_dup")], added); del e._queue[n:]

# ── Convertir ──
src = os.path.join(SANDBOX, "src"); os.makedirs(src); C = os.path.join(SANDBOX, "conv")
def convert(paths, fmt, where=C):
    e.conv_clear(); e._conv_folder = where; e.conv_add(paths); e.conv_set_format(fmt); r = e.conv_start(); t = time.monotonic()
    while e._conv_running and time.monotonic() - t < 60: time.sleep(.03)
    return [f["status"] for f in e._conv_files] if r["ok"] else r["code"]
v = os.path.join(SITE, "a", "Live.mp4"); pic = os.path.join(src, "c.jpg"); song = os.path.join(src, "chanson.mp3")
ff("-f", "lavfi", "-i", "color=red:s=300x300:d=1", "-frames:v", "1", pic)
ff("-i", v, "-i", pic, "-map", "0:a", "-map", "1", "-c:a", "libmp3lame", "-disposition:v:0", "attached_pic", song)
for fmt in ("MP3", "MP4", "WAV", "M4A", "AVI", "MKV", "WEBM", "OGG", "FLAC"):
    r = convert([song], fmt); p = os.path.join(C, ("chanson" if fmt != "MP3" else "chanson") + "." + fmt.lower()); s = streams(p) if os.path.exists(p) else []
    check(f"MP3 avec pochette vers {fmt}", r == ["done"] and any("Audio" in x for x in s) and all("attached pic" in x for x in s if "Video" in x), (r, s))
check("la pochette suit dans le M4A", len(streams(os.path.join(C, "chanson.m4a"))) == 2)
odd = os.path.join(src, "impair.webm"); ff("-f", "lavfi", "-i", "testsrc=s=321x181:d=1", "-f", "lavfi", "-i", "sine=d=1", "-c:v", "libvpx-vp9", "-pix_fmt", "yuv420p", odd)
check("taille impaire vers MP4 et MKV", convert([odd], "MP4") + convert([odd], "MKV") == ["done"] * 2 and "yuv420p" in streams(os.path.join(C, "impair.mp4"))[0])
check("vidéo vers M4A et OGG : le son seul", convert([v], "M4A") + convert([v], "OGG") == ["done"] * 2 and [len(streams(os.path.join(C, "Live" + x))) for x in (".m4a", ".ogg")] == [1, 1])
text(os.path.join(C, "Live.mp3")); r = convert([v], "MP3")
check("convertir n'écrase pas un fichier déjà là", r == ["done"] and read(os.path.join(C, "Live.mp3")) == "à moi" and os.path.exists(os.path.join(C, "Live (2).mp3")), files(C))
blocked = os.path.join(SANDBOX, "un fichier"); text(blocked)
check("dossier d'arrivée impossible : dit, et pas bloqué", convert([v], "MP3", os.path.join(blocked, "x")) == "folder" and not e._conv_running)

# ── Divers ──
check("site : bbc.co.uk n'est pas « Co »", [utils.extract_domain(u) for u in ("https://www.bbc.co.uk/x", "https://tv.globo.com/x", "https://t.co/x")] == ["Bbc", "Globo", "T"], utils.extract_domain("https://www.bbc.co.uk/x"))
check("t=123 : un moment sur YouTube, une page ailleurs", utils.cache_key("https://youtu.be/abcdefghijk?t=9") == utils.cache_key("https://youtu.be/abcdefghijk") and utils.cache_key("https://forum.fr/v?t=1") != utils.cache_key("https://forum.fr/v?t=2"))
home = os.path.expanduser("~"); r = logs._redact("\n".join(["a " + home + "/x", "b " + repr(home), "c " + home.replace(os.sep, "/").upper()]))
check("rapport : le nom du compte n'y est sous aucune forme", os.path.basename(home).lower() not in r.lower(), r)
e._info_cache[utils.cache_key("https://ex.com/abime")] = {"title": "x", "langs": [], "film": {"w": 1}, "thumb_path": "a\0b"}
check("aperçu gardé abîmé : la fiche s'ouvre", e.preview("https://ex.com/abime")["found"])
lrc = os.path.join(SANDBOX, "paroles.mp3"); text(lrc); text(os.path.join(SANDBOX, "paroles.lrc")); lyrics.fetch = lambda *a: ("[00:01.00]x", "x"); _lyrics(lrc, "A", "T")
check("les paroles de l'utilisateur ne sont pas remplacées", read(os.path.join(SANDBOX, "paroles.lrc")) == "à moi")
bot = "ERROR: [youtube] x: Sign in to confirm you’re not a bot. Use --cookies-from-browser or --cookies for the authentication."
check("conseil quand YouTube demande une connexion", e._hint_for_error(bot) == e.t("hint_cookies"))
check("conseil quand la connexion est illisible", e._hint_for_error("ERROR: Could not copy Chrome cookie database.") == e.t("hint_cookie_fail"))
check("noms de dossier", [utils.safe_name(s) for s in ("x" * 79 + " suite", "CON", "a\nb", "fin. .")] == ["x" * 79, "_CON", "a b", "fin"])
for i in range(400): e._set_progress(value=i / 400); e.emit("log", str(i)) if i % 100 == 0 else None
kinds = [k for _, k, _ in e._events]; check("un seul état gardé par genre", kinds.count("progress") == 1 and kinds.count("queue") == 1, len(kinds))
ev = e.events(0, 1); check("la page reçoit bien le dernier", [x["data"]["value"] for x in ev["events"] if x["type"] == "progress"] == [399 / 400])
save_json(HISTORY_FILE, [{"title": "coupé \ud83d"}]); check("titre coupé au milieu d'un émoji", load_json(HISTORY_FILE, None) == [{"title": "coupé ?"}])
e._remember("https://ex.com/z", {"title": "t"}, "http://127.0.0.1:1/a b.jpg"); check("adresse de miniature mal écrite", e._cached_info("https://ex.com/z")["title"] == "t")

# ── Mise à jour de l'application ──
box = os.path.join(SANDBOX, "temp"); os.makedirs(box); app_update.tempfile = type("T", (), {"gettempdir": staticmethod(lambda: box)})
text(os.path.join(box, "MediaGrabber_Setup_v2.0.exe")); text(os.path.join(box, "autre.exe")); text(os.path.join(SITE, "setup.exe"), "programme")
new = {"asset_name": "MediaGrabber_Setup_v9.exe", "asset_url": B + "setup.exe", "asset_size": 9, "sha256": hashlib.sha256(b"programme").hexdigest()}
app_update.download_installer(new); check("mise à jour : l'ancien installateur part, rien d'autre", files(box) == ["MediaGrabber_Setup_v9.exe", "autre.exe"], files(box))
try: app_update.download_installer({**new, "sha256": "0" * 64}); r = "acceptée"
except ValueError: r = "refusée"
check("mise à jour abîmée : refusée et effacée", r == "refusée" and files(box) == ["autre.exe"], (r, files(box)))

e.close(); srv.shutdown(); shutil.rmtree(SANDBOX, ignore_errors=True)
print(f"\n{bad} échec(s)"); sys.exit(1 if bad else 0)
