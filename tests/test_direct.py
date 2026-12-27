"""Pause et reprise, directs, langue du son : le vrai yt-dlp et le vrai ffmpeg, sur un petit site local. Sans internet."""
import atexit, hashlib, os, re, subprocess, sys, tempfile, threading, time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
SANDBOX = tempfile.mkdtemp(prefix="mg_direct_")
os.environ["APPDATA"] = os.environ["LOCALAPPDATA"] = os.environ["MEDIAGRABBER_HOME"] = SANDBOX
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT); os.chdir(PROJECT)

from mediagrabber_app import paths
from mediagrabber_app.logs import setup_logging; setup_logging()
from mediagrabber_app.engine import core, explore, ytdlp_tools as tools
from mediagrabber_app.i18n import FORMATS_DATA

fails, running = [], []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  ({extra})" if extra != "" and not cond else ""), flush=True)
    if not cond: fails.append(name)
def stop():
    for p in running: p.kill()
def late(): print("FAIL délai", flush=True); stop(); os._exit(2)
threading.Timer(100, late).start(); atexit.register(stop)
def until(f, sec=20):
    end = time.monotonic() + sec
    while time.monotonic() < end:
        if f(): return True
        time.sleep(.05)
    return False

WEB, OUT = os.path.join(SANDBOX, "site"), os.path.join(SANDBOX, "recu"); os.makedirs(WEB + "/live"); os.makedirs(OUT)
FF = [paths.FFMPEG_EXE, "-v", "error", "-y", "-nostdin"]
subprocess.run([*FF, "-f", "lavfi", "-i", "testsrc2=s=640x360:r=25:d=20", "-f", "lavfi", "-i", "sine=440:d=20", "-c:v", "libx264", "-preset", "ultrafast",
                "-b:v", "2500k", "-c:a", "aac", WEB + "/film.mp4"], check=True)
FILM = open(WEB + "/film.mp4", "rb").read(); asked = []

class Site(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=WEB, **k)
    def log_message(self, *a): pass
    def do_GET(self):
        if not self.path.startswith("/film"): return super().do_GET()
        r = re.match(r"bytes=(\d+)-", self.headers.get("Range") or ""); a = int(r[1]) if r else 0; asked.append(a)
        self.send_response(206 if r else 200); self.send_header("Content-Type", "video/mp4"); self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(len(FILM) - a))
        if r: self.send_header("Content-Range", f"bytes {a}-{len(FILM) - 1}/{len(FILM)}")
        self.end_headers()
        try:
            for i in range(a, len(FILM), 65536): self.wfile.write(FILM[i:i + 65536]); time.sleep(.03)
        except OSError: pass
site = ThreadingHTTPServer(("127.0.0.1", 0), Site); site.daemon_threads = True
threading.Thread(target=site.serve_forever, daemon=True).start(); URL = f"http://127.0.0.1:{site.server_address[1]}"
running.append(subprocess.Popen([*FF, "-re", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=25", "-f", "lavfi", "-i", "sine=440", "-c:v", "libx264", "-preset", "ultrafast",
                                 "-g", "25", "-c:a", "aac", "-f", "hls", "-hls_time", "1", "-hls_list_size", "5", "-hls_flags", "delete_segments", WEB + "/live/direct.m3u8"]))

def engine(fmt="fmt_mp4_best"):
    e = core.Engine(); e._out_folder = OUT; e._fill_titles = lambda urls: None; e.set_format(fmt); return e
def info(path): return subprocess.run([paths.FFMPEG_EXE, "-hide_banner", "-i", path], capture_output=True, text=True, stdin=subprocess.DEVNULL).stderr
here = lambda ext: [f for f in os.listdir(OUT) if f.endswith(ext)]

