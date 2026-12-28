"""Liste FERMÉE des actions que la page peut demander. Tout autre nom est refusé."""

from ..logs import log

ENGINE_ACTIONS = frozenset({
    "boot", "events", "strings", "guide_done",
    "preview", "search", "search_pics", "playlist_items", "film_sheet", "listen", "thumbs", "add", "paste", "import_list", "set_format", "choose_folder",
    "queue_start", "queue_remove", "queue_clear_finished", "queue_retry", "queue_retry_all", "cancel", "pause", "live_stop", "log_clear",
    "open_result", "share_start", "share_stop", "drop", "off_set", "off_cancel", "off_now", "tags_read", "tags_cover", "tags_save",
    "conv_pick", "conv_pick_folder", "conv_remove", "conv_clear", "conv_set_format", "conv_choose_folder",
    "conv_start", "conv_cancel", "conv_open",
    "history", "history_delete", "history_clear", "history_open", "history_export",
    "settings", "set_option", "cookies_choose", "extension_install", "spotify_save", "open_link",
    "cache_clear", "shortcut", "report_copy", "logs_open", "page_error",
    "check_updates", "update_accept", "update_later",
})
WINDOW_ACTIONS = frozenset({"page_ready", "win_min", "win_max", "win_close", "win_theme", "win_drop"})


class Api:
    """Seul objet visible depuis la page (les attributs commençant par _ ne le sont pas)."""

    def __init__(self, engine, window=None):
        self._engine, self._window = engine, window

    def call(self, name, args=None):
        target = (self._engine if name in ENGINE_ACTIONS
                  else self._window if name in WINDOW_ACTIONS and self._window else None)
        if target is None:
            log.warning("Action refusée : %r", name)
            return {"error": "refused"}
        try:
            return {"value": getattr(target, name)(*(args or []))}
        except Exception as e:
            log.exception("Erreur dans l'action %s", name)
            return {"error": str(e) or type(e).__name__}
