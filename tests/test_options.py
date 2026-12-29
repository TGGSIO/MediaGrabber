"""
Sous-titres, chapitres et miniature dans la vidéo, volume, infos des chansons, place sur le disque, veille, extinction, écoute, thème.
De vrais fichiers, depuis un petit site ouvert sur cette machine. L'ordinateur ne s'éteint jamais. Environ 30 secondes.
"""
import http.server, os, re, shutil, subprocess, sys, tempfile, threading, time
from collections import namedtuple
from io import BytesIO

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANDBOX = tempfile.mkdtemp(prefix="mg_options_")
os.environ["APPDATA"] = os.environ["LOCALAPPDATA"] = os.environ["MEDIAGRABBER_HOME"] = SANDBOX
sys.path.insert(0, ROOT)
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from PIL import Image
from mediagrabber_app import deezer, lyrics, media_edit, media_info
from mediagrabber_app.engine import core, downloads, worker_deezer, worker_spotdl, worker_ytdlp
from mediagrabber_app.paths import FFMPEG_EXE, NO_WINDOW

for m in (worker_ytdlp, worker_deezer, worker_spotdl): m.send_notification = lambda *a: None
lyrics.add_to_file = lambda *a, **k: False
bad = 0
def check(name, ok, info=""):
    global bad
    bad += not ok; print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"   -> {info}"), flush=True)

SITE = os.path.join(SANDBOX, "site"); os.makedirs(SITE)
def ff(*a): return subprocess.run([FFMPEG_EXE, "-hide_banner", "-y", *a], capture_output=True, stdin=subprocess.DEVNULL, timeout=60, **NO_WINDOW).stderr.decode("utf-8", "replace")
def probe(p): return ff("-i", p)
def film(name, dur=6):
    p = os.path.join(SITE, name)
    ff("-f", "lavfi", "-i", f"testsrc=s=320x180:d={dur}", "-f", "lavfi", "-i", f"sine=300:d={dur}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", p); return p
def song(name, volume, dur=8, *more):
    p = os.path.join(SITE, name); ff("-f", "lavfi", "-i", f"anoisesrc=d={dur}:c=pink:seed=3", "-af", f"volume={volume}", *more, p); return p
def loud(p): return float(re.findall(r"\bI:\s+(-?[\d.]+) LUFS", ff("-i", p, "-map", "0:a:0", "-af", "ebur128=framelog=quiet", "-f", "null", "-"))[-1])
def picture(color, size=(640, 360), kind="PNG"):
    buf = BytesIO(); Image.new("RGB", size, color).save(buf, kind); return buf.getvalue()

class Site(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a): super().__init__(*a, directory=SITE)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site); threading.Thread(target=srv.serve_forever, daemon=True).start()
B = f"http://127.0.0.1:{srv.server_address[1]}/"

film("film.mp4"); film("autre.mp4")
open(os.path.join(SITE, "st.vtt"), "w", encoding="utf-8").write("WEBVTT\n\n00:00:00.500 --> 00:00:02.000\nBonjour\n\n00:00:03.000 --> 00:00:05.000\nÀ bientôt\n")
open(os.path.join(SITE, "mini.png"), "wb").write(picture("red"))
song("fort.mp3", "3dB", 8, "-b:a", "192k", "-metadata", "title=Fort"); song("doux.mp3", "-22dB", 8, "-b:a", "192k"); song("doux.m4a", "-22dB", 8, "-c:a", "aac", "-b:a", "160k")

class Quiet(core.Host):
    def __init__(self): self.off = 0; self.up = []; self.files = []; self.dark = True
    def allow_shutdown(self): self.asked = True
    def shutdown(self): self.off += 1
    def awake(self, yes): self.up.append(yes)
    def pick_files(self, *a, **k): return self.files
    def system_dark(self): return self.dark
host = Quiet(); e = core.Engine(host); e._save_config(auto_update=False, clipboard_watch=False)
events = []; emit = e.emit; e.emit = lambda k, d=None: (events.append((k, d)), emit(k, d))[1]