# ── Pause et reprise ────────────────────────────────────────────────────────
e = engine(); e.add(URL + "/film.mp4", "", "", True)
check("le téléchargement avance", until(lambda: (e._progress.get("value") or 0) > .3), e._progress)
check("pause", e.pause() and until(lambda: not e._is_downloading, 5)); q = e._queue[0]; pub = e._queue_item_public(q)
check("élément en pause, à sa place", q["status"] == "paused" and .2 < pub["at"] < 1 and e._result["paused"] == 1 and not e._result["bad"], (q["status"], pub["at"], e._result))
check("ce qui est reçu est gardé", len(here(".part")) == 1 and os.path.getsize(os.path.join(OUT, here(".part")[0])) > len(FILM) * .2)
e.queue_clear_finished(); check("retirer les terminés garde la pause", len(e._queue) == 1); check("lien en pause : pas de doublon", not e.add(URL + "/film.mp4", start=False)["ok"])
check("rien à mettre en pause", e.pause() is False)
e2 = engine(); check("app fermée puis rouverte : toujours en pause", [x["status"] for x in e2._queue] == ["paused"])
n = len(asked); e2.queue_retry(e2._queue[0]["id"]); until(lambda: not e2._is_downloading, 25)
check("reprise là où c'était", max(asked[n:]) > len(FILM) * .2, asked); got = here(".mp4")
check("fichier identique à l'original", len(got) == 1 and hashlib.md5(open(os.path.join(OUT, got[0]), "rb").read()).digest() == hashlib.md5(FILM).digest(), os.listdir(OUT))
x, _ = e2._make_item(URL + "/film.mp4", "fmt_mp4_720", (1.0, 2.0)); x["status"] = "running"; e2._queue.append(x)
check("un extrait ne se met pas en pause", e2.pause() is False and not e2._queue_item_public(x)["pause"]); e2._queue.clear()

# Playlist : les titres reçus avant la pause ne sont pas repris, et gardent leurs paroles
known = {"id": "a", "extractor_key": "Youtube", "artist": "A", "track": "T"}; words = []
real = tools.yt_dlp.YoutubeDL
class FakeYdl:
    def __init__(s, o): s.o = s.params = o; s.cookiejar = []
    def prepare_filename(s, v): return os.path.join(OUT, v["id"] + ".webm")
    def __enter__(s): return s
    def __exit__(s, *a): pass
    def dl(s, *a, **k): pass
    def add_post_processor(s, *a, **k): pass
    def extract_info(s, url, download=True):
        for i in "ab":
            v = {**known, "id": i}
            if s.o["match_filter"](v, incomplete=False): seen.append("-" + i); continue
            seen.append(i); s.o["post_hooks"][0](os.path.join(OUT, i + ".mp3"))
            if pausing[0]: pausing[0] = False; e2.pause(); s.o["progress_hooks"][0]({"status": "downloading"})
        return {"title": "P", "entries": []}
from mediagrabber_app import lyrics
real_words, lyrics.add_to_file = lyrics.add_to_file, lambda f, *a: words.append(os.path.basename(f))
tools.yt_dlp.YoutubeDL = FakeYdl; seen, pausing = [], [True]; e2.set_format("fmt_mp3_320"); e2._config["playlist_sync"] = False
e2.add(URL + "/playlist?x=1", items=[1, 2]); until(lambda: not e2._is_downloading, 5); e2.queue_retry(e2._queue[-1]["id"]); until(lambda: not e2._is_downloading, 5)
check("playlist reprise au bon titre", seen == ["a", "-a", "b"], seen); check("paroles pour toutes les pistes", words == ["a.mp3", "b.mp3"], words)
tools.yt_dlp.YoutubeDL = real; lyrics.add_to_file = real_words; e2._queue.clear()

# ── Langue du son ───────────────────────────────────────────────────────────
f = lambda i, **k: {"format_id": i, "ext": "mp4", "protocol": "https", "vcodec": "none", "acodec": "none", "url": "u", "quality": 1, "preference": None, **k}
FMTS = [f("fr", acodec="aac", language="fr-FR", language_preference=-1), f("de", acodec="aac", language="de", language_preference=-1), f("en", acodec="aac", language="en", language_preference=10),
        f("18", vcodec="h264", acodec="aac", height=360, language="en"), f("v480", vcodec="h264", height=480), f("v1080", vcodec="h264", height=1080)]
check("langues, l'originale en premier", explore.langs_of({"formats": FMTS})[0] == "en" and set(explore.langs_of({"formats": FMTS})) == {"en", "fr-FR", "de"}, explore.langs_of({"formats": FMTS}))
check("une seule langue : rien à choisir", explore.langs_of({"formats": FMTS[2:4]}) == [] and explore.langs_of({"formats": []}) == [])
def pick(key, lang, fmts=FMTS, clip=False):
    sel = tools._clip_stream(FORMATS_DATA[key], lang)[0] if clip else tools.in_language(FORMATS_DATA[key], lang)
    with real({"quiet": True}) as y:
        return next(iter(y.build_format_selector(sel)({"formats": fmts, "has_merged_format": True, "incomplete_formats": False})))["format_id"]
