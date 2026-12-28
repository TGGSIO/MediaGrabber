"""Ce que l'app ajoute à yt-dlp. À importer seulement au moment de s'en servir : c'est ce fichier qui charge yt-dlp."""

import os
import re
import subprocess
import threading
import time

from ..logs import log
from ..paths import NO_WINDOW
from ..ytdlp_update import load

yt_dlp = load()

from yt_dlp.downloader import external
from yt_dlp.networking.exceptions import HTTPError
from yt_dlp.postprocessor import ModifyChaptersPP, SponsorBlockPP, get_postprocessor
from yt_dlp.postprocessor.common import PostProcessor
from yt_dlp.utils import DownloadCancelled, DownloadError, ReExtractInfo


def in_language(fmt, lang):
    """Même choix de qualité, avec le son dans cette langue. Si elle manque, on garde le choix habituel."""
    own, limit = f"[language={lang}]", "".join(re.findall(r"\[height<=\d+\]", fmt["format"])[:1])
    if fmt.get("audio_only"):
        first = f"ba[ext=m4a]{own}/" if "m4a" in fmt["format"] else ""
        return f"{first}ba{own}/b{own}/{fmt['format']}"
    # « bv » (image seule) : une image qui a déjà un son empêcherait d'ajouter celui qu'on veut
    return f"bv{limit}+ba{own}/b{limit}{own}/bv+ba{own}/{fmt['format']}"


def _clip_stream(fmt, lang=None):
    """
    Extrait YouTube : (format, réglages ffmpeg). C'est ffmpeg qui lit la portion voulue, et YouTube lui refuse
    ou lui bloque au hasard les fichiers directs ; le flux de lecture (m3u8) passe toujours.
    S'il manque à la hauteur demandée, on prend celle du dessus, réduite.
    """
    hls = "[protocol*=m3u8]"; own = f"[language={lang}]" if lang else ""
    rest, bv, wv = (in_language(fmt, lang), "bv", "wv") if lang else (fmt["format"], "bv*", "wv*")
    if fmt.get("audio_only"):
        return f"ba{hls}{own}/{rest}", {}
    m = re.search(r"height<=(\d+)", fmt["format"])
    if not m:
        return f"{bv}{hls}+ba{hls}{own}/{rest}", {}
    h = m[1]; video = [f"{bv}{hls}[height={h}]", f"{wv}{hls}[height>{h}]", f"{bv}{hls}[height<{h}]"]
    return "/".join([f"{v}+ba{hls}{own}" for v in video] + [rest]), {"ffmpeg_o": ["-vf", f"scale=-2:'min({h},ih)'"]}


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
