"""Veille et extinction de l'ordinateur."""

import subprocess
import sys

from ..logs import log
from ..paths import NO_WINDOW, outside_env

_guard = None       # Mac et Linux : le programme qui empêche la veille tant qu'il tourne


def awake(yes):
    """Empêche la mise en veille (l'écran peut s'éteindre), ou la permet de nouveau. Sous Windows : toujours depuis le même fil."""
    global _guard
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001 if yes else 0x80000000); return
    if yes and (_guard is None or _guard.poll() is not None):
        import os
        cmd = (["caffeinate", "-i", "-w", str(os.getpid())] if sys.platform == "darwin" else
               ["systemd-inhibit", "--what=idle:sleep", "--who=MediaGrabber", "--why=Download",
                "tail", f"--pid={os.getpid()}", "-f", "/dev/null"])        # s'arrête aussi si l'application disparaît
        try: _guard = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=outside_env())
        except OSError: log.warning("Veille : %s indisponible", cmd[0])
    elif not yes and _guard:
        _guard.terminate(); _guard.wait(); _guard = None


def allow_shutdown():
    """Le Mac demande la permission la première fois : autant que ce soit pendant que l'utilisateur est là, pas une fois tout fini."""
    if sys.platform != "darwin": return
    subprocess.Popen(["osascript", "-e", 'tell application "System Events" to get name'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def shutdown():
    """Extinction normale : une application avec un travail non enregistré peut encore la retenir."""
    cmd = {"win32": ["shutdown", "/s", "/t", "0"], "darwin": ["osascript", "-e", 'tell application "System Events" to shut down']}.get(
        sys.platform, ["systemctl", "poweroff"])
    log.info("Extinction de l'ordinateur demandée")
    subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=outside_env(), **NO_WINDOW)
