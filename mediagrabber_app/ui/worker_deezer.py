"""Téléchargement Deezer : Deezer Direct (cookie ARL) puis repli YouTube Music."""

import concurrent.futures
import os
import threading

import yt_dlp
from yt_dlp.utils import DownloadCancelled

from .. import deezer as dz
from .. import lyrics
from ..logs import log
from ..paths import MEDIA_EXTS, ffmpeg_location
from ..utils import safe_name, send_notification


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
        # Toute exception imprévue remettait l'UI dans un état bloqué
        # (bouton "Annuler" permanent) : le finally garantit la remise à zéro.
        try:
            self._deezer_run(url, fmt_label, fmt)
        except Exception as e:
            log.exception("Erreur inattendue (Deezer) sur %s", url)
            self.after(0, self._log, self.t("log_deezer_unexpected").format(msg=e))
            self.after(0, self._set_status, self.t("error"), "#e74c3c")
        finally:
            self.after(0, self._end_dl)

    def _deezer_run(self, url, fmt_label, fmt):
        if dz.is_short_link(url):
            self.after(0, self._log, self.t("log_deezer_resolve"))
            resolved = dz.resolve_short_link(url)
            if dz.is_short_link(resolved):
                self.after(0, self._log, self.t("log_deezer_resolve_fail"))
                self.after(0, self._log, self.t("log_deezer_resolve_hint"))
                self.after(0, self._set_status, self.t("log_deezer_paste_full"), "#e74c3c")
                return
            url = resolved
            self.after(0, self._log, self.t("log_deezer_resolved").format(url=url))

        self.after(0, self._set_status, self.t("deezer_fetching"), "#f0a500")
        logged_total = [False]
        def _on_page(done, total):
            if not logged_total[0]:
                logged_total[0] = True
                self.after(0, self._log, self.t("log_deezer_pagination").format(total=total))
            self.after(0, self._log, self.t("log_deezer_pagination2").format(done=done, total=total))
        tracks, collection = dz.fetch_tracks(url, _on_page)

        if not tracks:
            self.after(0, self._log, self.t('log_error').format(msg=self.t('deezer_not_found')))
            self.after(0, self._set_status, self.t("error"), "#e74c3c")
            return

        total = len(tracks)
        self.after(0, self._log, self.t("log_deezer_tracks").format(n=total))
        ext = fmt["ext"]; is_audio = fmt.get("audio_only", False)

        # Sous-dossier au nom de la playlist/album (si plus d'une piste)
        out_folder = self._out_folder
        playlist_name = safe_name(collection)
        if total > 1 and playlist_name:
            out_folder = os.path.join(self._out_folder, playlist_name)
            os.makedirs(out_folder, exist_ok=True)
            self.after(0, self._log, self.t("log_folder").format(name=playlist_name))

        # ── Deezer Direct : session + pré-chargement des tokens par lots de 50 ──
        arl = self._get_secret("deezer_arl").strip()
        lic = csrf = None
        use_direct = bool(arl) and dz.HAS_DEEZER_DIRECT
        track_data_map = {}
        if use_direct:
            try:
                self.after(0, self._log, self.t("log_deezer_connect"))
                master, lic, csrf = dz.session(arl)
                self.after(0, self._log, self.t("log_deezer_connected"))
                all_ids = [tid for (*_, tid) in tracks if tid]
                for start in range(0, len(all_ids), 50):
                    try:
                        for row in dz.track_data_batch(master, csrf, all_ids[start:start + 50]):
                            if row.get("SNG_ID"):
                                track_data_map[str(row["SNG_ID"])] = row
                    except Exception as e:
                        self.after(0, self._log, self.t("log_deezer_batch_skip").format(msg=e))
                self.after(0, self._log, self.t("log_deezer_tokens").format(n=f"{len(track_data_map)}/{len(all_ids)}"))
            except Exception as e:
                self.after(0, self._log, self.t("log_deezer_fallback_connect").format(msg=e))
                use_direct = False

        yt_fallback = self._config.get("deezer_yt_fallback", True)
        lock = threading.Lock()
        ok_count = [0]
        skipped = []
        produced = []
        done_count = [0]

        sync = self._config.get("playlist_sync", True)
        want_lyrics = self._config.get("lyrics", True)
        already = [0]

        def _skip(name):
            with lock: skipped.append(name)

        def _existing(name):
            """Fichier déjà téléchargé pour cette piste (synchro), ou None."""
            base = os.path.join(out_folder, safe_name(name, 150))
            return next((base + e for e in MEDIA_EXTS if os.path.isfile(base + e)), None)

        def _lyrics(path, artist, title, album, duration):
            if not want_lyrics or not path.lower().endswith((".mp3", ".m4a", ".flac", ".wav", ".ogg", ".opus")):
                return
            try:
                ok = lyrics.add_to_file(path, artist, title, album, duration)
                self.after(0, self._log, self.t("log_lyrics_ok" if ok else "log_lyrics_none"))
            except Exception as e:
                log.warning("Paroles : %s", e)

        def _success(path, name, track_url, fmt_txt):
            with lock:
                ok_count[0] += 1
                produced.append(path)
            self._history_add(name, track_url, fmt_txt, out_folder)
            self.after(0, self._log, self.t("log_deezer_done").format(query=name))

        def _direct(i, artist, title, cover_url, track_id, name, d):
            """PATH A : Deezer Direct. Lève une exception si la piste n'est pas disponible."""
            td = track_data_map.get(str(track_id)) or dz.track_data(dz.make_opener(arl), csrf, track_id)
            tok = td.get("TRACK_TOKEN", ""); sng = str(td.get("SNG_ID", ""))
            if not tok or not sng:
                raise ValueError("TRACK_TOKEN or SNG_ID missing")
            opener = dz.make_opener(arl)   # un opener par thread
            cdn = quality = None
            for q in ("MP3_320", "MP3_128"):
                try:
                    cdn = dz.cdn_url(opener, lic, tok, q); quality = q; break
                except Exception:
                    continue
            if not cdn:
                raise ValueError("Aucun format CDN disponible")
            out_mp3 = os.path.join(out_folder, safe_name(name, 150) + ".mp3")
            self.after(0, self._log, self.t("log_deezer_streaming").format(fmt=quality))
            try:
                dz.stream_decrypt(opener, cdn, dz.calc_key(sng), out_mp3,
                                  on_progress=lambda p: self.after(0, self._progress.set, (d - 1) / total + p / total),
                                  cancel_event=self._cancel_event)
            except BaseException:
                # Avant : un MP3 à moitié écrit restait sur le disque
                try: os.remove(out_mp3)
                except OSError: pass
                raise
            try:
                _tag_mp3(out_mp3, artist, title, td.get("ALB_TITLE", ""), dz.download_cover(cover_url) if cover_url else None)
                self.after(0, self._log, self.t("log_deezer_tags_ok"))
            except Exception as e:
                self.after(0, self._log, self.t("log_deezer_tags_skip").format(msg=e))
            _lyrics(out_mp3, artist, title, td.get("ALB_TITLE", ""), td.get("DURATION") and int(td["DURATION"]) or 0)
            _success(out_mp3, name, f"https://www.deezer.com/track/{track_id}", f"{quality} (Deezer)")

        def _youtube(i, artist, title, cover_url, duration, isrc, name):
            """PATH B : recherche de la piste sur YouTube Music."""
            self.after(0, self._log, f"    {self.t('deezer_search')} {name}")
            best_url, source = dz.find_on_youtube(artist, title, duration, isrc)
            if best_url is None:
                _skip(name)
                self.after(0, self._log, self.t("log_deezer_skip_ytm").format(query=name))
                return
            self.after(0, self._log, f"    [{source}] {best_url[:60]}")
            files = []
            def hook(dd):
                if self._cancel_event.is_set(): raise DownloadCancelled("__CANCEL__")
                if dd["status"] == "downloading":
                    self.after(0, self._speed_tick, dd.get("speed") or 0)
            opts = {
                "format": fmt["format"],
                # "%" doublé : sinon un titre comme "100% Pure" cassait le modèle yt-dlp
                "outtmpl": os.path.join(out_folder, safe_name(name, 150).replace("%", "%%") + ".%(ext)s"),
                "quiet": True, "no_warnings": True, "noplaylist": True,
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
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([best_url])
            if not files:
                raise ValueError(self.t("log_no_file"))
            path = files[-1]
            if path.lower().endswith(".mp3"):
                try:
                    _tag_mp3(path, artist, title, "", dz.download_cover(cover_url) if cover_url else None)
                    self.after(0, self._log, self.t("log_deezer_cover_ok"))
                except Exception as e:
                    self.after(0, self._log, self.t("log_deezer_cover_skip").format(msg=e))
            _lyrics(path, artist, title, "", duration)
            _success(path, name, best_url, fmt_label)

        def _process_track(item):
            i, (artist, title, cover_url, duration, isrc, track_id) = item
            if self._cancel_event.is_set():
                return
            name = f"{artist} - {title}" if artist else title
            with lock:
                done_count[0] += 1; d = done_count[0]
            if d == 1 or d % 10 == 0 or d == total:
                self.after(0, self._log, f"  [{d}/{total}] {name}")
            self.after(0, self._set_status, f"[{d}/{total}] {name[:60]}", "#f0a500")
            self.after(0, self._progress.set, (d - 1) / total)

            # Synchro : piste déjà dans le dossier -> on passe (seuls les nouveaux titres)
            if sync and _existing(name):
                with lock: already[0] += 1
                return

            if use_direct and track_id:
                try:
                    return _direct(i, artist, title, cover_url, track_id, name, d)
                except dz.Cancelled:
                    return
                except Exception as e:
                    if not yt_fallback:
                        self.after(0, self._log, self.t("log_deezer_skip_direct").format(msg=e))
                        _skip(name); return
                    self.after(0, self._log, self.t("log_deezer_fallback").format(msg=e))
            try:
                _youtube(i, artist, title, cover_url, duration, isrc, name)
            except Exception as e:
                if self._cancel_event.is_set(): return
                # Avant : ces pistes n'apparaissaient pas dans pistes_manquantes.txt
                _skip(name)
                self.after(0, self._log, f"    SKIP: {str(e).splitlines()[-1][:80] if str(e) else '?'}")

        # ── Lancement parallèle ───────────────────────────────────────────────
        n_workers = max(1, min(int(self._config.get("deezer_parallel", 3)), 10))
        self.after(0, self._log, self.t("log_deezer_parallel").format(n=n_workers))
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
                    self.after(0, self._log, self.t("log_deezer_unexpected").format(msg=e))

        if self._cancel_event.is_set():
            self.after(0, self._log, "  " + self.t("log_deezer_cancel"))
            self.after(0, self._set_status, self.t("cancelled"), "#888")
            self._history_save()
            return

        self.after(0, self._progress.set, 1.0)
        if already[0]:
            self.after(0, self._log, self.t("log_sync_skipped").format(n=already[0]))
        if already[0] and not ok_count[0] and not skipped:
            # Tout était déjà là : ce n'est pas un échec
            self.after(0, self._log, "  " + self.t("log_sync_uptodate"))
            self.after(0, self._set_status, self.t("log_sync_uptodate"), "#2ecc71")
            self._finish_ok(out_folder, [])
            return
        self.after(0, self._log, self.t("log_deezer_done_final").format(ok=ok_count[0], total=total))
        if skipped:
            try:
                with open(os.path.join(out_folder, self.t("missing_tracks_file")), "w", encoding="utf-8") as f:
                    f.write(self.t("missing_tracks_header").format(n=len(skipped), total=total))
                    for s in skipped:
                        f.write(f"- {s}\n")
                self.after(0, self._log, self.t("log_deezer_missing").format(n=len(skipped)))
            except OSError:
                pass
        if not ok_count[0]:
            self.after(0, self._set_status, self.t("error"), "#e74c3c")
            self._history_save()
            return
        self.after(0, self._set_status, self.t("done"), "#2ecc71")
        self._finish_ok(out_folder, produced)
        self._history_save()
        send_notification("MediaGrabber", f"{self.t('notif_done')} ({ok_count[0]}/{total})")
