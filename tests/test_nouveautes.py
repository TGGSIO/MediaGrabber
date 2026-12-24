"""Extraits multiples, recherche, choix des titres, file gardée, déjà téléchargé, sponsors, barre Windows. Sans internet."""
import base64, os, subprocess, sys, tempfile, threading, time
from io import BytesIO
SANDBOX = tempfile.mkdtemp(prefix="mg_neuf_")
os.environ["APPDATA"] = os.environ["LOCALAPPDATA"] = SANDBOX
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT); os.chdir(PROJECT)

from mediagrabber_app import paths, storage, utils
from mediagrabber_app.logs import setup_logging; setup_logging()
from mediagrabber_app.engine import core, explore, worker_ytdlp as w
from mediagrabber_app.engine.downloads import ranges
from mediagrabber_app.engine.settings import SWITCHES
from mediagrabber_app.i18n import FORMATS_DATA
from PIL import Image
import yt_dlp

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  ({extra})" if extra != "" and not cond else ""), flush=True)
    if not cond: fails.append(name)

class Host(core.Host):
    def __init__(s): s.bar = []
    def taskbar(s, v): s.bar.append(v)

def engine():
    e = core.Engine(Host()); e._fill_titles = lambda urls: None; e._out_folder = SANDBOX; return e
def idle(e, sec=8):
    t = time.monotonic() + sec; time.sleep(.05)
    while e._is_downloading and time.monotonic() < t: time.sleep(.02)
    return not e._is_downloading
YT = "https://www.youtube.com/watch?v=abcdefghij"
threading.Timer(60, lambda: (print("FAIL délai", flush=True), os._exit(2))).start()

