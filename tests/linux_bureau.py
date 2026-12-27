"""Pilote l'AppImage à la souris et au clavier dans le bureau ouvert par linux_bureau.sh. La page dit seulement où cliquer, et ce qu'elle affiche."""
import glob, itertools, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.request
import websocket

APP, SHOTS = sys.argv[1:3]; HOME = os.path.expanduser("~"); DATA = HOME + "/.config/MediaGrabber"; OUT = HOME + "/Téléchargés"
os.makedirs(DATA, exist_ok=True); os.makedirs(OUT, exist_ok=True)
json.dump({"auto_update": False, "out_folder": OUT, "conv_folder": OUT, "format_key": "fmt_mp4_480", "lang": "FR"}, open(DATA + "/config.json", "w"))
json.dump({"seen": 1}, open(DATA + "/onboarding_done.flag", "w"))
fails, notes = [], []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  ({extra})" if extra != "" and not cond else ""), flush=True)
    if not cond: fails.append(name)
    return bool(cond)
run = lambda *a, **k: subprocess.run(a, capture_output=True, text=True, timeout=20, **k).stdout.strip()
def until(f, sec=10, step=.25):
    end = time.monotonic() + sec
    while time.monotonic() < end:
        try:
            if r := f(): return r
        except Exception as e: until.last = e
        time.sleep(step)
    return None
def shot(n): time.sleep(.7); run("import", "-window", "root", f"{SHOTS}/{n}.png")
windows = lambda *a: [w for w in run("xdotool", "search", "--onlyvisible", *a).split() if w]
def main_window():
    """(identifiant, x, y) du contenu de la grande fenêtre : le bureau en garde d'autres, minuscules, au même nom."""
    for w in windows("--name", "^MediaGrabber$"):
        info = run("xwininfo", "-id", w); num = lambda k: int(re.search(k + r":\s+(-?\d+)", info)[1])
        if num("Width") > 600: return w, num("Absolute upper-left X"), num("Absolute upper-left Y")
def probe(path):
    d = json.loads(run("ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path) or "{}")
    return round(float(d.get("format", {}).get("duration", 0)), 1), sorted(s["codec_name"] for s in d.get("streams", []))

class Page:
    """Le lien d'inspection de l'affichage : pour lire la page."""
    def __init__(self, port, kind="page"):
        tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=3))
        self.ws = websocket.create_connection(next(t for t in tabs if t["type"] == kind)["webSocketDebuggerUrl"], timeout=90, suppress_origin=True); self.ids = itertools.count(1)
    def js(self, code):
        i = next(self.ids); self.ws.send(json.dumps({"id": i, "method": "Runtime.evaluate", "params": {"expression": f"(async()=>{{{code}}})()", "awaitPromise": True, "returnByValue": True}}))
        while (m := json.loads(self.ws.recv())).get("id") != i: pass
        r = m["result"]
        if "exceptionDetails" in r: raise RuntimeError(r["exceptionDetails"].get("exception", {}).get("description", r))
        return r["result"].get("value")

def start():
    env = {**os.environ, "QTWEBENGINE_REMOTE_DEBUGGING": "9333"}
    p = subprocess.Popen([APP], env=env, stdout=open(SHOTS + "/sortie-bureau.txt", "a"), stderr=subprocess.STDOUT)
    page = until(lambda: Page(9333), 40); until(lambda: page.js("return BOOT && document.querySelector('#nav button').textContent"), 20); return p, page

def click(find):
    """Clic de souris sur l'élément visible que `find` désigne (du code pour la page, ou le texte d'un bouton)."""
    if not find.startswith("$"): find = f"[...document.querySelectorAll('button')].filter(b=>b.textContent.trim()==={json.dumps(find)}&&b.offsetWidth&&getComputedStyle(b).visibility!=='hidden').at(-1)"
    def where():
        a = page.js(f"const e={find}; if(!e) return null; e.scrollIntoView({{block:'nearest'}}); await new Promise(r=>setTimeout(r,350)); const r=e.getBoundingClientRect(); return [r.x+r.width/2,r.y+r.height/2,devicePixelRatio]"); return a
    a = until(where, 8)
    if not a: raise RuntimeError("introuvable : " + find)
    _, x, y = main_window(); run("xdotool", "mousemove", str(int(x + a[0] * a[2])), str(int(y + a[1] * a[2]))); time.sleep(.15); run("xdotool", "click", "1"); time.sleep(.4)

queue = lambda: page.js("return (await call('boot')).download.queue")
def finish(url, sec=100):
    """Attend la fin du téléchargement de ce lien : (état, erreur, fichiers nouveaux)."""
    item = until(lambda: next((i for i in reversed(queue()["items"]) if i["url"] == url and i["status"] in ("done", "ok", "error", "cancelled")), None), sec, 1) or {"status": "trop long"}
    return item
