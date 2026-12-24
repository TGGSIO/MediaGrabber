"""
YouTube refuse un fichier (erreur 403) : l'app réessaie toute seule. Un petit serveur local joue le rôle de YouTube ;
le téléchargeur, yt-dlp et ffmpeg sont les vrais. Aucun accès à internet.
"""
import http.server, os, subprocess, sys, tempfile, threading, time
SANDBOX = tempfile.mkdtemp(prefix="mg_refus_")
os.environ["APPDATA"] = os.environ["LOCALAPPDATA"] = SANDBOX
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT); os.chdir(PROJECT)
from mediagrabber_app import paths
from mediagrabber_app.logs import setup_logging; setup_logging()
from mediagrabber_app.engine import core
import yt_dlp
from yt_dlp.extractor.common import InfoExtractor

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  ({extra})" if extra != "" and not cond else ""), flush=True)
    if not cond: fails.append(name)
threading.Timer(70, lambda: (print("FAIL délai", flush=True), os._exit(2))).start()

SRC = os.path.join(SANDBOX, "src"); os.makedirs(SRC)
ff = lambda *a: subprocess.run([paths.FFMPEG_EXE, "-v", "quiet", *a], check=True, **paths.NO_WINDOW)
ff("-f", "lavfi", "-i", "testsrc=s=320x180:d=4", "-pix_fmt", "yuv420p", "-y", os.path.join(SRC, "v.mp4"))
ff("-f", "lavfi", "-i", "sine=d=4", "-y", os.path.join(SRC, "a.m4a"))
refuse, asked = {}, []         # refus restants par fichier, demandes reçues

class Server(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        vid, name = self.path.strip("/").split("/"); asked.append((vid, name)); cookies.append(self.headers.get("Cookie") or "")
        if any(f"visite={n}" in cookies[-1] for n in BAD): self.send_response(403); self.end_headers(); return
        if refuse.get((vid, name), 0) > 0:
            refuse[(vid, name)] -= 1; self.send_response(CODE[0]); self.end_headers(); return
        body = open(os.path.join(SRC, name), "rb").read()
        self.send_response(200); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
CODE = [403]; BAD, cookies, visits = set(), [], [0]      # visites refusées, cookies reçus, nombre de visites
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Server); threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{srv.server_port}"

def fake_site(key):
    class IE(InfoExtractor):
        _VALID_URL = r"https?://(?:www\.youtube\.com/(?:watch\?v=|playlist\?list=)|site\.test/)(?P<id>\w+)"
        def _real_extract(self, url):
            i = self._match_id(url)
            if "playlist" in url: return self.playlist_result([self.url_result(f"https://www.youtube.com/watch?v={i}{n}") for n in "abc"], i, "Liste")
            if "visite" not in self._get_cookies(BASE): visits[0] += 1; self._set_cookie("127.0.0.1", "visite", str(visits[0]))
            return {"id": i, "title": f"Titre {i}", "duration": 4, "formats": [
                {"format_id": "v", "url": f"{BASE}/{i}/v.mp4", "ext": "mp4", "height": 180, "vcodec": "avc1", "acodec": "none"},
                {"format_id": "a", "url": f"{BASE}/{i}/a.m4a", "ext": "m4a", "vcodec": "none", "acodec": "mp4a"}]}
    IE.__name__ = f"{key}IE"; return IE
class YDL(yt_dlp.YoutubeDL):
    def __init__(s, o=None):
        super().__init__(o, auto_init=False)
        s.add_info_extractor(fake_site(SITE[0])())
        for pp in o.get("postprocessors", []):
            pp = dict(pp); s.add_post_processor(yt_dlp.postprocessor.get_postprocessor(pp.pop("key"))(s, **pp))
SITE = ["Youtube"]; yt_dlp.YoutubeDL = YDL

