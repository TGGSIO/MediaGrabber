"""Ce que l'app ajoute à yt-dlp. À importer seulement au moment de s'en servir : c'est ce fichier qui charge yt-dlp."""

import os
import re
import subprocess
import threading
import time
import urllib.request

from .. import media_edit
from ..logs import log
from ..media_info import easy_first, format_for
from ..paths import NO_WINDOW
from ..ytdlp_update import load

yt_dlp = load()

from yt_dlp.downloader import external
from yt_dlp.networking.exceptions import HTTPError
from yt_dlp.postprocessor import FFmpegExtractAudioPP, ModifyChaptersPP, SponsorBlockPP, get_postprocessor
from yt_dlp.postprocessor.common import PostProcessor
from yt_dlp.utils import DownloadCancelled, DownloadError, ReExtractInfo


class NoRoom(DownloadCancelled):
    """Pas assez de place sur le disque. Arrête tout de suite, même au milieu d'une playlist."""


def in_language(fmt, lang, everywhere=False):
    """Même choix de qualité, avec le son dans cette langue. Si elle manque, on garde le choix habituel."""
    own, limit = f"[language={lang}]", "".join(re.findall(r"\[height<=\d+\]", fmt["format"])[:1])
    if fmt.get("audio_only"):
        first = f"ba[ext=m4a]{own}/" if "m4a" in fmt["format"] else ""
        return f"{first}ba{own}/b{own}/{fmt['format']}"
    # « bv » (image seule) : une image qui a déjà un son empêcherait d'ajouter celui qu'on veut
    mine = f"bv{limit}+ba{own}/b{limit}{own}/bv+ba{own}"
    if everywhere: mine = f"{easy_first(mine)}/{mine}"          # la langue demandée passe avant le format
    return f"{mine}/{format_for(fmt, everywhere)}"


def _clip_stream(fmt, lang=None, everywhere=False):
    """
    Extrait YouTube : (format, réglages ffmpeg). C'est ffmpeg qui lit la portion voulue, et YouTube lui refuse
    ou lui bloque au hasard les fichiers directs ; le flux de lecture (m3u8) passe toujours.
    S'il manque à la hauteur demandée, on prend celle du dessus, réduite.
    ffmpeg refait l'image en H.264 : un extrait est déjà lu partout, sauf en 10 bits ou au-delà de 1080p.
    """
    hls = "[protocol*=m3u8]"; own = f"[language={lang}]" if lang else ""
    rest, bv, wv = (in_language(fmt, lang, everywhere), "bv", "wv") if lang else (format_for(fmt, everywhere), "bv*", "wv*")
    if fmt.get("audio_only"):
        return f"ba{hls}{own}/{rest}", {}
    m = re.search(r"height<=(\d+)", fmt["format"])
    plain = ["-pix_fmt", "yuv420p"] if everywhere else []
    if not m or everywhere and int(m[1]) > 1080:
        first = f"{bv}{hls}{m and f'[height<={m[1]}]' or ''}+ba{hls}{own}"
        return "/".join([easy_first(first)] * everywhere + [first, rest]), {"ffmpeg_o": plain} if plain else {}
    h = m[1]; video = [f"{bv}{hls}[height={h}]", f"{wv}{hls}[height>{h}]", f"{bv}{hls}[height<{h}]"]
    return "/".join([f"{v}+ba{hls}{own}" for v in video] + [rest]), {"ffmpeg_o": ["-vf", f"scale=-2:'min({h},ih)'", *plain]}


def subtitles_optional(ydl, refused):
    """Des sous-titres refusés (429…) ne font jamais perdre la vidéo : dans une playlist, yt-dlp la sautait sans rien dire."""
    def write(info, filename):
        keep = ydl.params.get("ignoreerrors"); ydl.params["ignoreerrors"] = True
        try: done = type(ydl)._write_subtitles(ydl, info, filename)
        finally: ydl.params["ignoreerrors"] = keep
        if info.get("requested_subtitles") and not done: refused()
        return done or []
    ydl._write_subtitles = write


def retry_refused(ydl, stop, again=lambda: None, tries=5):
    """
    YouTube refuse au hasard certaines visites (erreur 403) : tant qu'on garde les cookies anonymes qu'il vient de
    poser, tout reste refusé ; avec une visite neuve, ça passe. yt-dlp sait relire la vidéo et garder ce qui est déjà
    reçu : on le lui demande, sans déranger l'utilisateur. Les cookies venus du navigateur sont conservés.
    """
    done, own = {}, list(ydl.cookiejar)

    def dl(name, info, subtitle=False, test=False):
        try:
            return type(ydl).dl(ydl, name, info, subtitle, test)
        except HTTPError as e:
            key = info.get("id"); n = done.get(key, 0) + 1
            if e.status != 403 or subtitle or info.get("extractor_key") != "Youtube" or n > tries or stop.is_set():
                raise
            done[key] = n
            log.info("YouTube a refusé %s, nouvel essai %d/%d", key, n, tries)
            if stop.wait(1): raise DownloadCancelled("__CANCEL__") from e
            again()
            ydl.cookiejar.clear()
            for c in own: ydl.cookiejar.set_cookie(c)
            raise ReExtractInfo("refus 403", expected=True) from e

    ydl.dl = dl