def folder(name):
    d = os.path.join(SANDBOX, "sortie", name); os.makedirs(d, exist_ok=True); e._out_folder = d; return d
def wait(cond=lambda: not e._is_downloading, s=60):
    t = time.monotonic()
    while not cond() and time.monotonic() - t < s: time.sleep(.03)
    return cond()
def get(url, key="fmt_mp4_best", **k):
    e.set_format(key); r = e.add(url, **k)
    if not r["ok"]: return r["code"]
    wait(); return e._queue[-1]["status"]

# ── Dans la vidéo ──
CH = [{"start_time": 0, "end_time": 3, "title": "Début = 1; #2"}, {"start_time": 3, "end_time": 6, "title": "Fin"}]
def extras(info, lang, auto):       # ce que YouTube fournirait
    info["chapters"] = CH; info["thumbnail"] = B + "mini.png"
    return {"fr": {"url": B + "st.vtt", "ext": "vtt"}}
real = worker_ytdlp.subtitles_of; worker_ytdlp.subtitles_of = extras
e.set_option("subtitle_mode", "all"); e.set_option("subtitle_lang", "FR"); d = folder("dedans")
st = get(B + "film.mp4"); p = os.path.join(d, "film.mp4"); x = probe(p)
check("sous-titres dans la vidéo, en français", st == "done" and re.search(r"\(fra\).*Subtitle: mov_text", x), x[-900:])
check("et dans un fichier à côté", any(f.endswith(".vtt") for f in os.listdir(d)), os.listdir(d))
check("miniature dans la vidéo", "attached pic" in x, x[-900:])
check("chapitres : seulement si on les demande", "Chapter" not in x)
check("aucun fichier de travail oublié", len(os.listdir(d)) == 2, os.listdir(d))
ff("-i", p, "-map", "0:s:0", os.path.join(SANDBOX, "relu.srt")); t = open(os.path.join(SANDBOX, "relu.srt"), encoding="utf-8").read()
check("texte et moments justes", "00:00:00,500 --> 00:00:02,000" in t and "À bientôt" in t, t)
e.set_option("keep_chapters", True); d = folder("chapitres"); get(B + "film.mp4"); x = probe(os.path.join(d, "film.mp4"))
check("chapitres gardés, avec leurs noms", x.count("Chapter #") == 2 and "Début = 1; #2" in x, x[-900:])
check("image et son intacts", "h264" in x and "aac" in x and "00:00:06" in x, x[-900:])
keep = media_edit.put_inside
def boom(*a, **k): raise OSError("essai")
media_edit.put_inside = boom; d = folder("rate"); st = get(B + "film.mp4"); media_edit.put_inside = keep
check("si l'ajout échoue, la vidéo reste bonne", st == "done" and "h264" in probe(os.path.join(d, "film.mp4")) and any(e.t("log_subs_beside") in l for l in e._log_lines))
q = os.path.join(SANDBOX, "extrait.mp4"); shutil.copy(os.path.join(SITE, "film.mp4"), q); media_edit.put_inside(q, [("fra", os.path.join(SITE, "st.vtt"))], None, (2.5, 6))
ff("-i", q, "-map", "0:s:0", os.path.join(SANDBOX, "relu2.srt")); t = open(os.path.join(SANDBOX, "relu2.srt"), encoding="utf-8").read()
check("extrait : sous-titres décalés", "00:00:00,500 -->" in t and "À bientôt" in t and "Bonjour" not in t, t)
roll = os.path.join(SANDBOX, "defile.srt"); open(roll, "w", encoding="utf-8").write("1\n00:00:01,000 --> 00:00:02,000\nun\n\n2\n00:00:02,000 --> 00:00:02,010\nun\n\n3\n00:00:02,010 --> 00:00:03,000\nun\ndeux\n\n4\n00:00:03,000 --> 00:00:03,010\ndeux\n\n5\n00:00:03,010 --> 00:00:04,000\ndeux\ntrois\n")
c = media_edit._unrolled(media_edit._read_cues(roll)); check("automatiques : chaque ligne une seule fois", [x[2] for x in c] == [["un"], ["deux"], ["trois"]], c)
worker_ytdlp.subtitles_of = real; e.set_option("subtitle_mode", "none"); e.set_option("keep_chapters", False)

