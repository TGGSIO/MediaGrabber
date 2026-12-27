"""
L'extension pour navigateur.

L'extension ne télécharge rien : elle donne un lien à MediaGrabber. Le navigateur lance pour cela notre programme
et lui parle par son entrée standard (« native messaging ») ; aucun port n'est ouvert, et seule notre extension y a
droit. Ce petit programme dépose le lien dans un dossier que l'application surveille, et l'ouvre si elle est fermée.
"""

import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time

from .paths import CONFIG_DIR, _PROJECT_DIR, outside_env, program

HOST = "com.tggsio.mediagrabber"
CHROME_ID = "mchiifoadaijbpabjdpohboimmgkkpno"       # découle de la clé « key » de extension/manifest.json
FIREFOX_ID = "mediagrabber@tggsio.github.io"
INBOX = os.path.join(CONFIG_DIR, "liens")
SHARED = os.path.join(CONFIG_DIR, "navigateur")       # ce que les navigateurs vont lire
COPY = os.path.join(SHARED, "Extension MediaGrabber")

_WIN_KEYS = {"chrome": (r"Google\Chrome", r"Microsoft\Edge", r"BraveSoftware\Brave-Browser", "Chromium", "Vivaldi"), "firefox": ("Mozilla",)}
_MAC_DIRS = {"chrome": ("Google/Chrome", "Microsoft Edge", "BraveSoftware/Brave-Browser", "Chromium", "Vivaldi", "Arc/User Data"), "firefox": ("Mozilla",)}
_LINUX_DIRS = ("google-chrome", "microsoft-edge", "BraveSoftware/Brave-Browser", "chromium", "vivaldi")


# ── Côté navigateur : le petit programme ─────────────────────────────────────

def is_host_call(argv):
    """Lancé par un navigateur ? Chrome donne l'adresse de l'extension, Firefox son identifiant."""
    return any(a == f"chrome-extension://{CHROME_ID}/" or a == FIREFOX_ID for a in argv[1:])


def _read(n):
    data = b""
    while len(data) < n:
        part = os.read(0, n - len(data))
        if not part: return b""
        data += part
    return data


def clean_url(url):
    return url if isinstance(url, str) and len(url) <= 2000 and re.fullmatch(r"https?://[^\s\"<>\\^`{|}\x00-\x1f]+", url) else ""