class _Tracked(external.Popen):
    """
    Le ffmpeg qui reçoit un extrait ou un direct : yt-dlp l'attend sans regarder si on a annulé, il faut donc
    l'arrêter nous-mêmes.
    """
    running = None

    def __init__(self, args, *a, **k):
        super().__init__(args, *a, **k)
        self.path = str(args[-1]).removeprefix("file:"); self.since = time.monotonic(); self.kept = False
        _Tracked.running = self

    def keep(self):
        """Fin demandée : ffmpeg termine proprement son fichier. S'il attend le réseau, on le coupe : le fichier reste lisible."""
        if self.kept or self.poll() is not None: return
        self.kept = True
        try: self.stdin.write(b"q"); self.stdin.flush()
        except (OSError, ValueError, AttributeError): pass
        t = threading.Timer(12, self._cut); t.daemon = True; t.start()

    def _cut(self):
        if self.poll() is None:
            try: self.kill()
            except OSError: pass

    def wait(self, *a, **k):
        code = super().wait(*a, **k)
        return 0 if self.kept else code


external.Popen = _Tracked


class _WantedName(PostProcessor):
    """Son préparé sous un nom provisoire, parce que la vidéo du même nom était déjà là : il reprend le sien."""

    def run(self, info):
        want = info.get("mg_want")
        if want and info["filepath"] != want:
            os.replace(info["filepath"], want); info["filepath"] = want
        return [], info


class _Level(FFmpegExtractAudioPP):
    """Extrait le son, au même volume pour toutes les chansons. Si la mesure échoue, la chanson garde le sien."""

    @classmethod
    def pp_key(cls): return "ExtractAudio"

    def run_ffmpeg(self, path, out_path, codec, more_opts):
        if codec != "copy":         # sinon le son est repris tel quel : il est réglé juste après
            self._done = True
            try: af = media_edit.level_filter(path)
            except OSError: log.exception("Mesure du volume"); af = None
            if af: more_opts = [*more_opts, "-af", af]
        super().run_ffmpeg(path, out_path, codec, more_opts)

    def run(self, info):
        self._done = False
        files, info = super().run(info)
        if not self._done:
            try: media_edit.level_file(info["filepath"])
            except Exception: log.exception("Réglage du volume")
        return files, info


class _Inside(PostProcessor):
    """Met dans la vidéo ses sous-titres, ses chapitres et sa miniature. Rien de tout ça ne peut la faire échouer."""

    def __init__(self, app, lang="", chapters=False, clip=None):
        super().__init__(None); self._app, self._lang, self._chapters, self._clip = app, lang, chapters, clip

    def run(self, info):
        path = info["filepath"]
        if not path.lower().endswith(".mp4"): return [], info
        subs = [(self._lang, s["filepath"]) for s in (info.get("requested_subtitles") or {}).values()
                if s.get("filepath") and os.path.isfile(s["filepath"])]
        chapters = info.get("chapters") if self._chapters and not self._clip else None      # un extrait a ses propres temps
        if subs or chapters:
            try:
                media_edit.put_inside(path, subs, chapters, self._clip)
            except Exception:
                log.exception("Sous-titres et chapitres dans la vidéo")
                if subs: self._app._log(self._app.t("log_subs_beside"))
        if info.get("thumbnail"):
            try:
                with urllib.request.urlopen(info["thumbnail"], timeout=8) as r: raw = r.read()
                media_edit.put_cover(path, media_edit.as_jpeg(raw))
            except Exception as e:
                log.info("Miniature non ajoutée : %s", e)
        return [], info


def add_steps(ydl, steps, level=False, cut=None):
    """Étapes qui suivent le téléchargement. level : même volume. cut : coupe des sponsors, après le son mais avant les infos et la pochette."""
    pps = [(_Level if level and s["key"] == "FFmpegExtractAudio" else get_postprocessor(s["key"]))(
        ydl, **{k: v for k, v in s.items() if k != "key"}) for s in steps]
    if cut: pps.insert(1 if steps else 0, cut)
    for pp in pps: ydl.add_post_processor(pp)


class _Sponsors(SponsorBlockPP):
    """Passages sponsorisés signalés par SponsorBlock. S'il ne répond pas, la vidéo est gardée entière."""

    def __init__(self, app):
        super().__init__(None, categories=["sponsor"]); self._app = app

    def run(self, info):
        try:
            return super().run(info)
        except Exception as e:
            log.info("SponsorBlock : %s", e)
            self._app._log(self._app.t("log_sponsor_no"))
            info["sponsorblock_chapters"] = []
            return [], info


class _CutSponsors(ModifyChaptersPP):
    """Retire ces passages. Si la coupe échoue, la vidéo reste entière : ce n'est pas un échec du téléchargement."""

    def __init__(self, app):
        super().__init__(None, remove_sponsor_segments=["sponsor"]); self._app = app

    def _get_real_video_duration(self, filepath, fatal=True):      # yt-dlp voudrait ffprobe, qui n'est pas fourni
        r = subprocess.run([self.executable, "-hide_banner", "-i", filepath], capture_output=True,
                           **NO_WINDOW).stderr.decode("utf-8", "replace")
        h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r).groups()
        return int(h) * 3600 + int(m) * 60 + float(s)

    def run(self, info):
        n = len(info.get("sponsorblock_chapters") or [])
        if not n: return [], info
        before = info.get("duration"), info.get("chapters")
        try:
            files, info = super().run(info)
            if files: self._app._log(self._app.t("log_sponsor").format(n=n))
            return files, info
        except Exception:
            log.exception("Coupe des passages sponsorisés")
            info["duration"], info["chapters"] = before
            self._app._log(self._app.t("log_sponsor_fail"))
            return [], info
