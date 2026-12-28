"""Téléchargement yt-dlp (YouTube, TikTok, Twitch, +1000 sites)."""

import glob
import itertools
import os
import re
import subprocess
import sys
import threading
import time

from .. import lyrics
from ..logs import log
from ..i18n import FORMATS_DATA
from ..media_info import estimate, fmt_time, format_for, reads_everywhere
from ..paths import ffmpeg_location
from ..utils import cache_key, safe_name, send_notification, set_hidden
from ..ytdlp_update import load as yt_dlp
from .downloads import _PICTURES, EVERYWHERE, ranges
from .explore import lang3, subtitles_of


# Ce qu'on retient d'une vidéo reçue : de quoi trouver ses paroles et la reconnaître
_KEPT = ("id", "extractor_key", "webpage_url", "artist", "artists", "creator", "track", "album", "duration")
# Un nom de fichier trop long est refusé : 255 caractères sous Windows, 255 octets ailleurs (un caractère japonais en prend 3)
_TITLE = "%(title).110s" if sys.platform == "win32" else "%(title).180B"
_STREAM = re.compile(r"\.f[\w-]+\.\w+$")       # l'image ou le son seuls, avant d'être réunis
_EMPTY = 1024           # en octets : un extrait pris après la fin de la vidéo ne contient qu'un en-tête


def _stem(path):
    """« titre », que le morceau s'appelle titre.mp4.part ou titre.f140.m4a.part."""
    path = path.removesuffix(".part")
    return os.path.normcase(_STREAM.sub("", path) if _STREAM.search(path) else os.path.splitext(path)[0])


def _video_id(info, everywhere=False):
    """
    Reconnaît une vidéo d'une fois sur l'autre. Le numéro seul ne suffit pas : hors des grands sites, c'est le nom du fichier.
    « Compatible partout » compte aussi : sinon, une fois l'option changée, l'ancien fichier passait pour le bon.
    """
    return f"{cache_key(info.get('webpage_url'))}|{info.get('id')}{EVERYWHERE if everywhere else ''}"


class _SkipLogger:
    """Logger yt-dlp : n'affiche que les vraies erreurs, comptées comme pistes sautées."""

    def __init__(self, app, skip_count):
        self._app = app; self._skip_count = skip_count
        # Sans ignoreerrors, yt-dlp lève aussi l'erreur : _dl_worker l'affiche
        # déjà, la journaliser ici la faisait apparaître en double
        self.enabled = True
        self.last_error = ""

    def debug(self, msg): pass
    def warning(self, msg): pass

    def error(self, msg):
        msg_str = str(msg)
        # Erreurs de sous-titres (429, indisponibles) : pas de vrais échecs
        if "subtitle" in msg_str.lower() or not self.enabled:
            return
        self._skip_count[0] += 1
        short = msg_str.splitlines()[-1][:90] if msg_str else "?"
        self._app._log(self._app.t("log_skip").format(msg=short))
        self.last_error = msg_str


