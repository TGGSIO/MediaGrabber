"""Une seule fenêtre à la fois : deux copies s'écraseraient l'historique."""

import os
import sys

from .paths import CONFIG_DIR


def profile_dir():
    """Fichiers techniques du moteur d'affichage (rien de personnel)."""
    if sys.platform != "win32":
        return os.path.join(CONFIG_DIR, "affichage")
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    return os.path.join(base, "MediaGrabber", "affichage")


if sys.platform == "win32":
    import ctypes

    _k = ctypes.WinDLL("kernel32", use_last_error=True)
    _k.OpenMutexW.restype = _k.CreateMutexW.restype = ctypes.c_void_p
    _k.CloseHandle.argtypes = [ctypes.c_void_p]

    def _name(): return "MediaGrabber-" + profile_dir().replace("\\", "/")

    def acquire():
        """À garder jusqu'à la fin. None si l'application est déjà ouverte."""
        handle = _k.CreateMutexW(None, False, _name())
        return None if ctypes.get_last_error() == 183 else handle or True

    def running():
        handle = _k.OpenMutexW(0x00100000, False, _name())
        if handle: _k.CloseHandle(handle)
        return bool(handle)
else:
    import fcntl

    def acquire():
        f = open(os.path.join(CONFIG_DIR, "ouverte.lock"), "a")
        try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError: f.close(); return None
        return f

    def running():
        f = acquire()
        if f: f.close()
        return f is None

    # Linux : une 2e ouverture demande à la première de passer devant (macOS et Windows ont leur propre moyen)
    _FRONT = os.path.join(CONFIG_DIR, "devant")

    def ask_front():
        with open(_FRONT, "w"): pass

    def front_asked():
        try: os.remove(_FRONT); return True
        except OSError: return False