class Host(core.Host): pass
e = core.Engine(Host()); e._fill_titles = lambda urls: None; e._config["lyrics"] = False; out = os.path.join(SANDBOX, "o"); os.makedirs(out); e._out_folder = out
import mediagrabber_app.engine.worker_ytdlp as w; w.send_notification = lambda *a: None
def run(url, key="fmt_mp4_480", cancel_after=None, **k):
    e._queue.clear(); asked.clear(); e._log_lines.clear(); e.set_format(key); bar = []; t0 = time.monotonic(); e.add(url, **k); time.sleep(.05)
    while e._is_downloading and time.monotonic() - t0 < 30:
        bar.append(e._progress["value"]); time.sleep(.02)
        if cancel_after and time.monotonic() - t0 > cancel_after: e.cancel(); cancel_after = None
    return e._queue[0]["status"], [b for b in bar if b is not None], time.monotonic() - t0
YT = "https://www.youtube.com/watch?v="

refuse[("un", "a.m4a")] = 2; st, bar, _ = run(YT + "un")
check("refus du son deux fois : réussi quand même", st == "done" and os.listdir(out) == ["Titre un.mp4"], (st, e._queue[0].get("error"), os.listdir(out)))
check("l'image déjà reçue n'est pas reprise", asked == [("un", "v.mp4")] + [("un", "a.m4a")] * 3, asked)
check("la barre ne recule pas", bar == sorted(bar) and all(0 <= b <= 1 for b in bar), bar)
check("rien d'inquiétant dans le journal", not [l for l in e._log_lines if "403" in l], e._log_lines)
info = subprocess.run([paths.FFMPEG_EXE, "-i", os.path.join(out, "Titre un.mp4")], capture_output=True, text=True, errors="replace", **paths.NO_WINDOW).stderr
check("vidéo complète, image et son", "Video:" in info and "Audio:" in info and "00:00:04" in info)
refuse[("mu", "a.m4a")] = 1; check("musique", run(YT + "mu", "fmt_mp3_192")[0] == "done" and os.path.exists(os.path.join(out, "Titre mu.mp3")), e._queue[0].get("error"))
refuse[("non", "v.mp4")] = 99; st, _, sec = run(YT + "non")
check("toujours refusé : l'échec est montré", st == "error" and "403" in e._queue[0]["error"]["text"] and len(asked) == 6 and sec < 15, (st, asked, sec))
refuse[("stop", "v.mp4")] = 99; st, _, sec = run(YT + "stop", cancel_after=1.5); check("Annuler pendant les essais", st == "cancelled" and sec < 3.5, (st, sec))
CODE[0] = 404; refuse[("perdu", "v.mp4")] = 99; st, *_ = run(YT + "perdu"); check("fichier absent : pas d'essais inutiles", st == "error" and len(asked) == 1, asked); CODE[0] = 403
SITE[0] = "Autre"; refuse[("ail", "v.mp4")] = 1; st, *_ = run("https://site.test/ail"); check("autre site : comme avant", st == "error" and len(asked) == 1, asked); SITE[0] = "Youtube"
BAD.update({visits[0] + 1, visits[0] + 2}); jar = os.path.join(SANDBOX, "c.txt")
open(jar, "w").write("# Netscape HTTP Cookie File\n127.0.0.1\tFALSE\t/\tFALSE\t0\tconnexion\tmoi\n")
e._ytdlp_cookie_opts = lambda: {"cookiefile": jar}; cookies.clear(); st, *_ = run(YT + "visite"); del e._ytdlp_cookie_opts
check("visite refusée : une neuve passe", st == "done" and len(asked) == 4, (st, asked, cookies))
check("la connexion du navigateur est gardée", cookies and all("connexion=moi" in c for c in cookies), cookies)
refuse[("plb", "a.m4a")] = 2; st, *_ = run("https://www.youtube.com/playlist?list=pl")
check("playlist : seul le titre refusé est repris", st == "done" and sorted(f for f in os.listdir(os.path.join(out, "Liste")) if f.endswith(".mp4")) == ["Titre pla.mp4", "Titre plb.mp4", "Titre plc.mp4"] and asked.count(("pla", "v.mp4")) == asked.count(("plc", "v.mp4")) == 1, (st, asked, e._log_lines))
print("\nRESULTAT:", "TOUT OK" if not fails else f"{len(fails)} ECHEC(S): {fails}", flush=True)
os._exit(1 if fails else 0)