# ── Même volume ──
d = folder("volume avant"); get(B + "doux.mp3", "fmt_mp3_320"); before = loud(os.path.join(d, "doux.mp3"))
e.set_option("same_volume", True); d = folder("volume")
for u, k in (("fort.mp3", "fmt_mp3_320"), ("doux.mp3", "fmt_mp3_320"), ("doux.m4a", "fmt_m4a"), ("film.mp4", "fmt_mp3_192"), ("doux.mp3", "fmt_wav")): get(B + u, k)
got = {f: loud(os.path.join(d, f)) for f in sorted(os.listdir(d))}
check("sans l'option, le volume ne change pas", before < -25, before)
check("trop fort est baissé", abs(got["fort.mp3"] + 14) < 1, got); check("trop faible est monté, 12 dB au plus", abs(got["doux.mp3"] - before - 12) < 1.5, (before, got))
check("pareil en M4A, MP3 depuis une vidéo et WAV", abs(got["doux.m4a"] - got["doux.mp3"]) < 1.5 and abs(got["film.mp3"] + 14) < 1.5 and abs(got["doux.wav"] - got["doux.mp3"]) < 1.5, got)
e.set_option("same_volume", False)
q = os.path.join(SANDBOX, "tags.mp3"); shutil.copy(os.path.join(SITE, "fort.mp3"), q); media_edit.write_tags(q, "Été", "Zoé", media_edit.as_jpeg(picture("blue")))
from mutagen.id3 import ID3, USLT
tag = ID3(q); tag.add(USLT(encoding=3, lang="und", desc="", text="la la")); tag.save(q, v2_version=3)
media_edit.level_file(q); tag = ID3(q); check("titre, pochette et paroles gardés", media_edit.read_tags(q)[:2] == ("Été", "Zoé") and tag.getall("APIC") and tag.getall("USLT") and abs(loud(q) + 14) < 1, tag.keys())

# ── Corriger les infos ──
d = folder("infos"); get(B + "fort.mp3", "fmt_mp3_320"); r = e.tags_read()
check("bouton possible : une chanson", e._result["songs"] == 1 and r["ok"] and r["files"] == ["fort"], (e._result, r))
host.files = [os.path.join(SITE, "mini.png")]; c = e.tags_cover(); check("image choisie, montrée", c["ok"] and c["cover"].startswith("data:image/jpeg"))
r = e.tags_save(0, " Nouveau titre ", "Artiste été"); t = e.tags_read(); check("titre, artiste et pochette changés", r["ok"] and (t["title"], t["artist"]) == ("Nouveau titre", "Artiste été") and t["cover"], (r, t["title"], t["artist"]))
e.tags_save(0, "Encore", ""); t = e.tags_read(); check("case vide : info effacée, pochette gardée", (t["title"], t["artist"]) == ("Encore", "") and t["cover"])
host.files = [os.path.join(SITE, "st.vtt")]; check("mauvaise image refusée", e.tags_cover()["ok"] is False); check("chanson disparue : refusé proprement", e.tags_save(5, "a", "b")["ok"] is False)
two = [os.path.join(SANDBOX, n + ".mp3") for n in ("une", "deux")]
for p in two: shutil.copy(q, p); media_edit.write_tags(p, os.path.basename(p), "Zoé")
e._last_dl_files = two[:1]; e.tags_read(); e._last_dl_files = two[1:]; e.tags_save(0, "Corrigé", "Zoé")       # un autre téléchargement finit, fiche ouverte
check("un téléchargement fini entre-temps : la bonne chanson est corrigée", [media_edit.read_tags(p)[0] for p in two] == ["Corrigé", "deux.mp3"], [media_edit.read_tags(p)[0] for p in two])
check("et la liste de la fiche ne change pas non plus", e.tags_read(0)["files"] == ["une"]); check("fiche rouverte : les nouvelles chansons", e.tags_read()["files"] == ["deux"])
d = folder("infos m4a"); get(B + "doux.m4a", "fmt_m4a"); host.files = [os.path.join(SITE, "mini.png")]; e.tags_read(); e.tags_cover(); e.tags_save(0, "Titre", "Artiste"); t = e.tags_read(); check("pareil en M4A", (t["title"], t["artist"]) == ("Titre", "Artiste") and t["cover"])
get(B + "film.mp4"); check("pas de bouton pour une vidéo", e._result["songs"] == 0)