# ── Images et chapitres ─────────────────────────────────────────────────────
board = lambda width, n=2: {"format_note": "storyboard", "fps": .2, "rows": 5, "columns": 5, "width": width, "height": width * 9 // 16, "fragments": [{"url": f"u{width}/{i}"} for i in range(n)]}
f = explore.film_of({"duration": 200, "formats": [board(48), board(160), board(320), {"format_id": "18"}]})
check("planche la plus nette", (f["w"], f["n"], f["sheets"]) == (320, 40, ["u320/0", "u320/1"]), f)
check("site sans images", explore.film_of({"duration": 200, "formats": [{"format_id": "18"}]}) is None and explore.film_of({"formats": [board(160)]}) is None)
check("chapitres", explore.chapters_of({"chapters": [{"start_time": 0, "end_time": 60.4, "title": "A"}, {"start_time": 60.4, "end_time": 90, "title": None}]}) == [[0, 60, "A"], [60, 90, ""]])
check("un seul chapitre = aucun", explore.chapters_of({"chapters": [{"start_time": 0, "end_time": 60, "title": "A"}]}) == [])

e = engine()
def jpeg(size): b = BytesIO(); Image.new("RGB", size, "red").save(b, "JPEG"); return b.getvalue()
real_dl = explore._download
explore._download = lambda url, timeout=8: jpeg((800, 180) if url.endswith("1") else (1600, 900))
e._info_cache[utils.cache_key(YT + "1")] = {"title": "T", "duration": 200, "film": {**f, "w": 320, "h": 180}, "chapters": []}
im = Image.open(BytesIO(base64.b64decode(e.film_sheet(YT + "1", 1).split(",")[1])))
check("dernière planche complétée", im.size == (1600, 900), im.size)
check("planche hors limite", e.film_sheet(YT + "1", 9) == "" and e.film_sheet("https://x.com/a", 0) == "")
pv = e.preview(YT + "1"); check("fiche : images sans leurs adresses", pv["film"]["sheets"] == 2 and pv["had"] is None and pv["chapters"] == [], pv["film"])
def boom(*a, **k): raise OSError("x")
explore._download = boom; check("image indisponible : pas d'erreur", e.film_sheet(YT + "1", 0) == ""); explore._download = real_dl

# ── Plusieurs extraits ──────────────────────────────────────────────────────
r = e.add(YT + "1", "1:00", "1:30", False, [["0:10", "0:20"], ["2:00", ""]])
check("un élément par extrait", r["ok"] and [q["clip"] for q in e._queue] == [(10, 20), (120, None), (60, 90)], [q["clip"] for q in e._queue])
r = e.add(YT + "1", "1:00", "1:30", False); check("même extrait refusé", not r["ok"] and len(e._queue) == 3)
r = e.add(YT + "1", "0:05", "0:09", False, [["0:50", "0:40"]]); check("un extrait faux : rien n'est ajouté", r.get("code") == "clip_invalid" and len(e._queue) == 3)
e._queue.clear()

# ── Titres d'une playlist ───────────────────────────────────────────────────
PL = "https://www.youtube.com/playlist?list=PL1"
check("numéros compactés", ranges([5, 1, 2, 3, 9]) == "1-3,5,9")
e._remember_list(PL, [{"title": "Un", "duration": 61.0}, None, {"title": "Trois"}])
check("numéros d'origine gardés", [(v["i"], v["title"], v["duration"]) for v in e.playlist_items(PL)] == [(1, "Un", 61), (3, "Trois", 0)])
got = []
e._dl_worker = lambda url, l, f, clip=None, items=None: (got.append((url, items)), e._finish_ok(SANDBOX, []))
e.add(PL, items=[3, 1, 3]); idle(e); check("titres choisis transmis", got == [(PL, [1, 3])], got)
check("nombre de titres dans la file", e._queue_state()["items"][-1]["picked"] == 2)
del e._dl_worker; e._queue.clear()

calls = []
class YDL(yt_dlp.YoutubeDL):
    def __init__(s, o=None): calls.append({**o}); super().__init__({**o, "postprocessors": []})
    def add_post_processor(s, pp, when="post_process"): calls[-1].setdefault("pps", []).append((type(pp).__name__, when))
    def extract_info(s, url, download=False):
        if url.startswith("ytsearch"):
            return {"entries": [{"url": YT + "1", "title": "Un", "duration": 62.0, "channel": "C", "thumbnails": [{"url": "g", "width": 720}, {"url": "p", "width": 360}]},
                                {"url": YT + "2", "title": "Direct", "live_status": "is_live"}, None]}
        return {"title": "Ma liste", "entries": [{"id": "a"}]} if "playlist" in url else {"title": "V"}
real_ydl = yt_dlp.YoutubeDL; yt_dlp.YoutubeDL = YDL
e.add(PL, items=[2, 3]); idle(e)
check("choix : pas de saut des titres déjà pris", calls[-1]["playlist_items"] == "2-3" and "download_archive" not in calls[-1] and "Ma liste" in calls[-1]["outtmpl"])
e.set_option("skip_sponsors", True); e.set_format("fmt_mp3_320"); e.add(YT + "3"); idle(e)
check("sponsors : ordre des étapes", calls[-1]["pps"] == [("_Sponsors", "after_filter"), ("FFmpegExtractAudioPP", "post_process"), ("_CutSponsors", "post_process"), ("FFmpegMetadataPP", "post_process"), ("EmbedThumbnailPP", "post_process")], calls[-1].get("pps"))
e.add(YT + "3", "0:01", "0:05"); idle(e); check("extrait : sponsors ignorés", "pps" not in calls[-1])
check("extrait YouTube : flux fiable", calls[-1]["format"].startswith("ba[protocol*=m3u8]"))
e.add("https://vimeo.com/1", "0:01", "0:05"); idle(e); check("autre site : format inchangé", calls[-1]["format"] == "bestaudio/best")
e.set_option("skip_sponsors", False); e.add(YT + "4"); idle(e); check("sponsors éteint par défaut", "pps" not in calls[-1] and SWITCHES["skip_sponsors"] is False)

# ── Recherche ───────────────────────────────────────────────────────────────
s = e.search("  un   titre "); check("recherche sans les directs", s["ok"] and s["items"] == [{"url": YT + "1", "title": "Un", "duration": 62, "author": "C"}], s)
explore._download = lambda url, timeout=8: jpeg((720, 404)) if url == "p" else b""
check("miniatures de la recherche", e.search_pics()[YT + "1"].startswith("data:image/jpeg"))
explore._download = real_dl
YDL.extract_info = boom; s = e.search("x"); check("recherche impossible expliquée", not s["ok"] and s["text"] == e.t("search_fail"))
check("recherche vide", e.search("  ") == {"ok": True, "items": []})
yt_dlp.YoutubeDL = real_ydl; e._queue.clear()

# ── Choix du flux d'un extrait, avec le vrai sélecteur de yt-dlp ────────────
def pick(key, heights):
    fm = [{"format_id": f"h{h}", "height": h, "width": h * 16 // 9, "protocol": "m3u8_native", "vcodec": "avc1", "acodec": "none", "ext": "mp4", "url": "x"} for h in heights]
    fm += [{"format_id": "d480", "height": 480, "protocol": "https", "vcodec": "av01", "acodec": "none", "ext": "mp4", "url": "x"}, {"format_id": "140", "protocol": "https", "vcodec": "none", "acodec": "mp4a", "ext": "m4a", "url": "x"}]
    if heights: fm.insert(0, {"format_id": "ha", "protocol": "m3u8_native", "vcodec": "none", "ext": "mp4", "url": "x"})
    with yt_dlp.YoutubeDL({"quiet": True}) as y:
        sel = y.build_format_selector(w._clip_stream(FORMATS_DATA[key])[0])
        return list(sel({"formats": fm, "has_merged_format": False, "incomplete_formats": False}))[0]["format_id"]
check("extrait : hauteur exacte", pick("fmt_mp4_720", [360, 720, 1080]) == "h720+ha")
check("extrait : hauteur du dessus si elle manque", pick("fmt_mp4_480", [360, 720, 1080]) == "h720+ha" and "min(480,ih)" in w._clip_stream(FORMATS_DATA["fmt_mp4_480"])[1]["ffmpeg_o"][1])
check("extrait : la meilleure en dessous sinon", pick("fmt_mp4_1080", [360, 720]) == "h720+ha")
check("extrait : sans ce flux, comme avant", pick("fmt_mp4_480", []) == "d480+140")

# ── Coupe des sponsors avec le vrai ffmpeg, et annulation ───────────────────
video = os.path.join(SANDBOX, "vidéo d'été [x].mp4")
subprocess.run([paths.FFMPEG_EXE, "-v", "quiet", "-f", "lavfi", "-i", "testsrc=s=160x90:d=20", "-f", "lavfi", "-i", "sine=d=20", "-g", "25", "-y", video], check=True, **paths.NO_WINDOW)
with yt_dlp.YoutubeDL({"quiet": True, "ffmpeg_location": paths.ffmpeg_location() or paths.FFMPEG_EXE}) as y:
    cut = w._CutSponsors(e); cut.set_downloader(y)
    seg = {"start_time": 5, "end_time": 10, "category": "sponsor", "title": "x", "type": "skip"}
    info = {"id": "v", "title": "V", "ext": "mp4", "filepath": video, "duration": 20, "sponsorblock_chapters": [seg], "chapters": None}
    n = len(e._log_lines); gone, _ = cut.run(info); d = cut._get_real_video_duration(video)
    check("passage retiré", 14.4 < d < 15.7 and gone and e._log_lines[-1] == e.t("log_sponsor").format(n=1), (d, e._log_lines[n:]))
    info = {"id": "v", "title": "V", "ext": "mp4", "filepath": os.path.join(SANDBOX, "absent.mp4"), "duration": 20, "sponsorblock_chapters": [seg], "chapters": None}
    r = cut.run(info); check("coupe impossible : vidéo gardée", r == ([], info) and info["duration"] == 20 and e._log_lines[-1] == e.t("log_sponsor_fail"))
    check("sans passage signalé : rien", cut.run({"sponsorblock_chapters": []})[0] == [])
    sp = w._Sponsors(e); sp.set_downloader(y); sp._get_sponsor_chapters = boom
    info = {"id": "abc", "extractor_key": "Youtube", "duration": 20}; sp.run(info)
    check("SponsorBlock en panne : on continue", info["sponsorblock_chapters"] == [] and e._log_lines[-1] == e.t("log_sponsor_no"))
p = w.external.Popen([paths.FFMPEG_EXE, "-v", "quiet", "-re", "-f", "lavfi", "-i", "sine=d=60", "-f", "null", "-"], **paths.NO_WINDOW)
e._is_downloading = True; e.cancel(); check("annuler arrête l'extrait en cours", p.wait(3) is not None); e._is_downloading = False; e._cancel_event.clear()

arch = os.path.join(SANDBOX, ".mediagrabber_archive.txt"); open(arch, "w").write("youtube a\n"); utils.set_hidden(arch)
entry = lambda i: {"id": i, "extractor_key": "Youtube", "requested_downloads": [{"filepath": os.path.join(SANDBOX, i)}]}
e._archive_add(arch, {"entries": [entry("a"), entry("b"), entry("c"), None]}, [os.path.join(SANDBOX, "a"), os.path.join(SANDBOX, "b")])
check("synchro : titres choisis notés", open(arch).read().split("\n") == ["youtube a", "youtube b", ""], open(arch).read())

# ── Déjà téléchargé ─────────────────────────────────────────────────────────
e._history = [{"title": "T", "url": "https://youtu.be/abcdefghij1?si=z", "format": "MP4, 480p", "folder": SANDBOX, "date": "03/12/2026 10:00"},
              {"title": "P", "url": PL, "format": "MP4", "folder": SANDBOX, "date": "03/12/2026 10:00"}, {"title": "abîmé"}]
check("lien déjà pris, écrit autrement", e._already(YT + "1") == {"date": "03/12/2026", "format": "MP4, 480p", "folder": SANDBOX}, e._already(YT + "1"))
check("lien nouveau, playlist : rien", e._already(YT + "2") is None and e._already(PL) is None and e._already("") is None)
e._history[0]["folder"] = "Z:/parti"; check("dossier disparu", e._already(YT + "1")["folder"] == "")

sent = []; e.emit = lambda k, d=None: sent.append((k, d)); e.paste = lambda: YT + "1"; e._clip_last = ""
e._clip_check(); del e.emit, e.paste
check("lien copié déjà pris : signalé", sent and sent[-1][1]["had"]["date"] == "03/12/2026", sent)
fetched = []; e._fetch_info = lambda u: fetched.append(u) or {"title": "Neuf", "duration": 9, "film": None, "chapters": []}
e._info_cache[utils.cache_key(YT + "v")] = {"title": "Vieux", "duration": 9}
check("aperçu de la 2.4 : relu une fois", e.preview(YT + "v")["title"] == "Neuf" and len(fetched) == 1)
e._fetch_info = lambda u: None; check("hors ligne : l'ancien aperçu sert encore", e.preview(YT + "v")["title"] == "Vieux"); del e._fetch_info

# ── Réessayer, barre Windows ────────────────────────────────────────────────
e._queue.clear(); e._dl_worker = lambda *a, **k: e._fail("Vidéo privée", "conseil")
for i in "123": e.add(f"https://exemple.com/{i}", start=False)
e.host.bar.clear(); e.queue_start(); idle(e); check("trois échecs", [q["status"] for q in e._queue] == ["error"] * 3)
check("barre : avance puis s'efface", e.host.bar[-1] is None and [b for b in e.host.bar if b and b > 0] == sorted(b for b in e.host.bar if b and b > 0), e.host.bar)

# ── File gardée après fermeture ─────────────────────────────────────────────
hold = threading.Event()
def slow(url, l, f, clip=None, items=None):
    e._set_progress(value=.5); hold.set()
    while not e._cancel_event.is_set(): time.sleep(.02)
e.add(YT + "5", "1:00", "", False); e.add(PL, start=False, items=[2, 4]); e._dl_worker = slow
e.queue_start(); hold.wait(3); e.close(); idle(e)
e2 = engine(); q = e2._queue
check("file retrouvée", [(x["url"], x["clip"], x["items"], x["status"]) for x in q] == [("https://exemple.com/1", None, None, "error"), ("https://exemple.com/2", None, None, "error"), ("https://exemple.com/3", None, None, "error"), (YT + "5", (60.0, None), None, "pending"), (PL, None, [2, 4], "pending")], q)
check("échec : son explication aussi", q[0]["error"] == {"text": "Vidéo privée", "hint": "conseil"})
check("rien ne démarre tout seul", not e2._is_downloading)
e2._dl_worker = lambda *a, **k: e2._finish_ok(SANDBOX, []); e2.queue_retry_all(); idle(e2)
check("Réessayer les échecs relance tout", [x["status"] for x in q] == ["done"] * 5, [x["status"] for x in q])
check("terminé = oublié", engine()._queue == [])
storage.save_json(paths.QUEUE_FILE, [1, {}, {"url": "file:///c"}, {"url": YT + "6", "clip": ["a"]}, {"url": YT + "7", "fmt_key": "nul"}])
e3 = engine(); asked = []; e3._fill_titles = asked.append; e3._clip_watch = lambda: None; e3._config["auto_update"] = False; e3.start(); e3.close()
check("titre inconnu en fermant : cherché à l'ouverture", asked == [[YT + "7"]], asked)
check("file abîmée : lignes ignorées", [x["url"] for x in engine()._queue] == [YT + "7"])
open(paths.QUEUE_FILE, "w").write("{cassé"); check("fichier cassé : file vide", engine()._queue == [])

print("\nRESULTAT:", "TOUT OK" if not fails else f"{len(fails)} ECHEC(S): {fails}", flush=True)
os._exit(1 if fails else 0)
