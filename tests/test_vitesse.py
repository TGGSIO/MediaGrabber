"""Ce qui rend l'app rapide doit le rester, sans rien changer au résultat (APPDATA redirigé)."""
import os, sys, subprocess, tempfile, threading, time
SANDBOX = tempfile.mkdtemp(prefix="mg_vit_"); os.environ["APPDATA"] = os.environ["LOCALAPPDATA"] = SANDBOX
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, PROJECT); os.chdir(PROJECT)
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  ({extra})" if extra and not cond else ""), flush=True)
    if not cond: fails.append(name)

# ── Ouverture : rien de lourd avant la fenêtre ──────────────────────────────
code = ("import sys, mediagrabber; from mediagrabber_app.engine import Engine, Host; e = Engine(Host()); b = e.boot()\n"
        "print('LOURD', [m for m in ('yt_dlp', 'PIL', 'plyer') if m in sys.modules]); v = b['settings']['versions']\n"
        "from mediagrabber_app import ytdlp_update as u; m = u.load(); print('VERSION', v['engine'] == m.version.__version__ == u.current_version(), v['engine_updated'], b['ffmpeg'])")
r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
check("la fenêtre n'attend ni yt-dlp ni les images", "LOURD []" in r.stdout, r.stdout + r.stderr[-600:])
check("version et ffmpeg connus quand même", "VERSION True False True" in r.stdout, r.stdout)

from mediagrabber_app import paths, storage, utils
from mediagrabber_app.engine import Engine, Host
e = Engine(Host()); e._fill_titles = lambda urls: None
e._warm_up(); check("moteur préparé en arrière-plan", "mediagrabber_app.engine.ytdlp_tools" in sys.modules)
loads = []
ts = [threading.Thread(target=lambda: loads.append(__import__("mediagrabber_app.ytdlp_update", fromlist=["x"]).load())) for _ in range(8)]
[t.start() for t in ts]; [t.join() for t in ts]; check("chargé une seule fois", len({id(m) for m in loads}) == 1)

# ── Conversions en même temps ───────────────────────────────────────────────
src, out = os.path.join(SANDBOX, "src"), os.path.join(SANDBOX, "out"); os.makedirs(src); os.makedirs(out)
def sound(name, d=60):
    p = os.path.join(src, name); subprocess.run([paths.FFMPEG_EXE, "-v", "quiet", "-f", "lavfi", "-i", f"sine=d={d}", "-y", p], check=True, **paths.NO_WINDOW); return p
def wait(t=40):
    t0, most = time.monotonic(), 0
    while e._conv_running and time.monotonic() - t0 < t: most = max(most, sum(f["status"] == "running" for f in e._conv_files)); time.sleep(.005)
    return most
def convert(files, fmt, folder): e._conv_folder = folder; e.conv_set_format(fmt); e.conv_clear(); e.conv_add(files); e.conv_start()
songs = [sound(f"s{i}.wav", 240) for i in range(6)]
convert(songs, "MP3", out); most = wait(); expected = min(4, (os.cpu_count() or 1) // 2)
check("musiques converties à plusieurs", most == max(1, expected), most)
check("toutes réussies, dans l'ordre", e._conv_result == {"ok": 6, "n": 6, "cancelled": False} and [f["name"] for f in e._conv_files] == [f"s{i}.wav" for i in range(6)], e._conv_result)
check("aucun programme oublié", not e._conv_procs)
def length(p): return subprocess.run([paths.FFMPEG_EXE, "-i", p], capture_output=True, text=True, errors="replace", **paths.NO_WINDOW).stderr.split("Duration: ")[1][:8]
check("fichiers complets", {length(os.path.join(out, f"s{i}.mp3")) for i in range(6)} == {"00:04:00"})
convert(songs[:3], "MKV", out); check("vidéo : une à la fois", wait() == 1)
long = [sound(f"l{i}.flac", 3000) for i in range(3)]; convert(long, "OGG", out); time.sleep(.6); t0 = time.monotonic(); e.conv_cancel(); wait()
check("annuler arrête tout, sans fichier incomplet", time.monotonic() - t0 < 2 and e._conv_result["cancelled"] and {f["status"] for f in e._conv_files} == {"cancelled"} and not [f for f in os.listdir(out) if f.endswith(".ogg")], (e._conv_result, os.listdir(out)))
a, b = sound("double.wav", 5), sound("double.mp3", 9); before = open(b, "rb").read(); convert([a, b], "MP3", src); wait()
check("un fichier de la liste n'est jamais écrasé", open(b, "rb").read() == before and length(os.path.join(src, "double (2).mp3")) == "00:00:05" and length(os.path.join(src, "double_converted.mp3")) == "00:00:09", os.listdir(src))

# ── Longues listes ──────────────────────────────────────────────────────────
links = [f"https://youtu.be/{i:011d}" for i in range(1500)]; t0 = time.monotonic(); n, _ = e._queue_add(links + links[:20]); sec = time.monotonic() - t0
check("1500 liens ajoutés d'un coup, sans doublon", n == 1500 and sec < 1, (n, sec)); check("doublon refusé", e._queue_add(links[:1]) == (0, "queue_dup"))
check("autre extrait du même lien accepté", e._queue_add(links[:1], clip=(1.0, 2.0))[0] == 1 and e._queue_add(links[:1], clip=(1.0, 2.0))[0] == 0)
e._queue.clear()
e._history = [{"title": f"T{i}", "url": f"https://youtu.be/{i:011d}?si={i}", "format": "MP4", "folder": SANDBOX, "date": "03/12/2026 10:00"} for i in range(5000)]
e.history(); t0 = time.monotonic(); r = e.history("T4999"); had = e._already("https://www.youtube.com/watch?v=00000004999"); sec = time.monotonic() - t0
check("historique de 5000 lignes : immédiat et juste", r["found"] == 1 and r["total"] == 5000 and had and sec < .1, (r["found"], sec))

# ── Téléchargement ──────────────────────────────────────────────────────────
PL = "https://www.youtube.com/playlist?list=PLvitesse"
e._lists[utils.cache_key(PL)] = []; e._info_cache[utils.cache_key(PL)] = {"title": "Ma liste : été"}
import yt_dlp
seen = []
class YDL(yt_dlp.YoutubeDL):
    def __init__(s, o=None): seen.append(o); super().__init__(o)
    def extract_info(s, *a, **k): raise yt_dlp.utils.DownloadError("hors ligne")
real, yt_dlp.YoutubeDL = yt_dlp.YoutubeDL, YDL
check("dossier d'une playlist déjà lue : sans nouvelle attente", e._detect_playlist_folder(PL, True) == utils.safe_name("Ma liste : été") and not seen, seen)
e._lists.clear(); check("sinon, relue comme avant", e._detect_playlist_folder(PL, True) is None and len(seen) == 1)
def opts(limit): seen.clear(); e._speed_limit = limit; e._out_folder = out; e._dl_worker("https://exemple.com/v", "x", {"format": "b", "ext": "mp4"}); return seen[-1]
check("flux en morceaux : 4 à la fois", opts(0).get("concurrent_fragment_downloads") == 4)
check("vitesse limitée : un seul, la limite est respectée", opts(1048576).get("ratelimit") == 1048576 and "concurrent_fragment_downloads" not in seen[-1])
yt_dlp.YoutubeDL = real
print("\nRESULTAT:", "TOUT OK" if not fails else f"{len(fails)} ECHEC(S): {fails}", flush=True); os._exit(1 if fails else 0)