class YtdlpWorkerMixin:

    def _detect_playlist_folder(self, url, url_is_playlist):
        """
        Retourne le sous-dossier à créer pour une vraie playlist, sinon None.
        Une URL "watch?v=...&list=..." n'est PAS une playlist : YouTube attache
        un list= (Mix/Radio) à quasiment toutes les vidéos.
        """
        if not url_is_playlist:
            return None
        if cache_key(url) in self._lists:       # nom déjà lu par l'aperçu : inutile de relire toute la liste
            title = self._cached_info(url).get("title") or ""
            if title != "Playlist" and (name := safe_name(title.strip())): return name
        title = ""
        try:
            with yt_dlp().YoutubeDL({"quiet": True, "no_warnings": True, "extract_flat": True,
                                   **self._ytdlp_cookie_opts()}) as ydl:
                info = ydl.extract_info(url, download=False)
            if info and "entries" in info:
                title = info.get("title") or info.get("playlist_title") or info.get("playlist") or ""
        except Exception:
            return None
        name = safe_name(title.strip())
        return name or None

    def _add_lyrics_ytdlp(self, tracks):
        """
        Paroles pour les pistes dont YouTube connaît l'artiste et le titre
        (YouTube Music, chaînes "- Topic"). Les vidéos ordinaires sont ignorées.
        tracks : [(infos de yt-dlp, fichier)], pistes reçues avant une pause comprises.
        """
        for e, fp in tracks:
            if self._cancel_event.is_set():
                return
            artist = e.get("artist") or (e.get("artists") or [None])[0] or e.get("creator")
            track = e.get("track")
            if not (artist and track):
                continue
            try:
                ok = lyrics.add_to_file(fp, artist, track, e.get("album") or "", e.get("duration") or 0)
                self._log(self.t("log_lyrics_ok" if ok else "log_lyrics_none"))
            except Exception as ex:
                log.warning("Paroles : %s", ex)

    def _dl_worker(self, url, fmt_label, fmt, clip=None, items=None, lang=None):
        from .ytdlp_tools import (DownloadCancelled, DownloadError, NoRoom, _CutSponsors, _Inside, _Sponsors, _clip_stream,
                                  _WantedName, add_steps, in_language, retry_refused, subtitles_optional, yt_dlp)
        ext = fmt["ext"]; is_audio = fmt.get("audio_only", False)
        everywhere = bool(self._item.get("everywhere")) and not is_audio
        ctr = {"i": 0, "total": 1}
        last_ui = [0.0]; last_save = [0.0]
        skip_count = [0]
        tracks = self._item.setdefault("tracks", [])    # (infos, fichier) déjà reçus : gardés pendant une pause
        produced = [f for _, f in tracks]               # chemins finaux (après conversion), remplis par post_hooks
        got = {e.get("id") for e, _ in tracks}
        ctr["i"] = len(produced)
        seen = {}                                       # vidéo en cours, telle que yt-dlp la voit
        live = threading.Event()

        url_is_playlist = ("/playlist" in url.lower()) or ("/browse/" in url.lower()) or bool(items)
        out_folder = self._out_folder
        pl_name = self._detect_playlist_folder(url, url_is_playlist)
        if pl_name:
            out_folder = os.path.join(self._out_folder, pl_name)
            os.makedirs(out_folder, exist_ok=True)
            self._log(self.t("log_folder").format(name=pl_name))
        is_playlist = url_is_playlist
        several = not is_playlist and (self._cached_info(url).get("count") or 0) > 1      # page ou chaîne avec plusieurs vidéos
        names = {}                                      # fichiers choisis pendant ce téléchargement : à quelle vidéo ils sont
        temp = self._item.setdefault("temp", set())
        ours = self._item.setdefault("raw", [])         # noms déjà employés pour ce téléchargement : retrouvés après une pause

        def pick_name(info):
            """
            Jamais le fichier d'une autre vidéo, ni la même dans une autre qualité, ni un fichier de l'utilisateur :
            « titre (2) » dans ce cas. Avant, yt-dlp croyait le travail déjà fait, ou écrasait le fichier.
            """
            vid = _video_id(info, everywhere); info["mg_raw"] = ""
            # Morceaux d'un autre téléchargement en pause, au même titre : les reprendre mélangeait les deux vidéos
            with self._queue_lock:
                others = {_stem(p) for q in self._queue if q is not self._item and q["status"] != "done" for p in q.get("temp") or () if p.endswith(".part")}
            shared = lambda p: _stem(p) in others
            for n in itertools.count(1):
                info["mg_n"] = f" ({n})" if n > 1 else ""
                raw = ydl.prepare_filename(info); final = f"{os.path.splitext(raw)[0]}.{ext}" if is_audio else raw
                key = os.path.normcase(final)
                if key in names:
                    if names[key] == vid: break
                elif not is_audio and shared(raw): continue
                elif not os.path.exists(final) or self._same_file(final, vid, url, fmt_label, is_playlist): break
            names[key] = vid
            if not is_audio: return
            # Le son et sa pochette sortent de fichiers que yt-dlp efface ensuite : si la vidéo, ou une image de l'utilisateur,
            # porte déjà ce nom, on travaille sous un nom provisoire
            stem, raw_ext = os.path.splitext(raw)
            if stem not in ours and (shared(raw) or any(os.path.exists(stem + x) for x in (raw_ext, *_PICTURES))):
                info["mg_raw"] = ".son"; info["mg_want"] = final; stem += ".son"
            if stem not in ours: ours.append(stem)

        with_subs = self._subtitle_mode != "none" and not is_audio
        expected = 0 if clip or is_playlist else self._expected_size(url, fmt)
        cur = {"id": None, "before": 0, "best": 0.0}    # flux déjà reçus de l'élément en cours

        def look(info, *, incomplete=False):
            """Juste avant chaque vidéo. Rendre un texte la fait passer."""
            if info.get("id") in got: return "déjà reçue avant la pause"
            if incomplete: return None
            self._check_room(out_folder, info, fmt, clip)
            seen.clear(); seen.update({k: info.get(k) for k in _KEPT})
            if lang and lang not in [f.get("language") for f in info.get("requested_formats") or [info]]:
                self._log(self.t("log_lang_no"))
            if everywhere and not clip and not is_playlist and not reads_everywhere(info): self._log(self.t("log_plays_no"))
            if with_subs:
                info["requested_subtitles"] = subtitles_of(info, self._sub_lang(), self._subtitle_mode == "auto")
                if not info["requested_subtitles"] and not is_playlist: self._log(self.t("log_subs_no"))
            if not is_playlist and (info.get("n_entries") or 0) > 1 and "ignoreerrors" not in ydl.params:
                ydl.params["ignoreerrors"] = "only_download"; logger.enabled = True
            if info.get("is_live") and not live.is_set():
                info["title"] += time.strftime(":%S")     # relancé dans la même minute : un autre fichier
                live.set(); threading.Thread(target=self._live_watch, args=(live,), daemon=True, name="live").start()
            pick_name(info)
            return None

        def hook(d):
            if self._cancel_event.is_set(): raise DownloadCancelled("__CANCEL__")
            if live.is_set(): return                    # un direct a son propre affichage
            now = time.monotonic()
            # Taille de la playlist connue dès la 1re piste (avant : seulement à la fin,
            # la barre de progression d'une playlist dépassait donc 100%)
            inf = d.get("info_dict") or {}
            n = inf.get("n_entries") or inf.get("playlist_count")
            if n: ctr["total"] = max(ctr["total"], int(n))
            if inf.get("id") != cur["id"]:
                cur.update(id=inf.get("id"), before=0, best=0.0)
                if is_playlist and inf.get("title"): self._set_status(inf["title"])
            dl = d.get("downloaded_bytes") or 0
            tot = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            if d["status"] == "finished":
                cur["before"] += tot or dl      # image reçue, le son suit
                return
            if d["status"] != "downloading" or now - last_ui[0] < 0.25:
                return
            last_ui[0] = now
            # À effacer si l'élément est retiré de la file sans avoir abouti
            name = d.get("filename") or ""
            temp.update(p for p in (d.get("tmpfilename"), name if is_audio and not name.endswith("." + ext) or _STREAM.search(name) else "") if p)
            done = cur["before"] + dl
            # Taille totale connue d'avance (image + son) : la barre ne recule plus
            total = max(expected, cur["before"] + tot) if tot else 0
            if total: cur["best"] = max(cur["best"], min(done / total, 1.0))
            value = (ctr["i"] + cur["best"]) / max(ctr["total"], 1) if total or is_playlist else None
            spd = d.get("speed") or 0
            eta = (total - done) / spd if spd and total and not is_playlist else None
            if not is_playlist: self._set_status(self.t("w_download"))
            self._set_progress(value=None if value is None else min(value, 1.0), done=done, total=total,
                               speed=spd, eta=eta, index=ctr["i"] + 1 if is_playlist else 0,
                               count=ctr["total"] if is_playlist else 0)

        def pp_hook(d):
            if self._cancel_event.is_set(): raise DownloadCancelled("__CANCEL__")
            live.clear()
            if d.get("status") == "started" and not is_playlist:
                key = {"Merger": "w_assemble", "ExtractAudio": "w_audio"}.get(d.get("postprocessor"), "w_finish")
                self._set_status(self.t(key)); self._set_progress(value=None if is_audio else 1.0, speed=0, eta=None)

        def post_hook(filepath):
            # Appelé une fois par élément terminé (fusion / conversion comprises)
            produced.append(filepath); tracks.append((dict(seen), filepath)); temp.clear()
            ctr["i"] = len(produced)
            if is_playlist:
                # Une entrée d'historique par piste, sauvegarde JSON max toutes les 10 s
                song_title = os.path.splitext(os.path.basename(filepath))[0]
                now = time.monotonic()
                save = now - last_save[0] >= 10.0
                if save: last_save[0] = now
                self._history_add(song_title, url, fmt_label, out_folder, save=save, files={os.path.basename(filepath): _video_id(seen, everywhere)})
                n = len(produced)
                if n == 1 or n % 10 == 0:
                    self._log(f"{n}. {song_title[:70]}")

        logger = _SkipLogger(self, skip_count)
        named = f"{_TITLE} [{lang}]" if lang else _TITLE            # deux langues d'une même vidéo : deux fichiers
        def template(name):
            base = os.path.join(out_folder.replace("%", "%%"), name + "%(mg_n|)s%(mg_raw|)s")     # « % » doublé : un dossier « 100% » est permis
            return base + ".%(ext)s"
        opts = {"format": in_language(fmt, lang, everywhere) if lang else format_for(fmt, everywhere), "outtmpl": template(named),
                "match_filter": look,
                "progress_hooks": [hook], "post_hooks": [post_hook], "postprocessor_hooks": [pp_hook],
                "quiet": True, "no_warnings": True, "logger": logger,
                # Empêche yt-dlp de télécharger tout un Mix quand l'URL est "watch?v=...&list=..."
                "noplaylist": not url_is_playlist,
                **self._ytdlp_cookie_opts()}
        if is_playlist or several:
            # Une vidéo indisponible ne doit pas arrêter toute la playlist
            opts["ignoreerrors"] = "only_download"
        if items:
            opts["playlist_items"] = ranges(items)
            self._log(self.t("log_picked").format(n=len(items)))
        if self._speed_limit > 0: opts["ratelimit"] = self._speed_limit
        else: opts["concurrent_fragment_downloads"] = 4     # Twitch et les flux en morceaux : 4 à la fois
        if ffmpeg_location(): opts["ffmpeg_location"] = ffmpeg_location()
        if with_subs:
            opts["writesubtitles"] = True               # lesquels : choisis dans look(), vidéo par vidéo
            opts["writeautomaticsub"] = (self._subtitle_mode == "auto")
            opts["skip_unavailable_fragments"] = True
            # Un échec de sous-titres (429…) ne doit pas faire échouer la vidéo.
            # Si la vidéo elle-même échoue, post_hooks ne reçoit rien : c'est
            # détecté plus bas (produced vide), au lieu d'un faux "Terminé !".
            opts["ignoreerrors"] = True if not (is_playlist or several) else "only_download"
        if not is_audio:
            # Sous-titres écrits à côté, puis mis dans la vidéo par _Inside (pas FFmpegEmbedSubtitle,
            # qui plantait la vidéo entière quand les sous-titres échouaient)
            opts["merge_output_format"] = "mp4"
        else:
            opts["postprocessors"] = [
                {"key": "FFmpegExtractAudio", "preferredcodec": ext, "preferredquality": fmt.get("quality","0")},
                {"key": "FFmpegMetadata", "add_metadata": True},
            ]
            if ext != "wav":        # ce format n'a pas de place pour une pochette : yt-dlp échouait, le son pourtant enregistré
                opts["writethumbnail"] = True
                opts["postprocessors"].append({"key": "EmbedThumbnail"})

        # ── Synchro : un fichier "archive" (masqué) dans le dossier de la playlist
        # retient ce qui a déjà été téléchargé -> seuls les nouveaux titres sont
        # récupérés. Supprimer le dossier remet tout à zéro.
        archive = None
        if is_playlist and pl_name and self._config.get("playlist_sync", True):
            archive = os.path.join(out_folder, ".mediagrabber_archive.txt")
            # Des titres choisis un par un sont téléchargés même s'ils l'ont déjà été
            if not items: opts["download_archive"] = archive

        # ── Extrait : yt-dlp ne télécharge que la portion demandée
        if clip and not is_playlist:
            start, end = clip
            def _ranges(info_dict, _ydl):
                if start >= (info_dict.get("duration") or start + 1): raise ValueError(self.t("clip_invalid"))
                return [{"start_time": start, "end_time": end if end is not None else info_dict.get("duration")}]
            opts["download_ranges"] = _ranges
            opts["force_keyframes_at_cuts"] = True   # coupe précise (sinon décalée à l'image-clé)
            if re.match(r"https?://([\w-]+\.)*(youtube\.com|youtu\.be)/", url, re.I):
                opts["format"], opts["external_downloader_args"] = _clip_stream(fmt, lang, everywhere)
            tag = f"{fmt_time(start, '.')}-{fmt_time(end, '.') if end is not None else 'fin'}"
            opts["outtmpl"] = template(f"{named} [{tag}]")
            self._log(self.t("log_clip").format(
                start=fmt_time(start), end=fmt_time(end) if end is not None else self.t("log_clip_end")))

        # Un extrait a ses propres temps : ceux de SponsorBlock ne correspondraient plus
        sponsors = self._config.get("skip_sponsors", False) and not clip and self._ffmpeg
        level = self._config.get("same_volume", False)
        steps = opts.pop("postprocessors", []) if sponsors or level else []

        logger.enabled = "ignoreerrors" in opts
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                # Ce qui est déjà reçu sera compté de nouveau : la barre repart du même point
                retry_refused(ydl, self._cancel_event, lambda: cur.update(before=0))
                if with_subs: subtitles_optional(ydl, lambda: self._log(self.t("log_subs_no")))
                if is_audio: ydl.add_post_processor(_WantedName(), when="after_move")
                if sponsors: ydl.add_post_processor(_Sponsors(self), when="after_filter")
                add_steps(ydl, steps, level, _CutSponsors(self) if sponsors else None)
                if not is_audio and self._ffmpeg:
                    ydl.add_post_processor(_Inside(self, lang3(self._sub_lang()), self._config.get("keep_chapters", False), clip))
                info = ydl.extract_info(url, download=True)
            if self._cancel_event.is_set():
                raise DownloadCancelled("__CANCEL__")
            if archive:
                if items: self._archive_add(archive, tracks)
                set_hidden(archive)

            title = "?"
            if info and "entries" in info:
                ctr["total"] = max(ctr["total"], len([e for e in (info.get("entries") or []) if e]))
                title = info.get("title", "Playlist")
                self._log(self.t("log_playlist").format(n=ctr["total"]))
            elif info:
                title = info.get("title", "?")
                self._log(title)

            # Extrait demandé après la fin d'une vidéo dont la durée n'était pas connue
            if clip and not is_playlist and produced and os.path.getsize(produced[-1]) < _EMPTY:
                os.remove(produced[-1]); self._fail(self.t("clip_invalid"))
                return

            # Synchro : playlist lue correctement mais rien de nouveau -> pas une erreur
            if not produced and archive and info and "entries" in info and not skip_count[0]:
                self._log(self.t("log_uptodate"))
                self._set_status(self.t("log_uptodate"), "ok"); self._set_progress(value=1.0)
                self._finish_ok(out_folder, [])
                return

            # Un autre fichier présent dans le dossier ne suffit pas : il faut un fichier produit
            if not produced:
                self._fail(self.t("log_no_file"), self._hint_for_error(logger.last_error))
                return

            if is_audio and self._config.get("lyrics", True):
                self._set_status(self.t("w_lyrics"))
                self._add_lyrics_ytdlp(tracks)

            self._log(self.t("log_saved").format(folder=out_folder))
            if skip_count[0] > 0 and is_playlist:
                self._log(self.t("log_skipped_n").format(n=skip_count[0], total=ctr["total"]))
            self._set_status(self.t("st_done"), "ok"); self._set_progress(value=1.0)
            self._finish_ok(out_folder, produced)
            if not is_playlist:
                self._history_add(title, url, fmt_label, out_folder, save=False,
                                  files={os.path.basename(f): _video_id(e, everywhere) for e, f in tracks})
            self._history_save()
            send_notification("MediaGrabber", f"{self.t('notif_done')}\n{title[:60]}")
        except Exception as e:
            msg = str(e)
            if isinstance(e, NoRoom) or "No space left" in msg:
                self._fail(self._room_text if isinstance(e, NoRoom) else self.t("log_disk_full"))
            elif "__CANCEL__" in msg or isinstance(e, DownloadCancelled) or self._cancel_event.is_set():
                self._say_stopped()
                if clip and not is_playlist:        # un extrait interrompu ne peut pas être repris
                    for part in glob.glob(os.path.join(glob.escape(out_folder), f"*{glob.escape(f'[{tag}]')}*.part")):
                        try: os.remove(part)
                        except OSError: pass
            else:
                self._fail(msg.splitlines()[-1] if msg else self.t("error"), self._hint_for_error(msg))
                if not isinstance(e, DownloadError):
                    log.exception("Erreur inattendue (yt-dlp) sur %s", url)   # bug probable : trace complète
            if produced:
                self._history_save()   # garde les pistes déjà terminées d'une playlist
        finally:
            live.clear()

    # ── Directs ──────────────────────────────────────────────────────────────
    # C'est ffmpeg qui enregistre : yt-dlp ne dit rien pendant ce temps, on regarde donc le fichier grossir.

    @staticmethod
    def _tracked():
        tools = sys.modules.get(f"{__package__}.ytdlp_tools")       # pas encore chargé : ni extrait ni direct en cours
        return getattr(tools, "_Tracked", None)

    def _live_watch(self, live):
        self._set_status(self.t("w_live"))
        proc, before = None, 0
        while live.is_set() and not self._cancel_event.is_set():
            proc = self._tracked().running
            if proc and proc.poll() is None:
                try: size = os.path.getsize(proc.path)
                except OSError: size = 0
                self._set_progress(value=None, live=not proc.kept, done=size, speed=max(0, size - before) if before else 0,
                                   elapsed=time.monotonic() - proc.since)
                before = size
            self._cancel_event.wait(1)
        self._set_progress(live=False, elapsed=0, speed=0)

    def live_stop(self):
        """« Arrêter et garder » : le direct devient une vidéo normale."""
        proc = self._tracked() and self._tracked().running
        if not (proc and self._progress.get("live") and proc.poll() is None):
            return False
        self._set_status(self.t("w_finish")); self._set_progress(live=False, speed=0)
        proc.keep(); return True

    def _live_rescue(self):
        """L'app se ferme pendant un direct : ce qui est déjà enregistré reste lisible."""
        proc = self._tracked() and self._tracked().running
        if not (proc and self._progress.get("live") and proc.poll() is None): return
        self._cancel_event.set(); proc.keep()
        try: proc.wait(4)
        except subprocess.TimeoutExpired: proc.kill()
        # yt-dlp retire « .part » au même moment : on le laisse finir, puis on prend le fichier sous le nom qu'il porte
        end = time.monotonic() + 3
        while self._is_downloading and time.monotonic() < end: time.sleep(0.05)
        whole = proc.path.removesuffix(".part")
        for path in (whole, proc.path):
            try: os.replace(path, os.path.splitext(whole)[0] + ".ts"); return
            except OSError: continue
        log.warning("Direct interrompu : %s introuvable", proc.path)

    @classmethod
    def _kill_clip(cls):
        tracked = cls._tracked()
        if not tracked: return
        proc, tracked.running = tracked.running, None
        if proc and proc.poll() is None:
            try: proc.kill()
            except OSError: pass

    @staticmethod
    def _archive_add(archive, tracks):
        """Note les titres choisis à la main, pour que la synchro ne les reprenne pas plus tard."""
        try:
            with open(archive, encoding="utf-8") as f: known = set(f.read().splitlines())
        except OSError:
            known = set()
        new = [f"{e['extractor_key'].lower()} {e['id']}" for e, _ in tracks if e.get("extractor_key") and e.get("id")]
        new = [n for n in dict.fromkeys(new) if n not in known]
        if new:
            # Un fichier masqué refuse l'ouverture en écriture simple sous Windows, mais accepte l'ajout
            with open(archive, "a", encoding="utf-8") as f: f.write("\n".join(new) + "\n")

    def _expected_size(self, url, fmt):
        """Taille totale annoncée par l'aperçu (image + son), 0 si inconnue ou format converti."""
        q = self._cached_info(url).get("q")
        key = next((k for k, v in FORMATS_DATA.items() if v is fmt), None)
        if not q or not key or fmt.get("audio_only"):
            return 0
        everywhere = bool(self._item.get("everywhere"))
        if everywhere and "easy" not in q: return 0         # aperçu d'une ancienne version : la taille serait celle de l'autre format
        return estimate(q, key, everywhere)[1]
