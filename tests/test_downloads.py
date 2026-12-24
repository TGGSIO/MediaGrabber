"""
Vrais téléchargements (réseau) via les workers de l'app, dans des dossiers temporaires.
Vidéo de test : "Me at the zoo" (19 s, la toute première vidéo YouTube).
"""
import json, os, re, subprocess, sys, tempfile, time
SANDBOX = tempfile.mkdtemp(prefix="mg_dl_")
os.environ["APPDATA"] = SANDBOX
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT); os.chdir(PROJECT)

from mediagrabber_app import storage
from mediagrabber_app.logs import setup_logging; setup_logging()
from mediagrabber_app.paths import ONBOARDING_FLAG, HISTORY_FILE, FFMPEG_EXE, NO_WINDOW
storage.save_json(ONBOARDING_FLAG, {"seen": 1})
from mediagrabber_app.engine import Engine

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  ({extra})" if extra and not cond else ""))
    if not cond: fails.append(name)

def duration(path):
    err = subprocess.run([FFMPEG_EXE, "-i", path], capture_output=True, text=True, errors="replace", **NO_WINDOW).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else -1

app = Engine()
app._fill_titles = lambda urls: None
out = os.path.join(SANDBOX, "out"); os.makedirs(out)
app._out_folder = out
ZOO = "https://www.youtube.com/watch?v=jNQXAC9IVRw"
pv = app.preview(ZOO)
check("aperçu réel", pv["found"] and "zoo" in pv["title"].lower() and pv["duration"] == 19 and pv["thumb"].startswith("data:image"), {k: v for k, v in pv.items() if k != "thumb"})

results, bars = {}, {}
for name, url, key, clip in [
    ("mp4", ZOO + "&list=RDjNQXAC9IVRw", "fmt_mp4_480", ("", "")),
    ("mp3", ZOO, "fmt_mp3_192", ("", "")),
    ("extrait", ZOO, "fmt_mp4_480", ("5", "10")),
    ("invalide", "https://www.youtube.com/watch?v=xxxxxxxxxxx", "fmt_mp4_480", ("", "")),
]:
    app._queue.clear(); app.set_format(key); t0 = time.monotonic(); seen = bars[name] = []
    app.add(url, *clip)
    tries = 1
    while time.monotonic() - t0 < 60:
        seen.append(app._progress["value"]); time.sleep(0.05)
        if app._is_downloading: continue
        if "403" not in str(app._queue[0].get("error")) or tries > 5: break
        tries += 1; seen.clear(); app.queue_retry_all()      # YouTube refuse au hasard certains fichiers directs
    if tries > 1: print(f"  {name} : {tries} essais (refus 403 de YouTube)")
    results[name] = (app._queue[0]["status"], list(app._last_dl_files))
check("la barre ne recule jamais", all(v == sorted(v) for v in ([x for x in b if x is not None] for b in bars.values())), bars)

for name, (status, files) in results.items():
    print(f"  {name:9} statut={status!r:14} fichiers={[os.path.basename(f) for f in files]}")
check("MP4 téléchargé (vidéo seule malgré &list=)", len(results["mp4"][1]) == 1 and results["mp4"][1][0].endswith(".mp4"))
check("MP3 téléchargé", len(results["mp3"][1]) == 1 and results["mp3"][1][0].endswith(".mp3"))
clip_files = results["extrait"][1]
check("extrait créé", len(clip_files) == 1 and "[0.05-0.10]" in clip_files[0], clip_files)
if clip_files:
    d = duration(clip_files[0])
    check("extrait dure ~5 s", 4.0 <= d <= 6.5, d)
check("vidéo complète ~19 s", 18 <= duration(results["mp4"][1][0]) <= 20 if results["mp4"][1] else False)
check("URL invalide = erreur", results["invalide"][0] == "error" and app._queue[0]["error"]["text"] and not results["invalide"][1])
import yt_dlp
from mediagrabber_app.media_info import quality_summary, estimate
with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True}) as y:
    q = quality_summary(y.extract_info(ZOO, download=False), y)
print("  qualités réelles :", [(h, s // 1024) for h, s in q["h"]], "Ko ; audio", q["a"] // 1024, "Ko")
check("qualités réelles détectées", q["h"] and q["h"][0][0] <= 480 and all(s > 0 for _, s in q["h"]))
res, size, wanted = estimate(q, "fmt_mp4_1080")
check("1080p signalé indisponible", wanted == "1080p" and res and size > 0, (res, size, wanted))
if results["mp4"][1]:
    real = os.path.getsize(results["mp4"][1][0])
    est = estimate(q, "fmt_mp4_480")[1]
    print(f"  taille estimée {est // 1024} Ko / réelle {real // 1024} Ko")
    check("estimation de taille fiable (±25 %)", abs(est - real) <= 0.25 * real, (est, real))
found = app.search("me at the zoo jawed")
check("recherche réelle", found["ok"] and any(ZOO == v["url"] for v in found["items"]), found)
pics = app.search_pics(); check("miniatures de la recherche", sum(bool(p) for p in pics.values()) >= len(pics) - 1, len(pics))
BUNNY = "https://www.youtube.com/watch?v=aqz-KE-bpKQ"; film = app.preview(BUNNY)["film"]
check("images le long de la vidéo", film and film["n"] > 100 and app.film_sheet(BUNNY, film["sheets"] - 1).startswith("data:image"), film)
check("vidéo trop courte : pas d'images, sans erreur", pv["film"] is None)
check("déjà téléchargé", (app.preview("https://youtu.be/jNQXAC9IVRw")["had"] or {}).get("folder") == out)
hist = json.load(open(HISTORY_FILE, encoding="utf-8"))
check("historique : 3 entrées", len(hist) == 3, [(e["title"], e["format"]) for e in hist])
app.close()
print()
print("RESULTAT:", "TOUT OK" if not fails else f"{len(fails)} ECHEC(S): {fails}")
sys.stdout.flush(); os._exit(1 if fails else 0)