# ── Compatible partout ──
from mediagrabber_app.engine import ytdlp_tools as tools
F = lambda i, h=None, v="none", a="none", **k: {"format_id": i, "ext": "mp4", "protocol": "https", "url": "u", "height": h, "vcodec": v, "acodec": a, "filesize": (h or 100) * 1000, **k}
YT = [F("18", 360, "avc1.42001E", "mp4a.40.2"), F("aac", a="mp4a.40.2", language="fr"), F("aac-en", a="mp4a.40.2", language="en"), F("opus", a="opus", language="fr", quality=9), F("opus-de", a="opus", language="de"),
      *[F(f"avc{h}", h, "avc1.640028") for h in (480, 720, 1080)], *[F(f"av1{h}", h, "av01.0.08M.08") for h in (480, 720, 1080, 1440, 2160)]]
def pick(sel, fmts):
    with tools.yt_dlp.YoutubeDL({"quiet": True}) as y:
        fs = [dict(f) for f in fmts]; info = {"id": "x", "formats": fs}; y.sort_formats(info); return next(iter(y.build_format_selector(sel)({"formats": info["formats"], "has_merged_format": True, "incomplete_formats": False})), {}).get("format_id")
key = core.FORMATS_DATA; easy = lambda k, f, on=True: pick(media_info.format_for(key[k], on), f)
check("sans l'option : rien ne change", all(media_info.format_for(v) == v["format"] for v in key.values()) and easy("fmt_mp4_best", YT, False).startswith("av12160"), easy("fmt_mp4_best", YT, False))
r = [easy(k, YT) for k in ("fmt_mp4_best", "fmt_mp4_1440", "fmt_mp4_1080", "fmt_mp4_720", "fmt_mp4_480")]
check("avec : image et son lus partout, à la bonne hauteur", [x.split("+")[0] for x in r] == ["avc1080", "avc1080", "avc1080", "avc720", "avc480"] and all("+aac" in x for x in r), r)
check("le son seul ne change pas", all(media_info.format_for(v, True) == v["format"] for v in key.values() if v.get("audio_only")))
check("aucun format lu partout : celui d'avant", easy("fmt_mp4_720", [F("v", 720, "vp9"), F("o", a="opus")]) == "v+o"); check("site qui ne dit rien : pareil", easy("fmt_mp4_720", [F("x", 720, None, None)]) == "x")
check("jamais plus grand que demandé", easy("fmt_mp4_480", [F("h1080", 1080, "h264", "aac"), F("v480", 480, "vp9", "opus")]) == "v480")
check("TikTok : H.264 plutôt que H.265", easy("fmt_mp4_best", [F("n", 1080, "h265", "aac"), F("a", 720, "h264", "aac")]) == "a")
check("la langue demandée passe avant", pick(tools.in_language(key["fmt_mp4_720"], "de", True), YT) == "avc720+opus-de" and pick(tools.in_language(key["fmt_mp4_720"], "en", True), YT) == "avc720+aac-en")
HLS = [{**f, "protocol": "m3u8_native"} for f in YT]; clip = lambda k: pick(tools._clip_stream(key[k], None, True)[0], HLS).split("+")[0]
check("extrait : pas de 4K refaite", clip("fmt_mp4_best") == clip("fmt_mp4_1440") == "avc1080" and "yuv420p" in tools._clip_stream(key["fmt_mp4_720"], None, True)[1]["ffmpeg_o"], (clip("fmt_mp4_best"), clip("fmt_mp4_1440")))
with tools.yt_dlp.YoutubeDL({"quiet": True}) as y: q = media_info.quality_summary({"formats": YT, "duration": 60}, y)
check("la fiche dit la vraie qualité", media_info.estimate(q, "fmt_mp4_1440", True)[::2] == ("1080p", "1440p") and media_info.estimate(q, "fmt_mp4_1440")[::2] == ("1440p", None), q)
U = B + "film.mp4"; ck = downloads.cache_key(U); e._info_cache[ck] = {"title": "Film", "duration": 6, "langs": [], "q": q}
a = e.preview(U); e.set_option("plays_everywhere", True); b = e.preview(U)
check("et change avec le réglage", (a["best"], a["everywhere"], b["best"], b["everywhere"]) == ("2160p", False, "1080p", True), (a["best"], b["best"]))
old = {k: v for k, v in q.items() if k != "easy"}; e._info_cache[ck]["q"] = old; asked = []; fetch = e._fetch_info; e._fetch_info = lambda u: asked.append(u); e.preview(U); e._fetch_info = fetch
e._item = {"everywhere": True}; check("aperçu d'avant l'option : relu", asked == [U] and e._expected_size(U, key["fmt_mp4_720"]) == 0, asked); del e._info_cache[ck]
e.set_option("plays_everywhere", False); d = folder("partout"); get(U); get(U); one = sorted(os.listdir(d)); e.set_option("plays_everywhere", True); get(U); two = sorted(os.listdir(d)); get(U)
check("option changée : la vidéo est reprise, à côté", one == ["film.mp4"] and two == ["film (2).mp4", "film.mp4"] and sorted(os.listdir(d)) == two, (one, two, os.listdir(d)))
ff("-i", os.path.join(SITE, "film.mp4"), "-c:v", "libvpx-vp9", "-cpu-used", "8", "-c:a", "libopus", os.path.join(SITE, "vp9.webm")); real = worker_ytdlp.reads_everywhere
worker_ytdlp.reads_everywhere = lambda i: False; e._log_lines.clear(); get(B + "vp9.webm"); worker_ytdlp.reads_everywhere = real; check("pas trouvé : l'app le dit", e._queue[-1]["status"] == "done" and e.t("log_plays_no") in e._log_lines, e._log_lines)
check("reconnaître ce qui se lit partout", media_info.reads_everywhere({"requested_formats": [YT[5], YT[1]]}) and not media_info.reads_everywhere({"requested_formats": [YT[5], YT[3]]}) and not media_info.reads_everywhere(YT[-1]) and media_info.reads_everywhere({"vcodec": None}))
item, _ = e._make_item(U, "fmt_mp4_720", None); e.set_option("plays_everywhere", False); check("choix figé à l'ajout", item["everywhere"] is True)

