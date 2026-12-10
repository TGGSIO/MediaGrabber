"""
Vrais téléchargements (réseau) via les workers de l'app, dans des dossiers temporaires.
Vidéo de test : "Me at the zoo" (19 s, la toute première vidéo YouTube).
"""
import json, os, re, subprocess, sys, tempfile, threading, time
SANDBOX = tempfile.mkdtemp(prefix="mg_dl_")
os.environ["APPDATA"] = SANDBOX
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT); os.chdir(PROJECT)

from mediagrabber_app import storage
from mediagrabber_app.logs import setup_logging; setup_logging()
from mediagrabber_app.paths import ONBOARDING_FLAG, HISTORY_FILE, FFMPEG_EXE, NO_WINDOW
storage.save_json(ONBOARDING_FLAG, {"seen": 1})
from mediagrabber_app.ui.app import MediaGrabber
from mediagrabber_app.i18n import FORMATS_DATA

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  ({extra})" if extra and not cond else ""))
    if not cond: fails.append(name)

def duration(path):
    err = subprocess.run([FFMPEG_EXE, "-i", path], capture_output=True, text=True, errors="replace", **NO_WINDOW).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else -1

app = MediaGrabber()
import tkinter.messagebox as mb; mb.showinfo = mb.showerror = mb.showwarning = lambda *a, **k: None
out = os.path.join(SANDBOX, "out"); os.makedirs(out)
app._out_folder = out
ZOO = "https://www.youtube.com/watch?v=jNQXAC9IVRw"

cases = [
    ("mp4", ZOO + "&list=RDjNQXAC9IVRw", "fmt_mp4_480", None),
    ("mp3", ZOO, "fmt_mp3_192", None),
    ("extrait", ZOO, "fmt_mp4_480", (5, 10)),
    ("invalide", "https://www.youtube.com/watch?v=xxxxxxxxxxx", "fmt_mp4_480", None),
]
results = {}
def run_next():
    if not cases:
        app.quit(); return
    name, url, key, clip = cases.pop(0)
    app._begin_dl(); app._last_dl_files = []; app._last_result = "error"
    t0 = time.monotonic()
    th = threading.Thread(target=app._dl_worker, args=(url, app.t(key), FORMATS_DATA[key], clip), daemon=True)
    th.start()
    def wait():
        if th.is_alive() and time.monotonic() - t0 < 240:
            app.after(200, wait); return
        app.update()
        results[name] = (app._lbl_status.cget("text"), list(app._last_dl_files))
        app.after(300, run_next)
    app.after(200, wait)

app.after(100, run_next)
app.mainloop()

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
check("URL invalide = erreur", results["invalide"][0] == app.t("error") and not results["invalide"][1])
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
hist = json.load(open(HISTORY_FILE, encoding="utf-8"))
check("historique : 3 entrées", len(hist) == 3, [(e["title"], e["format"]) for e in hist])
app._on_close()
print()
print("RESULTAT:", "TOUT OK" if not fails else f"{len(fails)} ECHEC(S): {fails}")
sys.exit(1 if fails else 0)
