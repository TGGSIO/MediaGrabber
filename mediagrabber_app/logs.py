"""
Journal d'erreurs dans %APPDATA%\\MediaGrabber\\logs\\mediagrabber.log.

Quand l'app plante chez quelqu'un, il peut copier le rapport depuis
Paramètres → Diagnostic et te l'envoyer.
"""

import logging
import logging.handlers
import os
import platform
import re
import sys
import threading

from .paths import CONFIG_DIR

LOG_DIR  = os.path.join(CONFIG_DIR, "logs")
LOG_FILE = os.path.join(LOG_DIR, "mediagrabber.log")

log = logging.getLogger("mediagrabber")


def setup_logging():
    if log.handlers:
        return
    os.makedirs(LOG_DIR, exist_ok=True)
    handler = logging.handlers.RotatingFileHandler(LOG_FILE, maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)-7s [%(threadName)s] %(message)s",
                                           "%Y-%m-%d %H:%M:%S"))
    log.addHandler(handler)
    log.setLevel(logging.INFO)

    # Exceptions jamais rattrapées : thread principal et threads de téléchargement
    def _excepthook(exc_type, exc, tb):
        log.critical("Exception non gérée", exc_info=(exc_type, exc, tb))
        sys.__excepthook__(exc_type, exc, tb)
    sys.excepthook = _excepthook

    def _thread_excepthook(args):
        if args.exc_type is SystemExit:
            return
        log.critical("Exception non gérée dans le thread %s", args.thread.name if args.thread else "?",
                     exc_info=(args.exc_type, args.exc_value, args.exc_traceback))
    threading.excepthook = _thread_excepthook

    from .version import VERSION
    log.info("──── Démarrage MediaGrabber %s | Python %s | %s | exe=%s ────",
             VERSION, platform.python_version(), "Windows %d.%d.%d" % sys.getwindowsversion()[:3] if sys.platform == "win32" else sys.platform,
             getattr(sys, "frozen", False))


def _redact(text):
    # Le nom du compte Windows n'a rien à faire dans un rapport partagé
    home = os.path.expanduser("~")
    if len(home) <= 3: return text
    # Ses barres sont écrites de trois façons selon l'endroit : simples, doubles ou dans l'autre sens
    return re.sub(r"[\\/]+".join(map(re.escape, re.split(r"[\\/]+", home))), "~", text, flags=re.I)


def build_report(extra_lines=(), max_lines=200):
    """Rapport texte : infos système + fin du fichier de log."""
    lines = list(extra_lines)
    lines.append("")
    lines.append(f"--- {max_lines} dernières lignes du log ---")
    try:
        with open(LOG_FILE, encoding="utf-8", errors="replace") as f:
            lines += f.read().splitlines()[-max_lines:]
    except OSError:
        lines.append("(log vide)")
    return _redact("\n".join(lines))