def drop(url, start=False):
    """Dépose un lien. Écrit à côté puis renommé : l'application ne lit jamais un fichier à moitié écrit."""
    os.makedirs(INBOX, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=INBOX, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f: json.dump({"url": url, "start": bool(start), "at": time.time()}, f)
    os.replace(tmp, os.path.join(INBOX, f"{time.time_ns()}.json"))


def _open_app():
    frozen = getattr(sys, "frozen", False)
    if sys.platform == "darwin" and frozen:
        app = sys.executable.split("/Contents/MacOS/")[0]
        subprocess.Popen(["open", app], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); return
    cmd = [program()] if frozen else [sys.executable, os.path.join(_PROJECT_DIR, "mediagrabber.py")]
    pipes = {k: subprocess.DEVNULL for k in ("stdin", "stdout", "stderr")}
    if sys.platform != "win32":
        subprocess.Popen(cmd, start_new_session=True, env=outside_env(), **pipes); return
    # Le navigateur arrête tout ce que ce programme a lancé, sauf si on le détache
    for flags in (0x01000000 | 0x00000008, 0x00000008):
        try: subprocess.Popen(cmd, creationflags=flags, close_fds=True, **pipes); return
        except OSError: continue


def host_main():
    """Un message reçu, une réponse, puis fin. Ne rien écrire d'autre sur la sortie : elle appartient au navigateur."""
    if sys.platform == "win32":
        import msvcrt
        msvcrt.setmode(0, os.O_BINARY); msvcrt.setmode(1, os.O_BINARY)
    ok = False
    try:
        size = struct.unpack("=I", _read(4) or b"\0\0\0\0")[0]
        msg = json.loads(_read(size)) if 0 < size <= 10000 else {}
        url = clean_url(msg.get("url")) if isinstance(msg, dict) else ""
        if url:
            from . import instance
            start = msg.get("start") is True
            open_already = instance.running()
            drop(url, start); ok = True
            if not open_already: _open_app()
            elif not start: _show_app()
    except (OSError, ValueError):
        ok = False
    answer = json.dumps({"ok": ok}).encode()
    try: os.write(1, struct.pack("=I", len(answer)) + answer)
    except OSError: pass
    return 0


def _show_app():
    """Déjà ouverte : elle passe devant, pour choisir le format."""
    if sys.platform == "win32":
        from .version import APP_NAME
        from .window import frame
        frame.bring_front(APP_NAME)
    elif sys.platform == "linux":
        from . import instance
        instance.ask_front()
    elif getattr(sys, "frozen", False):
        _open_app()


# ── Côté application ─────────────────────────────────────────────────────────

def pick_up():
    """Liens déposés depuis la dernière fois, du plus ancien au plus récent : [(lien, tout de suite ?)]."""
    try: names = sorted(n for n in os.listdir(INBOX) if n.endswith(".json"))
    except OSError: return []
    out = []
    for n in names:
        path = os.path.join(INBOX, n)
        try:
            with open(path, encoding="utf-8") as f: d = json.load(f)
            url = clean_url(d.get("url"))
            if url and time.time() - float(d.get("at", 0)) < 300: out.append((url, d.get("start") is True))     # un vieux lien oublié ne revient pas
        except (OSError, ValueError, TypeError, AttributeError): pass
        try: os.remove(path)
        except OSError: pass
    return out


def _source():
    base = sys._MEIPASS if getattr(sys, "frozen", False) else _PROJECT_DIR
    return os.path.join(base, "extension")


def _command():
    """Programme que le navigateur lancera. En développement, un petit script fait l'intermédiaire."""
    if getattr(sys, "frozen", False): return program()
    script = os.path.join(_PROJECT_DIR, "mediagrabber.py")
    path = os.path.join(SHARED, "lance.bat" if sys.platform == "win32" else "lance.sh")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f'@echo off\n"{sys.executable}" "{script}" %*\n' if sys.platform == "win32" else f'#!/bin/sh\nexec "{sys.executable}" "{script}" "$@"\n')
    os.chmod(path, 0o755)
    return path


def _manifests():
    base = {"name": HOST, "description": "MediaGrabber", "path": _command(), "type": "stdio"}
    return {"chrome": {**base, "allowed_origins": [f"chrome-extension://{CHROME_ID}/"]}, "firefox": {**base, "allowed_extensions": [FIREFOX_ID]}}


def _folders(kind):
    """Mac et Linux : où chaque navigateur présent cherche les programmes qu'il peut lancer."""
    if sys.platform == "linux":
        if kind == "firefox": return [os.path.expanduser("~/.mozilla/native-messaging-hosts")]
        home, dirs = os.path.expanduser("~/.config"), _LINUX_DIRS
    else:
        home, dirs = os.path.expanduser("~/Library/Application Support"), _MAC_DIRS[kind]
    return [os.path.join(home, d, "NativeMessagingHosts") for d in dirs if kind == "firefox" or os.path.isdir(os.path.join(home, d))]


def _write(path, data):
    with open(path, "w", encoding="utf-8") as f: json.dump(data, f, indent=2)


def install():
    """Copie l'extension à un endroit stable et présente MediaGrabber aux navigateurs. Renvoie le dossier à montrer."""
    os.makedirs(SHARED, exist_ok=True)
    shutil.copytree(_source(), COPY, dirs_exist_ok=True)
    for kind, data in _manifests().items():
        if sys.platform == "win32":
            import winreg
            path = os.path.join(SHARED, f"{kind}.json"); _write(path, data)
            for key in _WIN_KEYS[kind]:
                with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"Software\{key}\NativeMessagingHosts\{HOST}") as k:
                    winreg.SetValueEx(k, "", 0, winreg.REG_SZ, path)
        else:
            for folder in _folders(kind):
                os.makedirs(folder, exist_ok=True)
                _write(os.path.join(folder, f"{HOST}.json"), data)
    return SHARED
