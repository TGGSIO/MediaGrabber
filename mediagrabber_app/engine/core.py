"""Moteur : réglages, événements envoyés à l'écran, démarrage et arrêt."""

import itertools
import os
import re
import threading
import time
from collections import deque

from ..i18n import DEFAULT_FORMAT_KEY, FORMAT_KEYS, FORMATS_DATA, LANGUAGES, STRINGS, format_key_from_label, start_language
from ..logs import log
from ..paths import CONFIG_FILE, HISTORY_FILE, INFO_CACHE, ONBOARDING_FLAG
from ..storage import is_protected, load_json, protect, save_json, typed, unprotect
from ..utils import check_ffmpeg, first_run_setup
from ..version import APP_NAME, AUTHOR, VERSION
from .convert import ConvertMixin
from .downloads import DownloadsMixin
from .explore import ExploreMixin
from .history import HistoryMixin
from .settings import SettingsMixin
from .updates import UpdatesMixin
from .worker_deezer import DeezerWorkerMixin
from .worker_spotdl import SpotdlWorkerMixin
from .worker_ytdlp import YtdlpWorkerMixin

# Identifiants gardés chiffrés dans config.json
SECRET_KEYS = ("spotify_client_secret",)
# Réglages de l'ancien mode "Deezer Direct" (retiré en 2.3.2) : effacés au démarrage
OBSOLETE_KEYS = ("deezer_arl", "deezer_yt_fallback")

# Événements d'état : seul le dernier compte, inutile d'envoyer les intermédiaires
_LATEST_ONLY = {"progress", "queue", "status", "convert", "busy", "update", "history"}


class Host:
    """Services de Windows dont le moteur a besoin. La fenêtre les fournit, les tests en donnent des faux."""

    def pick_files(self, title, types, multiple=False): return []
    def pick_folder(self, start=""): return ""
    def save_file(self, name, types): return ""
    def clipboard_text(self): return ""
    def clipboard_seq(self): return 0
    def set_clipboard(self, text): pass
    def taskbar(self, value): pass      # 0 à 1, -1 si inconnu, None pour effacer
    def awake(self, yes): pass          # empêche la mise en veille
    def allow_shutdown(self): pass      # Mac : demande la permission à l'avance
    def shutdown(self): pass            # éteint l'ordinateur
    def system_dark(self): return True  # thème du système
    def close(self): pass


_CONFIG_TYPES = {"speed_limit": int, "last_update_check": (int, float)} | dict.fromkeys(
    ("lang", "install_lang", "out_folder", "conv_folder", "subtitle_mode", "subtitle_lang", "conv_format", "format", "format_key", "appearance",
     "cookies_source", "cookies_file", "spotify_client_id", "spotify_client_secret"), str)
_ABSENT = type(None)
_INFO_TYPES = {"duration": (int, float, _ABSENT), "chapters": (list, _ABSENT), "langs": (list, _ABSENT), "film": (dict, _ABSENT), "q": (dict, _ABSENT),
               "thumb_path": (str, _ABSENT)}


