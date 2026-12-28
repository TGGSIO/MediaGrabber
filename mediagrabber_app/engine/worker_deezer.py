"""Liens Deezer : chaque piste est retrouvée et téléchargée depuis YouTube Music."""

import concurrent.futures
import itertools
import os
import threading
import time

from .. import deezer as dz
from .. import lyrics
from ..logs import log
from ..media_info import format_for
from ..paths import ffmpeg_location
from ..utils import safe_name, send_notification
from .downloads import EVERYWHERE


def _tag_mp3(path, artist, title, album, cover_bytes):
    from mutagen.id3 import ID3, TIT2, TPE1, TALB, APIC, ID3NoHeaderError
    try:    tags = ID3(path)
    except ID3NoHeaderError: tags = ID3()
    if artist: tags["TPE1"] = TPE1(encoding=3, text=artist)
    if title:  tags["TIT2"] = TIT2(encoding=3, text=title)
    if album:  tags["TALB"] = TALB(encoding=3, text=album)
    if cover_bytes:
        tags.delall("APIC")
        tags.add(APIC(encoding=3, mime="image/jpeg", type=3, desc="Cover", data=cover_bytes))
    tags.save(path, v2_version=3)


class DeezerWorkerMixin:

    def _deezer_worker(self, url, fmt_label, fmt):
        try:
            self._deezer_run(url, fmt_label, fmt)
        except Exception as e:
            log.exception("Erreur inattendue (Deezer) sur %s", url)
            self._fail(str(e)); self._history_save()

    def _deezer_run(self, url, fmt_label, fmt):
        if dz.is_short_link(url):
            self._log(self.t("dz_resolve"))
            resolved = dz.resolve_short_link(url)
            if dz.is_short_link(resolved):
                self._fail(self.t("dz_resolve_fail")); return
            url = resolved
            self._log(self.t("dz_resolved").format(url=url))

        self._set_status(self.t("w_deezer"))
        try:
            tracks, collection = dz.fetch_tracks(
                url, lambda done, total: self._log(self.t("dz_page").format(done=done, total=total)))
        except ConnectionError as e:
            log.warning("%s : %s", e, url); tracks = []
        if not tracks:
            self._fail(self.t("dz_none")); return

        total = len(tracks)
        self._log(self.t("dz_tracks").format(n=total))
        ext = fmt["ext"]; is_audio = fmt.get("audio_only", False)

        # Sous-dossier au nom de la playlist/album (si plus d'une piste)
        out_folder = self._out_folder
        playlist_name = safe_name(collection)
        if total > 1 and playlist_name:
            out_folder = os.path.join(self._out_folder, playlist_name)
            os.makedirs(out_folder, exist_ok=True)
            self._log(self.t("log_folder").format(name=playlist_name))

        lock = threading.Lock()
        ok_count = [0]
        skipped = []
        produced = []
        done_count = [0]; finished = [0]; last_ui = [0.0]; last_save = [time.monotonic()]

        sync = self._config.get("playlist_sync", True)
        want_lyrics = self._config.get("lyrics", True)
        already = [0]
        speeds = {}          # une vitesse par piste : la courbe montre le total

        def _skip(name):
            with lock: skipped.append(name)

        exts = (f".{ext}",) if is_audio else (".mp4", ".mkv", ".webm")
        started = set(); last_error = [""]; no_room = [""]
        level = self._config.get("same_volume", False)
        everywhere = bool(self._item.get("everywhere")) and not is_audio; mark = EVERYWHERE if everywhere else ""

        def _existing(name):
            """Fichier déjà téléchargé pour cette piste (synchro) dans ce format, ou None."""
            base = os.path.join(out_folder, safe_name(name, 150))
            return next((base + e for e in exts if os.path.isfile(base + e)), None)

        def _lyrics(path, artist, title, album, duration):
            if not want_lyrics or not path.lower().endswith((".mp3", ".m4a", ".flac", ".wav", ".ogg", ".opus")):
                return
            try:
                ok = lyrics.add_to_file(path, artist, title, album, duration)
                self._log(self.t("log_lyrics_ok" if ok else "log_lyrics_none"))
            except Exception as e:
                log.warning("Paroles : %s", e)

        def _success(path, name, track_url, fmt_txt):
            with lock:
                ok_count[0] += 1
                produced.append(path)
                save = time.monotonic() - last_save[0] >= 10      # réécrire tout l'historique à chaque chanson ralentissait les longues listes
                if save: last_save[0] = time.monotonic()
            self._history_add(name, track_url, fmt_txt, out_folder, save=save, files={os.path.basename(path): track_url + mark})
            self._log(self.t("dz_ok").format(name=name))

        def _youtube(i, artist, title, cover_url, duration, isrc, name):
            """Recherche de la piste sur YouTube Music puis téléchargement."""
            from .ytdlp_tools import DownloadCancelled, _Inside, add_steps, retry_refused, yt_dlp
            self._log(self.t("dz_search").format(name=name))
            best_url, source = dz.find_on_youtube(artist, title, duration, isrc)
            if best_url is None:
                _skip(name)
                self._log(self.t("dz_notfound").format(name=name))
                return
            log.info("Deezer : %s -> [%s] %s", name, source, best_url)
            files = []; temp = self._item.setdefault("temp", set()); base = os.path.join(out_folder, safe_name(name, 150))
            def hook(dd):
                if self._cancel_event.is_set(): raise DownloadCancelled("__CANCEL__")
                with lock:
                    temp.update(p for p in (dd.get("tmpfilename"), dd.get("filename")) if p)
                    speeds[i] = (dd.get("speed") or 0) if dd["status"] == "downloading" else 0
                    now = time.monotonic(); show = now - last_ui[0] >= 0.25
                    if show: last_ui[0] = now
                    total_speed = sum(speeds.values())
                if show: self._set_progress(speed=total_speed)
            def look(info, *, incomplete=False):
                if not incomplete: self._check_room(out_folder, info, fmt)
            opts = {
                "format": format_for(fmt, everywhere), "match_filter": look,
                # "%" doublé : sinon un titre comme "100% Pure" cassait le modèle yt-dlp.
                # Nom provisoire : ce que yt-dlp efface après la conversion ne doit jamais être un fichier déjà là
                "outtmpl": base.replace("%", "%%") + " [%(id).20s].%(ext)s",
                "quiet": True, "no_warnings": True, "noprogress": True, "noplaylist": True,
                "progress_hooks": [hook], "post_hooks": [files.append],
                **self._ytdlp_cookie_opts(),
            }
            if self._speed_limit > 0: opts["ratelimit"] = self._speed_limit
            if ffmpeg_location(): opts["ffmpeg_location"] = ffmpeg_location()
            if is_audio:
                opts["postprocessors"] = [
                    {"key": "FFmpegExtractAudio", "preferredcodec": ext, "preferredquality": fmt.get("quality","0")},
                    {"key": "FFmpegMetadata", "add_metadata": True},
                ]
            else:
                opts["merge_output_format"] = "mp4"
            steps = opts.pop("postprocessors", []) if level else []
            with yt_dlp.YoutubeDL(opts) as ydl:
                retry_refused(ydl, self._cancel_event)
                add_steps(ydl, steps, level)
                if not is_audio: ydl.add_post_processor(_Inside(self))
                ydl.download([best_url])
            if not files:
                raise ValueError(self.t("log_no_file"))
            end = os.path.splitext(files[-1])[1]; path = base + end
            for n in itertools.count(2):        # sans synchro : jamais par-dessus un fichier qui n'est pas ce morceau
                if not os.path.exists(path) or self._same_file(path, best_url + mark, best_url, fmt_label, True): break
                path = f"{base} ({n}){end}"
            os.replace(files[-1], path)
            if path.lower().endswith(".mp3"):
                try:
                    _tag_mp3(path, artist, title, "", dz.download_cover(cover_url) if cover_url else None)
                except Exception as e:
                    self._log(self.t("dz_cover_no").format(msg=e))
            _lyrics(path, artist, title, "", duration)
            _success(path, name, best_url, fmt_label)

        def _process_track(item):
            i, (artist, title, cover_url, duration, isrc, track_id) = item
            if self._cancel_event.is_set():
                return
            name = f"{artist} - {title}" if artist else title
            if no_room[0]: return _skip(name)
            with lock:
                done_count[0] += 1; d = done_count[0]
            self._set_status(name); self._set_progress(index=d, count=total)

            try:
                # Synchro : piste déjà dans le dossier -> on passe (seuls les nouveaux titres)
                if (sync or self._item.get("resumed")) and _existing(name):
                    with lock: already[0] += 1
                    return
                key = os.path.normcase(safe_name(name, 150))
                with lock:
                    twice = key in started; started.add(key)
                if twice:           # deux fois dans la liste : deux téléchargements écriraient le même fichier
                    with lock: already[0] += 1
                    return
                _youtube(i, artist, title, cover_url, duration, isrc, name)
            except Exception as e:
                if self._cancel_event.is_set(): return
                _skip(name); last_error[0] = str(e)
                if type(e).__name__ == "NoRoom":
                    with lock: first = not no_room[0]; no_room[0] = self._room_text
                    if first: self._log(self._room_text)
                    return
                self._log(self.t("log_skip").format(msg=f"{name}, {str(e).splitlines()[-1][:80] if str(e) else '?'}"))
            finally:
                with lock:
                    speeds.pop(i, None); finished[0] += 1
                self._set_progress(value=finished[0] / total)

        # ── Lancement parallèle ───────────────────────────────────────────────
        n_workers = max(1, min(self._parallel(), 10))
        self._log(self.t("dz_parallel").format(n=n_workers))
        with concurrent.futures.ThreadPoolExecutor(max_workers=n_workers) as pool:
            futures = [pool.submit(_process_track, item) for item in enumerate(tracks)]
            for fut in concurrent.futures.as_completed(futures):
                if self._cancel_event.is_set():
                    # Les pistes pas encore démarrées sont abandonnées ; celles en
                    # cours s'arrêtent d'elles-mêmes (cancel_event vérifié en streaming)
                    for f in futures: f.cancel()
                    break
                try:
                    fut.result()
                except Exception as e:
                    self._log(self.t("log_error").format(msg=e))

        if self._cancel_event.is_set():
            self._say_stopped()
            self._history_save()
            return

        self._set_progress(value=1.0, speed=0)
        if already[0]:
            self._log(self.t("log_already").format(n=already[0]))
        if already[0] and not ok_count[0] and not skipped:
            # Tout était déjà là : ce n'est pas un échec
            self._log(self.t("log_uptodate")); self._set_status(self.t("log_uptodate"), "ok")
            self._finish_ok(out_folder, [])
            return
        self._log(self.t("dz_final").format(ok=ok_count[0], total=total))
        if skipped:
            name = self.t("missing_file")
            try:
                with open(os.path.join(out_folder, name), "w", encoding="utf-8") as f:
                    f.write(self.t("missing_header").format(n=len(skipped), total=total) + "\n\n")
                    f.writelines(f"- {s}\n" for s in skipped)
                self._log(self.t("dz_missing").format(n=len(skipped), file=name))
            except OSError:
                pass
        if not ok_count[0]:
            self._fail(no_room[0] or self.t("log_no_file"), None if no_room[0] else self._hint_for_error(last_error[0]))
            self._history_save()
            return
        self._set_status(self.t("st_done"), "ok")
        self._finish_ok(out_folder, produced)
        self._history_save()
        send_notification("MediaGrabber", f"{self.t('notif_done')} ({ok_count[0]}/{total})")
