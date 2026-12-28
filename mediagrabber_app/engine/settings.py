"""Réglages."""

import os
import platform
import shutil
import sys
import webbrowser

from .. import browser
from ..i18n import STRINGS, THEMES
from ..logs import LOG_DIR, build_report, log
from ..paths import INFO_CACHE, THUMB_DIR
from ..storage import get_cache_size_kb, protect
from ..utils import create_desktop_shortcut, is_installed_copy, open_in_explorer
from ..version import APP_NAME, VERSION
from .downloads import CLIP_DEFAULT

COOKIE_SOURCES = ("none", *(["safari"] if sys.platform == "darwin" else []), "firefox", "chrome", "edge", "brave", "opera", "vivaldi", "file")
SWITCHES = {"clipboard_watch": CLIP_DEFAULT, "playlist_sync": True, "lyrics": True, "auto_update": True,
            "skip_sponsors": False, "clip_view": False, "keep_awake": False, "same_volume": False, "edit_tags": False, "keep_chapters": False,
            "plays_everywhere": False}
# Seules pages que l'écran peut ouvrir dans le navigateur
LINKS = {"spotify": "https://developer.spotify.com/dashboard"}
MB = 1_048_576


class SettingsMixin:

    def settings(self):
        c = self._config
        path = c.get("cookies_file", ""); look = c.get("appearance")
        return {
            "lang": self._lang, "appearance": look if look in ("light", "auto") else "dark",
            "dark": self.host.system_dark() if look == "auto" else look != "light",
            "theme": c.get("theme") if c.get("theme") in THEMES else "blue",
            "format_key": self._current_format_key(), "out_folder": self._folder_name(self._out_folder),
            "subtitle_mode": self._subtitle_mode, "subtitle_lang": self._sub_lang(), "speed_limit": round(self._speed_limit / MB),
            **{k: bool(c.get(k, d)) for k, d in SWITCHES.items()},
            "cookies_source": c.get("cookies_source", "none"), "cookies_file": os.path.basename(path),
            "deezer_parallel": self._parallel(), "cache_kb": get_cache_size_kb(),
            "spotify_id": c.get("spotify_client_id", ""), "spotify_secret_set": bool(self._get_secret("spotify_client_secret")),
            "os": sys.platform, "versions": self._versions(), "update": self._update_state,
        }

    def _parallel(self):
        try: return max(1, min(int(self._config.get("deezer_parallel", 3)), 10))
        except (TypeError, ValueError): return 3

    def _sub_lang(self):
        """Langue des sous-titres : celle de l'app tant qu'aucune autre n'est choisie."""
        chosen = self._config.get("subtitle_lang")
        return chosen if chosen in STRINGS else self._lang

    def set_option(self, key, value):
        """Change un réglage simple. Une valeur hors liste est refusée."""
        if key in SWITCHES:
            self._save_config(**{key: bool(value)})
        elif key == "appearance" and value in ("light", "dark", "auto"):
            self._save_config(appearance=value)
        elif key == "theme" and value in THEMES:
            self._save_config(theme=value)
        elif key == "lang" and value in STRINGS:
            self._lang = value; self._save_config(lang=value)
        elif key == "subtitle_mode" and value in ("none", "auto", "all"):
            self._subtitle_mode = value; self._save_config(subtitle_mode=value)
        elif key == "subtitle_lang" and value in STRINGS:
            self._save_config(subtitle_lang=value)
        elif key == "speed_limit":
            self._speed_limit = max(0, min(int(value), 20)) * MB; self._save_config(speed_limit=self._speed_limit)
        elif key == "deezer_parallel":
            self._save_config(deezer_parallel=max(1, min(int(value), 10)))
        elif key == "cookies_source" and value in COOKIE_SOURCES:
            self._save_config(cookies_source=value)
        else:
            log.warning("Réglage refusé : %s=%r", key, value)
        return self.settings()

    def strings(self):
        return STRINGS[self._lang]

    def cookies_choose(self):
        picked = self.host.pick_files(self.t("ck_choose"), [("cookies.txt", ("*.txt",)), (self.t("all_files"), ("*.*",))])
        if picked:
            self._save_config(cookies_file=picked[0], cookies_source="file")
        return self.settings()

    def extension_install(self):
        """Prépare l'extension et ouvre le dossier à faire glisser dans le navigateur."""
        if sys.platform == "darwin" and ("/AppTranslocation/" in sys.executable or sys.executable.startswith("/Volumes/")):
            return self._refused("ext_move")        # ouverte depuis l'image disque : cet emplacement va disparaître
        try:
            folder = browser.install()
        except OSError as e:
            log.exception("Extension pour navigateur")
            return {"ok": False, "code": "extension", "text": str(e)}
        self._save_config(extension=True)
        open_in_explorer(folder)
        return {"ok": True}

    def _extension_refresh(self):
        """Après une mise à jour : la copie donnée au navigateur suit, et l'adresse de l'application aussi."""
        if self._config.get("extension"):
            try: browser.install()
            except OSError: log.exception("Extension pour navigateur")

    def spotify_save(self, client_id, secret=None):
        """secret=None : garde celui déjà enregistré."""
        cid = str(client_id or "").strip()
        values = {"spotify_client_id": cid}
        if secret is not None:
            values["spotify_client_secret"] = protect(str(secret).strip())
        self._save_config(**values)
        return self.settings()

    def open_link(self, name):
        if name in LINKS: webbrowser.open(LINKS[name])
        return name in LINKS

    # ── Aide ─────────────────────────────────────────────────────────────────

    def cache_clear(self):
        shutil.rmtree(THUMB_DIR, ignore_errors=True)
        os.makedirs(THUMB_DIR, exist_ok=True)
        try: os.remove(INFO_CACHE)
        except OSError: pass
        with self._queue_lock:
            self._info_cache = {}; self._thumb_small = {}
        return self.settings()

    def shortcut(self):
        ok = create_desktop_shortcut()
        return {"ok": ok, "text": self.t("h_shortcut_ok" if ok else "h_shortcut_no")}

    def report_copy(self):
        v = self._versions()
        self.host.set_clipboard(build_report([
            f"{APP_NAME} {VERSION}", f"yt-dlp : {v['engine']} ({'mis à jour' if v['engine_updated'] else 'intégré'})",
            f"Système : {platform.platform()}", f"Python : {platform.python_version()}",
            f"exe : {getattr(sys, 'frozen', False)} | installé : {is_installed_copy()}",
            f"ffmpeg : {self._ffmpeg}", f"cookies : {self._config.get('cookies_source', 'none')}"]))
        return {"ok": True, "text": self.t("h_copied")}

    def logs_open(self):
        open_in_explorer(LOG_DIR); return True

    def page_error(self, text):
        """Erreur survenue dans la page : elle rejoint le rapport."""
        log.error("Erreur dans l'interface : %s", str(text)[:2000]); return True