class Engine(DownloadsMixin, ExploreMixin, YtdlpWorkerMixin, SpotdlWorkerMixin, DeezerWorkerMixin,
             ConvertMixin, HistoryMixin, SettingsMixin, UpdatesMixin):

    def __init__(self, host=None):
        self.host = host or Host()
        self.closing = threading.Event()
        self._events = deque(maxlen=3000)
        self._seq = itertools.count(1)
        self._last_seq = 0
        self._cond = threading.Condition()
        self._config_lock = threading.RLock()

        self._config = typed(load_json(CONFIG_FILE, {}), _CONFIG_TYPES)
        self._migrate_config()
        self._lang, chosen = start_language(self._config)
        if chosen: self._save_config(lang=self._lang, install_lang=chosen)
        self._ffmpeg_test = threading.Thread(target=self._test_ffmpeg, daemon=True, name="ffmpeg"); self._ffmpeg_test.start()

        self._history_lock = threading.Lock()
        self._history = load_json(HISTORY_FILE, [])
        if not isinstance(self._history, list): self._history = []
        cache = load_json(INFO_CACHE, {})
        self._info_cache = {k: typed(v, _INFO_TYPES) for k, v in cache.items()} if isinstance(cache, dict) else {}

        self._out_folder = self._config.get("out_folder") or os.path.expanduser("~/Downloads")
        self._conv_folder = self._config.get("conv_folder") or os.path.expanduser("~/Downloads")
        self._speed_limit = self._config.get("speed_limit", 0)           # 0 = illimité, sinon octets/s
        self._subtitle_mode = self._config.get("subtitle_mode", "none")  # none / auto / all

        self._init_explore()
        self._init_downloads()
        self._init_convert()
        self._init_updates()

    # ── Démarrage / arrêt ────────────────────────────────────────────────────

    def _test_ffmpeg(self): self._ffmpeg_ok = check_ffmpeg()

    @property
    def _ffmpeg(self):
        """ffmpeg répond-il ? Vérifié pendant que la fenêtre s'ouvre."""
        self._ffmpeg_test.join(); return self._ffmpeg_ok

    @_ffmpeg.setter
    def _ffmpeg(self, ok): self._ffmpeg_test.join(); self._ffmpeg_ok = ok

    @staticmethod
    def _warm_up():
        """Prépare yt-dlp, pour que le premier lien n'attende pas."""
        try:
            from .ytdlp_tools import yt_dlp
            with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True}) as ydl: ydl.get_info_extractor("Youtube")
        except Exception:
            log.exception("Préparation de yt-dlp")

    def start(self):
        """Tâches de fond, lancées une fois la fenêtre ouverte."""
        first_run_setup()
        threading.Thread(target=self._extension_refresh, daemon=True, name="extension").start()
        threading.Thread(target=self._warm_up, daemon=True, name="yt-dlp").start()
        threading.Thread(target=self._clip_watch, daemon=True, name="clipboard").start()
        # File retrouvée : titres qui n'étaient pas encore connus en fermant
        self._fill_titles([q["url"] for q in self._queue if q["status"] == "pending" and not q.get("title")])
        if self._config.get("auto_update", True):       # à chaque lancement
            t = threading.Timer(5, self.check_updates); t.daemon = True; t.start()

    def close(self):
        """Arrête proprement : sans ça spotDL et ffmpeg continueraient en arrière-plan."""
        self._sweep([q for q in self._queue if q["status"] == "cancelled"])      # ceux-là ne reviendront pas au prochain lancement
        self.closing.set()
        self._stop_queue = True
        self._live_rescue()
        self._cancel_event.set()
        self._kill_spotdl(); self._kill_clip(); self._spotdl_tidy()
        self.conv_cancel()
        self.share_stop()
        with self._cond:
            self._cond.notify_all()

    def busy(self):
        """'dl', 'conv' ou '' : ce qui serait interrompu en fermant."""
        return "dl" if self._is_downloading else "conv" if self._conv_running else ""

    # ── Événements vers l'écran ──────────────────────────────────────────────

    def emit(self, kind, data=None):
        with self._cond:
            self._last_seq = next(self._seq)
            # Un état remplace le précédent du même genre : les garder tous prenait des centaines de Mo sur une longue liste
            if kind in _LATEST_ONLY and (old := next((e for e in reversed(self._events) if e[1] == kind), None)): self._events.remove(old)
            self._events.append((self._last_seq, kind, data))
            self._cond.notify_all()

    def events(self, after=0, timeout=20):
        """Attend puis renvoie les événements postérieurs à `after` (attente longue)."""
        with self._cond:
            self._cond.wait_for(lambda: self._last_seq > after or self.closing.is_set(), timeout)
            if self._last_seq <= after:
                return {"seq": after, "events": [], "closing": self.closing.is_set()}
        time.sleep(0.05)   # regroupe les rafales (progression, journal)
        with self._cond:
            new = [e for e in self._events if e[0] > after]
            seq = self._last_seq
        last = {kind: s for s, kind, _ in new if kind in _LATEST_ONLY}
        return {"seq": seq, "closing": self.closing.is_set(),
                "events": [{"type": k, "data": d} for s, k, d in new if last.get(k, s) == s]}

    def message(self, title, text="", kind="error"):
        """Message affiché dans la fenêtre (feuille si erreur, petite pastille sinon)."""
        self.emit("message", {"title": title, "text": text, "kind": kind})

    def boot(self):
        """Tout ce qu'il faut à la page pour s'afficher la première fois."""
        with self._cond:
            seq = self._last_seq
        return {
            "seq": seq, "name": APP_NAME, "author": AUTHOR, "version": VERSION,
            "strings": STRINGS[self._lang], "languages": LANGUAGES, "ffmpeg": self._ffmpeg,
            "guide": not os.path.exists(ONBOARDING_FLAG),
            "formats": [{"key": k, "audio": bool(FORMATS_DATA[k].get("audio_only"))} for k in FORMAT_KEYS],
            "settings": self.settings(), "download": self._download_state(), "convert": self._convert_state(),
        }

    def guide_done(self):
        from ..utils import now_str
        save_json(ONBOARDING_FLAG, {"seen": now_str()})
        return True

    # ── Cookies du navigateur (yt-dlp) ───────────────────────────────────────

    def _ytdlp_cookie_opts(self):
        src = self._config.get("cookies_source", "none")
        if src == "file":
            path = self._config.get("cookies_file", "")
            return {"cookiefile": path} if path and os.path.isfile(path) else {}
        if src in ("firefox", "chrome", "edge", "brave", "opera", "vivaldi", "safari"):
            return {"cookiesfrombrowser": (src,)}
        return {}

    def _hint_for_error(self, msg):
        """Conseil à afficher sous une erreur yt-dlp, ou None."""
        m = (msg or "").lower()
        # D'abord la demande de connexion : son texte parle aussi de « cookies »
        if re.search(r"sign in|confirm you.re not a bot|age-restricted|age restricted|members-only|login required", m):
            return self.t("hint_cookies")
        if re.search(r"cookie|dpapi|could not copy|failed to decrypt", m):
            return self.t("hint_cookie_fail")
        return None

    # ── Config ───────────────────────────────────────────────────────────────

    def _migrate_config(self):
        changed = False
        # Ancien format : libellé traduit -> clé stable
        if self._config.get("format_key") not in FORMAT_KEYS:
            self._config["format_key"] = format_key_from_label(self._config.pop("format", "")) or DEFAULT_FORMAT_KEY
            changed = True
        for k in OBSOLETE_KEYS:
            if k in self._config:
                del self._config[k]; changed = True
        # Anciens identifiants en clair -> chiffrés
        for k in SECRET_KEYS:
            v = self._config.get(k, "")
            if v and not is_protected(v):
                self._config[k] = protect(v); changed = True
        if changed:
            self._save_config()

    def _get_secret(self, key):
        return unprotect(self._config.get(key, ""))

    def _save_config(self, **values):
        with self._config_lock:
            self._config.update(values)
            save_json(CONFIG_FILE, dict(self._config))

    def _current_format_key(self):
        return self._config.get("format_key", DEFAULT_FORMAT_KEY)

    def t(self, k): return STRINGS[self._lang].get(k, k)
