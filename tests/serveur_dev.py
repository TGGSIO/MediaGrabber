"""
Ouvre l'interface dans un navigateur normal, avec le vrai moteur, pour la regarder et la tester.
Réglages et historique : dossier temporaire, rien de personnel n'est touché.

    python tests/serveur_dev.py          vrais téléchargements
    python tests/serveur_dev.py --demo   données inventées, téléchargement simulé
"""
import json, os, sys, tempfile, threading, time
from datetime import datetime, timedelta
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

SANDBOX = tempfile.mkdtemp(prefix="mg_web_")
os.environ["APPDATA"] = SANDBOX
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT); os.chdir(PROJECT)
PORT = int(os.environ.get("PORT", 8765))
DEMO = "--demo" in sys.argv

from mediagrabber_app import paths, storage, utils
from mediagrabber_app.logs import setup_logging; setup_logging()
from mediagrabber_app.engine import Engine, Host
from mediagrabber_app.window.api import Api

out = os.path.join(SANDBOX, "Téléchargements"); os.makedirs(out)
storage.save_json(paths.CONFIG_FILE, {"appearance": "light", "out_folder": out, "conv_folder": out, "auto_update": False,
                                      "clipboard_watch": True, "format_key": "fmt_mp4_720"})
if "--guide" not in sys.argv: storage.save_json(paths.ONBOARDING_FLAG, {"seen": 1})


class WebHost(Host):
    """Remplace Windows. /host change ce que l'utilisateur « choisit » ou « copie »."""
    files, folder, save, clip = [], out, os.path.join(SANDBOX, "export.csv"), ""
    def pick_files(self, *a, **k): return self.files
    def pick_folder(self, start=""): return self.folder
    def save_file(self, *a): return self.save
    def clipboard_text(self): return self.clip
    def clipboard_seq(self): return hash(self.clip)
    def set_clipboard(self, text): self.clip = text


def demo_data(engine):
    from PIL import Image, ImageFilter
    import random
    rnd = random.Random(4)
    names = [("Concert acoustique sur le ponton", "Les Soirs du Lac", 2520, "youtube"), ("Le pain au levain en dix minutes", "La Table de Lou", 612, "youtube"),
             ("Dans les coulisses d'un festival", "Hors Champ", 1804, "youtube"), ("Traverser les Cévennes à vélo", "Petits Détours", 1266, "youtube"),
             ("Réparer une chaise ancienne", "L'Atelier Bleu", 905, "youtube")]
    M = 1024 ** 2
    for i, (title, author, dur, _) in enumerate(names):
        url = f"https://www.youtube.com/watch?v=demo000000{i}"
        a, b = [tuple(rnd.randint(40, 215) for _ in range(3)) for _ in range(2)]
        im = Image.new("RGB", (640, 360), a); im.paste(b, (0, 200, 640, 360)); im.paste(tuple(min(255, c + 50) for c in b), (rnd.randint(80, 420), 70, 560, 230))
        p = os.path.join(paths.THUMB_DIR, f"demo{i}.jpg"); im.filter(ImageFilter.GaussianBlur(26)).save(p)
        sizes = {"fmt_mp4_best": [1080, 760 * M], "fmt_mp4_1440": [1080, 760 * M], "fmt_mp4_1080": [1080, 760 * M], "fmt_mp4_720": [720, 410 * M], "fmt_mp4_480": [480, 230 * M]}
        engine._info_cache[utils.cache_key(url)] = {"title": title, "author": author, "duration": dur, "thumb_path": p,
                                                   "q": {"h": [[1080, 760 * M], [720, 410 * M], [480, 230 * M]], "a": 40 * M, "d": dur, "sel": sizes},
                                                   "film": None, "chapters": [], "live": i == 4, "langs": ["en-US", "fr-FR", "es-419", "de-DE", "en-US-desc"] if i == 1 else []}
    engine._fetch_info = engine._cached_info
    now = datetime.now(); fmts = ["🎬 MP4 — 720p", "MP3, 320 kbit/s", "MP4, 1080p"]
    engine._history = [{"title": names[i % 5][0] + (f", partie {i // 5 + 1}" if i > 4 else ""), "url": f"https://www.youtube.com/watch?v=demo000000{i % 5}" if i % 4 else f"https://www.deezer.com/track/{i}",
                        "format": fmts[i % 3], "folder": out if i % 6 else "C:\\absent", "date": (now - timedelta(hours=9 * i)).strftime("%d/%m/%Y %H:%M")} for i in range(97)]

    def fake(url, label, fmt, clip=None, items=None, lang=None):
        title = engine._cached_info(url).get("title") or "Vidéo de démonstration"
        engine._log(title); time.sleep(0.6)
        if engine._cached_info(url).get("live"):
            engine._set_status(engine.t("w_live")); t0 = time.monotonic(); engine._set_progress(live=True)
            while engine._progress["live"] and not engine._cancel_event.is_set():
                sec = time.monotonic() - t0 + 754; engine._set_progress(done=sec * .6 * M, elapsed=sec, speed=.6 * M); time.sleep(.5)
        total, done, n = 410 * M, (engine._item.get("at") or 0) * 410 * M, 0
        while done < total:
            if engine._cancel_event.is_set(): return engine._say_stopped()
            speed = 60 * M * (1 + .3 * ((n * 7919 % 13) / 13 - .5)) * min(1, n / 6 + .2); n += 1
            done = min(total, done + speed * .25)
            engine._set_status(engine.t("w_download"))
            engine._set_progress(value=done / total, done=done, total=total, speed=speed, eta=(total - done) / speed); time.sleep(.25)
        engine._set_status(engine.t("w_assemble")); engine._set_progress(value=1.0, speed=0, eta=None); time.sleep(1)
        if "echec" in url:
            return engine._fail("Sign in to confirm you're not a bot", engine.t("hint_cookies"))
        f = os.path.join(out, title + ".mp4")
        with open(f, "wb") as fh: fh.truncate(410 * M)
        engine._finish_ok(out, [f]); engine._history_add(title, url, label, out)
    engine._dl_worker = fake


host = WebHost(); engine = Engine(host)
if DEMO: demo_data(engine)
if DEMO: engine.live_stop = lambda: engine._set_progress(live=False, elapsed=0) or True
api = Api(engine)
threading.Thread(target=engine._clip_watch, daemon=True).start()


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=os.path.join(PROJECT, "mediagrabber_app", "web"), **k)
    def log_message(self, *a): pass
    def end_headers(self): self.send_header("Cache-Control", "no-store"); super().end_headers()
    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/host":
            for k, v in data.items(): setattr(host, k, v)
            res = {"out": out, "sandbox": SANDBOX}
        else:
            res = api.call(*data)
        body = json.dumps(res).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(body))); self.end_headers()
        try: self.wfile.write(body)
        except ConnectionError: pass


print(f"http://127.0.0.1:{PORT}", flush=True)
ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
