"""Emplacements des exécutables embarqués et des fichiers de config / cache."""

import os
import subprocess
import sys

_PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _find_exe(name):
    if getattr(sys, "frozen", False):
        b = os.path.join(sys._MEIPASS, name)
        if os.path.exists(b): return b
    # En développement : racine du projet (dossier parent du package), sinon PATH
    local = os.path.join(_PROJECT_DIR, name)
    if os.path.exists(local): return local
    return name  # laisse le PATH système le trouver (ffmpeg, spotdl installés)


_EXE = ".exe" if sys.platform == "win32" else ""
FFMPEG_EXE = _find_exe("ffmpeg" + _EXE)
SPOTDL_EXE = _find_exe("spotdl" + _EXE)
DENO_EXE   = _find_exe("deno" + _EXE)
if os.path.dirname(DENO_EXE):
    # yt-dlp cherche "deno" dans le PATH pour resoudre les signatures/n-challenges
    # YouTube (requis depuis yt-dlp >= 2025.11). Sans ca, formats limites ou 403.
    os.environ["PATH"] = os.path.dirname(DENO_EXE) + os.pathsep + os.environ.get("PATH", "")


def ffmpeg_location():
    """Dossier à passer à yt-dlp (ffmpeg_location), ou None si ffmpeg vient du PATH."""
    return os.path.dirname(FFMPEG_EXE) or None


# Dans un .exe --windowed, chaque appel à un programme console (ffmpeg, spotdl,
# cscript, taskkill) ouvrait une fenêtre noire furtive. Ce flag la masque.
NO_WINDOW = {"creationflags": subprocess.CREATE_NO_WINDOW} if sys.platform == "win32" else {}


def _data_home():
    if sys.platform == "win32": return os.environ.get("APPDATA", os.path.expanduser("~"))
    # MEDIAGRABBER_HOME : dossier à part pour les tests
    return os.environ.get("MEDIAGRABBER_HOME") or os.path.expanduser("~/Library/Application Support" if sys.platform == "darwin" else "~/.config")


CONFIG_DIR      = os.path.join(_data_home(), "MediaGrabber")
CACHE_DIR       = os.path.join(CONFIG_DIR, "cache")
THUMB_DIR       = os.path.join(CACHE_DIR, "thumbs")
CONFIG_FILE     = os.path.join(CONFIG_DIR, "config.json")
HISTORY_FILE    = os.path.join(CONFIG_DIR, "history.json")
INFO_CACHE      = os.path.join(CACHE_DIR, "info.json")
QUEUE_FILE      = os.path.join(CONFIG_DIR, "queue.json")
FIRST_RUN       = os.path.join(CONFIG_DIR, "installed.flag")
ONBOARDING_FLAG = os.path.join(CONFIG_DIR, "onboarding_done.flag")
INSTALL_LANG    = os.path.join(os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else _PROJECT_DIR, "langue.txt")   # écrit par l'installateur
os.makedirs(THUMB_DIR, exist_ok=True)

MEDIA_EXTS = (".mp4", ".mkv", ".webm", ".avi", ".mov", ".mp3", ".m4a", ".wav", ".flac", ".ogg", ".opus")