# ── Place sur le disque ──
Usage = namedtuple("usage", "total used free"); disk = shutil.disk_usage; G = 1024 ** 3
fmt = core.FORMATS_DATA["fmt_mp4_best"]; info = {"duration": 100, "requested_formats": [{"filesize": 3 * G}, {"filesize": G}]}
need = media_info.space_needed(info, fmt)
check("image et son : place comptée deux fois", need == 8 * G and media_info.space_needed(info, fmt, (50, 100)) == 4 * G, need)
downloads.shutil.disk_usage = lambda f: Usage(9 * G, 0, 5 * G)
class Item(dict): pass
from mediagrabber_app.engine.ytdlp_tools import NoRoom
try: e._item = {}; e._check_room(d, info, fmt); r = ""
except NoRoom as x: r = str(x)
check("refus clair, avant de commencer", "8.0 Go" in r and "5.0 Go" in r, r)
downloads.shutil.disk_usage = lambda f: Usage(9 * G, 0, 10 * 1024 ** 2); d = folder("plein")
st = get(B + "film.mp4"); check("disque plein : échec expliqué, rien d'écrit", st == "error" and e._queue[-1]["error"]["text"].startswith("Pas assez de place") and not os.listdir(d), (st, e._queue[-1].get("error"), os.listdir(d)))
size = os.path.getsize(os.path.join(SITE, "film.mp4")); real_need = downloads.space_needed; downloads.space_needed = lambda *a: 3 * G; downloads.shutil.disk_usage = lambda f: Usage(9 * G, 0, G)
st = get(B + "autre.mp4"); check("vidéo trop grosse : même message, dans un vrai téléchargement", st == "error" and "3.0 Go" in e._queue[-1]["error"]["text"] and not os.listdir(d), (st, e._queue[-1].get("error"), os.listdir(d)))
deezer.fetch_tracks = lambda *a: ([("A", f"Titre {i}", "", 6, "", str(i)) for i in range(4)], "Ma liste"); deezer.find_on_youtube = lambda *a: (B + "film.mp4", "essai")
st = get("https://www.deezer.com/playlist/1", "fmt_mp3_320"); check("Deezer : la liste s'arrête et le dit", st == "error" and "3.0 Go" in e._queue[-1]["error"]["text"], (st, e._queue[-1].get("error")))
downloads.space_needed = real_need; downloads.shutil.disk_usage = disk
e._save_config(playlist_sync=False); d = folder("deezer"); st = get("https://www.deezer.com/playlist/1", "fmt_mp3_320"); check("Deezer marche toujours", st == "done" and len(os.listdir(os.path.join(d, "Ma liste"))) == 4, st)
d = folder("deezer video"); st = get("https://www.deezer.com/playlist/1"); check("Deezer en vidéo aussi", st == "done" and len(os.listdir(os.path.join(d, "Ma liste"))) == 4, st)