check("vidéo dans la langue choisie", pick("fmt_mp4_720", "fr-FR") == "v480+fr" and pick("fmt_mp4_best", "de") == "v1080+de", (pick("fmt_mp4_720", "fr-FR"), pick("fmt_mp4_best", "de")))
check("son seul dans la langue choisie", pick("fmt_mp3_320", "fr-FR") == "fr" and pick("fmt_m4a", "de") == "de")
check("langue absente : son habituel", pick("fmt_mp4_best", "ja").startswith("v1080+") and pick("fmt_mp3_320", "ja") in ("fr", "de", "en"))
hls = [{**x, "format_id": "h" + x["format_id"], "protocol": "m3u8_native"} for x in FMTS if x["format_id"] != "18"]
check("extrait dans la langue choisie", pick("fmt_mp4_720", "fr-FR", FMTS + hls, True) == "hv1080+hfr" and pick("fmt_mp3_320", "de", FMTS + hls, True) == "hde", pick("fmt_mp4_720", "fr-FR", FMTS + hls, True))
r1, r2 = e2.add(URL + "/a", start=False, lang="fr-FR"), e2.add(URL + "/a", start=False); r3 = e2.add(URL + "/a", start=False, lang="fr-FR")
check("deux langues d'une vidéo : deux éléments", r1["ok"] and r2["ok"] and not r3["ok"] and [q["lang"] for q in e2._queue] == ["fr-FR", None])
e2.add(URL + "/b", start=False, lang="fr]+x/["); check("code de langue louche ignoré", e2._queue[-1]["lang"] is None)
check("langue gardée avec la file", [q["lang"] for q in engine()._queue] == ["fr-FR", None, None]); e2._queue.clear()
e2._out_folder = OUT; e2.set_format("fmt_mp4_best"); e2.add(URL + "/film.mp4", lang="fr"); until(lambda: not e2._is_downloading, 25)
check("la langue est dans le nom du fichier", "film [fr].mp4" in os.listdir(OUT), os.listdir(OUT)); check("langue absente : c'est dit", e2.t("log_lang_no") in e2._log_lines)

# ── Directs ─────────────────────────────────────────────────────────────────
LIVE = URL + "/live/direct.m3u8"; until(lambda: os.path.exists(WEB + "/live/direct.m3u8"))
recording = lambda sec: until(lambda: e2._progress.get("live") and e2._progress["elapsed"] > sec and e2._progress["done"] > 50000)
pv = e2.preview(LIVE); check("reconnu comme un direct", pv["live"] and pv["found"] and not pv["clip"] and not pv["formats"], pv)
check("rien à arrêter", e2.live_stop() is False)
e2.add(LIVE); check("enregistrement en cours, taille et durée connues", recording(3), e2._progress); check("un direct ne se met pas en pause", not e2.pause())
check("arrêter et garder", e2.live_stop() and until(lambda: not e2._is_downloading, 20) and e2._queue[-1]["status"] == "done", e2._queue[-1]["status"])
v = e2._last_dl_files; i = info(v[0]) if v else ""
check("vidéo normale, image et son", len(v) == 1 and "Video: h264" in i and "Audio: aac" in i and "mov,mp4" in i and v[0].endswith(".mp4"), i[-300:])
e2.set_format("fmt_mp3_320"); e2.add(LIVE + "?a"); recording(2); e2.live_stop(); until(lambda: not e2._is_downloading, 20)
check("direct en MP3, même minute", len(e2._last_dl_files) == 1 and e2._last_dl_files[0].endswith(".mp3"), e2._last_dl_files)
e2.add(LIVE + "?c"); recording(2); e2.cancel(); check("annuler un direct", until(lambda: not e2._is_downloading, 5) and e2._queue[-1]["status"] == "cancelled" and not e2._progress["live"])
e2.set_format("fmt_mp4_best"); e2.add(LIVE + "?b"); recording(2); t0 = time.monotonic(); e2.close(); sec = time.monotonic() - t0
check("fermer pendant un direct : la vidéo reste", sec < 8 and len(here(".ts")) == 1 and "Video: h264" in info(os.path.join(OUT, here(".ts")[0])), (sec, os.listdir(OUT)))

stop(); print(f"\nRESULTAT: {'TOUT OK' if not fails else fails}", flush=True); sys.stdout.flush(); os._exit(bool(fails))