app_log = lambda: "".join(open(p, encoding="utf-8").read() for p in glob.glob(DATA + "/logs/*.log"))
files = lambda: {p for p in glob.glob(OUT + "/**/*", recursive=True) if os.path.isfile(p) and not p.endswith((".part", ".ytdl"))}
def copy(text): subprocess.run(["xclip", "-selection", "clipboard"], input=text.encode(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)

proc, page = start()
try:
    check("l'application s'ouvre dans le bureau", page and main_window()); shot("a1-bureau")
    # ── 1. Comme quelqu'un : un lien copié, un clic sur la proposition ─────
    link = "https://test-videos.co.uk/vids/bigbuckbunny/mp4/h264/720/Big_Buck_Bunny_720_10s_1MB.mp4"; page.js("call('set_format','fmt_mp4_best')"); before = files()
    copy("https://www.dailymotion.com/video/x5kesuj"); time.sleep(1.5); shot("a2-lien-copie")
    check("lien copié : proposé", page.js("return document.body.innerText.includes('Lien copié')"))
    click("$('#url')"); copy(link); run("xdotool", "key", "ctrl+a", "ctrl+v"); time.sleep(3); shot("a3-lien-colle")
    check("lien collé au clavier", page.js("return $('#url').value") == link, page.js("return $('#url').value"))
    click("$('#r-go')"); item = finish(link); new = files() - before; shot("a4-termine")
    check("vidéo téléchargée par un clic", len(new) == 1 and probe(*new)[0] == 10.0, (item, new))
    check("notification du bureau", until(lambda: "MediaGrabber" in open(SHOTS + "/notifications.txt").read(), 5))
    had = set(windows("--class", "thunar")); click("Ouvrir le dossier")
    check("« Ouvrir le dossier » ouvre le gestionnaire de fichiers", until(lambda: set(windows("--class", "thunar")) - had, 15)); shot("a5-dossier-ouvert"); run("pkill", "-f", "[Tt]hunar")

    # ── 2. Plusieurs sites et formats ──────────────────────────────────────
    M3U8 = "https://test-streams.mux.dev/x36xhzz/x36xhzz.m3u8"
    for name, url, key, clip, test in [
        ("Dailymotion, vidéo", "https://www.dailymotion.com/video/x5kesuj", "fmt_mp4_480", [], lambda d, c: 180 < d < 195 and "h264" in c and "aac" in c),
        ("Twitch, extrait de direct", "https://clips.twitch.tv/FaintLightGullWholeWheat", "fmt_mp4_480", [], lambda d, c: 30 < d < 35 and "h264" in c),
        ("SoundCloud, MP3", "https://soundcloud.com/ethmusic/lostin-powers-she-so-heavy", "fmt_mp3_320", [], lambda d, c: 140 < d < 146 and "mp3" in c),
        ("Internet Archive, WAV", "https://archive.org/details/Popeye_forPresident", "fmt_wav", [], lambda d, c: 365 < d < 375 and c == ["pcm_s16le"]),
        ("extrait de 5 s, par ffmpeg", M3U8, "fmt_mp4_480", ["5", "10"], lambda d, c: 4 <= d <= 6.5 and "h264" in c),
        ("TikTok", "https://www.tiktok.com/@patroxofficial/video/6742501081818877190", "fmt_mp4_best", [], lambda d, c: 26 < d < 29),
        ("YouTube, vidéo", "https://www.youtube.com/watch?v=jNQXAC9IVRw", "fmt_mp4_480", [], lambda d, c: 18 <= d <= 20 and len(c) == 2),
        ("YouTube, MP3", "https://youtu.be/jNQXAC9IVRw", "fmt_mp3_192", [], lambda d, c: 18 <= d <= 20 and "mp3" in c),
        ("Deezer, MP3", "https://www.deezer.com/track/3135556", "fmt_mp3_320", [], lambda d, c: 200 < d < 240 and "mp3" in c)]:
        before = files(); t0 = time.monotonic(); said = len(app_log()); page.js(f"await call('queue_clear_finished'); await call('set_format',{key!r}); await call('add',{json.dumps(url)},...{json.dumps(clip)})")
        item = finish(url); new = sorted(files() - before); got = [(os.path.basename(p), *probe(p)) for p in new if p.endswith((".mp4", ".mp3", ".wav"))]
        err = str((item.get("error") or {}).get("text", "")) + " | " + " ".join(re.findall(r"journal \| Passé : (.*)", app_log()[said:])); refused = re.search(r"not a bot|Sign in|HTTP Error 40[39]|429|blocked|IP address|login", err)
        if got and item["status"] in ("done", "ok") and test(*got[0][1:]): check(name, True); print("     ", got[0], f"{time.monotonic() - t0:.0f} s", flush=True)
        elif refused and not got: notes.append(name); print("REFUS", name, ": le site refuse cette machine :", err[:260], flush=True)
        else: check(name, False, (item, got))
    shot("a6-file")

    # ── 3. Sélecteurs de fichiers du bureau, conversion ────────────────────
    wav = HOME + "/essai son.wav"; run("ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "sine=d=2", wav); before = files()
    page.js("go('conv')"); click("Choisir des fichiers")
    dlg = until(lambda: [w for w in windows("--name", "Ouvrir|Open") if w], 10); shot("b1-choisir-fichier"); check("le bureau ouvre son sélecteur de fichiers", dlg)
    check("et c'est bien le sien", until(lambda: run("pgrep", "-f", "xdg-desktop-portal-gtk"), 3))
    run("xdotool", "type", "--delay", "40", wav); time.sleep(.8); run("xdotool", "key", "Return")
    if not check("fichier choisi", until(lambda: page.js("return document.querySelectorAll('#p-conv .li').length===1"), 6)): shot("b1-rate"); run("xdotool", "key", "Return"); time.sleep(1)
    click("Convertir" if page.js("return !document.querySelector('#p-conv .end .go')") else "$('#p-conv .end .go')")
    check("conversion en MP3", until(lambda: [p for p in files() - before if p.endswith(".mp3") and 1.8 < probe(p)[0] < 2.3], 20)); shot("b2-converti")

    # ── 4. Le vrai navigateur, avec la vraie extension ─────────────────────
    page.js("call('extension_install')"); man = HOME + "/.config/google-chrome/NativeMessagingHosts/com.tggsio.mediagrabber.json"
    check("extension préparée, Chrome prévenu", until(lambda: json.load(open(man))["path"] == APP, 8)); time.sleep(3); shot("c1-dossier-extension"); run("pkill", "-f", "[Tt]hunar")
    if shutil.which("google-chrome") and shutil.which("node"):
        profile = tempfile.mkdtemp(); shutil.copytree(os.path.dirname(man), profile + "/NativeMessagingHosts")     # Chrome n'accepte d'être piloté que dans un profil à part
        def chrome(url, start): return run("node", os.path.join(os.path.dirname(__file__), "linux_chrome.mjs"), DATA + "/navigateur/Extension MediaGrabber", profile, url, start)
        r = chrome("https://www.youtube.com/watch?v=depuisChro1", "0"); check("Chrome envoie un lien à l'application ouverte", '"ok":true' in r and until(lambda: "depuisChro1" in page.js("return $('#url').value"), 6), r); shot("c2-lien-de-chrome")
        page.ws.close(); run("xdotool", "windowactivate", "--sync", main_window()[0], "key", "alt+F4")
        check("Alt+F4 ferme l'application", until(lambda: proc.poll() is not None, 12))
        r = chrome("https://www.youtube.com/watch?v=depuisChro2", "0")
        check("application fermée : Chrome l'ouvre", '"ok":true' in r and until(main_window, 25), r); time.sleep(4); shot("c3-ouverte-par-chrome")
        check("elle survit à la fermeture de Chrome", not run("pgrep", "-f", profile) and main_window()); run("pkill", "-f", "usr/lib/mediagrabber/MediaGrabber"); time.sleep(1.5)
        proc, page = start()

    # ── 5. Page web ouverte dans le navigateur de l'utilisateur ────────────
    page.js("call('open_link','spotify')"); check("un lien s'ouvre dans le navigateur", until(lambda: run("pgrep", "-f", "chrome/chrome .*[d]eveloper.spotify.com"), 15), run("pgrep", "-af", "[d]eveloper.spotify.com")); time.sleep(3); shot("d1-lien-web")
except Exception as e:
    import traceback; traceback.print_exc(); shot("z-erreur"); check("essai mené au bout", False, e)
run("pkill", "-f", "usr/lib/mediagrabber/MediaGrabber"); time.sleep(1)
log = app_log(); bad = re.findall(r"^[\d-]+ [\d:]+ (?:ERROR|CRITICAL) .*", log, re.M)
check("journal sans erreur", not bad, bad[:4]); shutil.copytree(DATA + "/logs", SHOTS + "/logs", dirs_exist_ok=True)
print(f"\nREFUS (à essayer ailleurs) : {notes}\nRESULTAT: {'TOUT OK' if not fails else fails}", flush=True); sys.exit(bool(fails))