# ── Veille ──
host.up.clear(); get(B + "film.mp4"); check("sans l'option, la veille reste permise", True not in host.up, host.up)
e.set_option("keep_awake", True); host.up.clear(); get(B + "autre.mp4"); check("avec : empêchée, puis permise à la fin", host.up[0] is True and host.up[-1] is False, host.up); e.set_option("keep_awake", False)
from mediagrabber_app.window import power
power.awake(True); power.awake(False); check("la vraie commande répond", True)

# ── Extinction ──
downloads.OFF_DELAY = 1
check("jamais demandée d'avance", e._queue_state()["off"] is False)
get(B + "film.mp4"); time.sleep(1.6); check("sans l'option, rien ne s'éteint", host.off == 0)
e.off_set(True); check("permission demandée d'avance (Mac)", host.asked); get(B + "film.mp4"); check("à la fin : une fois, après le délai", wait(lambda: host.off == 1, 4) and ("off", 1) in events, host.off); check("et oubliée ensuite", e._off_after is False)
e.off_set(True); events.clear(); get(B + "film.mp4"); wait(lambda: ("off", 1) in events, 3); e.off_cancel(); time.sleep(1.6); check("annulée à temps", host.off == 1)
e.off_set(True); events.clear(); get(B + "film.mp4"); wait(lambda: ("off", 1) in events, 3); e._is_downloading = True; time.sleep(1.6); e._is_downloading = False; check("un nouveau téléchargement l'annule", host.off == 1)
e.off_set(True); get(B + "film.mp4") if False else e.queue_start(); e.set_format("fmt_mp4_best"); e.add(B + "autre.mp4"); e.cancel(); wait(); time.sleep(1.8); check("arrêté par l'utilisateur : pas d'extinction", host.off == 1 and e._off_after is False, host.off)

# ── Écouter, thème ──
r = e.listen(B + "fort.mp3"); check("dix secondes de son", r["ok"] and r["sound"].startswith("data:audio/mpeg;base64,"), str(r)[:200]); r = e.listen(B + "rien.mp3"); check("lien mort : message", r["ok"] is False and r["text"] == e.t("listen_fail"), r)
e.set_option("appearance", "auto"); s = e.settings(); host.dark = False; s2 = e.settings(); check("thème automatique : suit le système", s["appearance"] == "auto" and s["dark"] is True and s2["dark"] is False)
check("thèmes fixes", e.set_option("appearance", "dark")["dark"] is True and e.set_option("appearance", "light")["dark"] is False)

e.close(); srv.shutdown(); shutil.rmtree(SANDBOX, ignore_errors=True)
print(f"\nRESULTAT: {'TOUT OK' if not bad else f'{bad} ECHEC(S)'}"); os._exit(1 if bad else 0)
