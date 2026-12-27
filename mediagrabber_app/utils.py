"""Petites fonctions sans lien avec l'interface."""

import os
import re
import socket
import subprocess
import sys
import tempfile
import urllib.parse
import webbrowser
from datetime import datetime
from functools import lru_cache

from .paths import FFMPEG_EXE, FIRST_RUN, MEDIA_EXTS, NO_WINDOW, outside_env
from .storage import save_json

def send_notification(title, msg):
    try:
        if sys.platform == "darwin":        # textes donnés à part : ils ne peuvent pas être pris pour du code
            subprocess.run(["osascript", "-e", "on run argv", "-e", "display notification (item 2 of argv) with title (item 1 of argv)",
                            "-e", "end run", title, msg], capture_output=True, timeout=10)
            return
        if sys.platform == "linux":
            subprocess.run(["notify-send", "-a", "MediaGrabber", "--", title, msg], capture_output=True, timeout=10, env=outside_env())
            return
        from plyer import notification
        notification.notify(title=title, message=msg, timeout=5)
    except Exception:
        pass


CLIP_RE = re.compile(
    r"\b(official\s*video|music\s*video|clip\s*officiel|vevo|"
    r"live\s+at|concert|visualizer|lyric\s*video|short\s*film)\b",
    re.IGNORECASE
)


def now_str():
    return datetime.now().strftime("%d/%m/%Y %H:%M")


def check_ffmpeg():
    try:
        subprocess.run([FFMPEG_EXE, "-version"], capture_output=True, check=True, **NO_WINDOW)
        return True
    except (OSError, subprocess.CalledProcessError):
        return False


def is_installed_copy():
    """Vrai si l'exe a été installé par l'installateur (désinstalleur à côté)."""
    if not getattr(sys, "frozen", False):
        return False
    d = os.path.dirname(sys.executable)
    return any(f.lower().startswith("unins") and f.lower().endswith(".exe") for f in os.listdir(d))


def create_desktop_shortcut(replace=True):
    if not getattr(sys, "frozen", False) or sys.platform != "win32": return False
    try:
        exe = sys.executable
        # SpecialFolders("Desktop") suit la redirection OneDrive, contrairement à ~/Desktop
        vbs = ('Set oWS=CreateObject("WScript.Shell")\n'
               'sLink=oWS.SpecialFolders("Desktop") & "\\MediaGrabber.lnk"\n'
               + ("" if replace else 'If CreateObject("Scripting.FileSystemObject").FileExists(sLink) Then WScript.Quit\n') +
               'Set oLink=oWS.CreateShortcut(sLink)\n'
               f'oLink.TargetPath="{exe}"\noLink.WorkingDirectory="{os.path.dirname(exe)}"\n'
               f'oLink.IconLocation="{exe}, 0"\noLink.Save\n')
        vp = os.path.join(tempfile.gettempdir(), "mg_sc.vbs")
        with open(vp, "w", encoding="utf-16") as f: f.write(vbs)      # seul Unicode lu par cscript (accents)
        r = subprocess.run(["cscript", "//nologo", vp], capture_output=True, **NO_WINDOW)
        try: os.remove(vp)
        except OSError: pass
        return r.returncode == 0
    except OSError:
        return False


def first_run_setup():
    if not getattr(sys, "frozen", False) or os.path.exists(FIRST_RUN): return
    # L'installateur crée déjà le raccourci : on ne le fait que pour l'exe "portable"
    # (sans remplacer celui d'une version installée)
    if not is_installed_copy():
        create_desktop_shortcut(replace=False)
    save_json(FIRST_RUN, {"installed": datetime.now().isoformat()})


def get_local_ip():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


_DOMAIN_MAP = {
    "youtube": "YouTube", "youtu": "YouTube",
    "spotify": "Spotify", "soundcloud": "SoundCloud",
    "deezer": "Deezer", "tiktok": "TikTok",
    "twitch": "Twitch", "vimeo": "Vimeo",
    "dailymotion": "Dailymotion", "twitter": "Twitter",
    "instagram": "Instagram", "facebook": "Facebook",
    "bilibili": "Bilibili", "nico": "NicoNico",
}


@lru_cache(8192)
def extract_domain(url):
    try:
        host = urllib.parse.urlparse(url).netloc.lower()
    except ValueError:
        return "?"
    if host.startswith("www."):
        host = host[4:]
    if not host:
        return "?"
    for part in host.split("."):
        if part in _DOMAIN_MAP:
            return _DOMAIN_MAP[part]
    parts = host.split(".")
    if len(parts) > 2 and len(parts[-1]) == 2 and parts[-2] in ("co", "com", "org", "net", "gov", "ac", "or", "ne"): parts.pop()     # bbc.co.uk : « Bbc », pas « Co »
    return parts[-2].capitalize() if len(parts) >= 2 else host


_MEDIA_HOSTS = ("youtube.com", "youtu.be", "music.youtube.com", "spotify.com", "deezer.com", "deezer.page.link",
                "tiktok.com", "twitch.tv", "soundcloud.com", "vimeo.com", "dailymotion.com", "instagram.com",
                "twitter.com", "x.com", "facebook.com", "fb.watch", "bilibili.com", "reddit.com")


def is_media_url(text):
    """Vrai pour un lien unique vers un site média connu (surveillance du presse-papier)."""
    t = (text or "").strip()
    if not t.startswith(("http://", "https://")) or any(c.isspace() for c in t) or len(t) > 500:
        return False
    try:
        host = urllib.parse.urlparse(t).netloc.lower().split(":")[0]
    except ValueError:
        return False
    return any(host == h or host.endswith("." + h) for h in _MEDIA_HOSTS)


_YT_ID = re.compile(r"(?:v=|youtu\.be/|/shorts/|/live/|/embed/)([A-Za-z0-9_-]{11})")
_TRACKING = ("si", "feature", "pp", "fbclid", "igshid")


@lru_cache(8192)       # tout l'historique (5000) est relu à chaque lien collé
def cache_key(url):
    """
    Clé de cache stable pour un lien : les liens de partage YouTube ont un
    "?si=…" différent à chaque partage, le même contenu était donc re-analysé.
    "v3|" : ignore les anciennes entrées (miniatures trop petites avant la refonte).
    """
    u = (url or "").strip()
    try:
        p = urllib.parse.urlparse(u)
    except ValueError:
        return "v3|" + u
    host = p.netloc.lower()
    q = urllib.parse.parse_qs(p.query)
    if "youtu" in host:
        if "/playlist" in p.path and q.get("list"):
            return "v3|ytpl:" + q["list"][0]
        m = _YT_ID.search(u)
        if m:
            return "v3|yt:" + m.group(1)
    # « t » est un moment de la vidéo sur ces sites, mais le numéro de la page sur d'autres
    drop = (*_TRACKING, "t") if re.search(r"(^|\.)(youtube|youtu|twitch|vimeo|dailymotion)\.", host) else _TRACKING
    kept = [(k, v) for k, v in urllib.parse.parse_qsl(p.query) if k not in drop and not k.startswith("utm_")]
    return "v3|" + urllib.parse.urlunparse(p._replace(query=urllib.parse.urlencode(kept), fragment=""))


def set_hidden(path):
    """Masque un fichier dans l'explorateur Windows (fichier technique)."""
    if sys.platform == "win32" and os.path.exists(path):
        try:
            import ctypes
            ctypes.windll.kernel32.SetFileAttributesW(str(path), 0x02)
        except OSError:
            pass


def safe_name(s, max_len=80):
    """Sanitise un nom de fichier/dossier en remplaçant les caractères invalides."""
    for ch in r'/:*?"<>|\\': s = s.replace(ch, "_")
    s = re.sub(r"[\x00-\x1f\x7f]", " ", s).strip()[:max_len]
    while sys.platform != "win32" and len(s.encode("utf-8", "replace")) > 200: s = s[:-1]      # la limite y est en octets
    s = s.rstrip(". ")          # Windows refuse un nom qui finit par un point ou une espace. Après la coupe : elle peut en laisser une
    return "_" + s if re.fullmatch(r"(con|prn|aux|nul|com\d|lpt\d)(\..*)?", s, re.I) else s


def list_media(folder):
    """Ensemble des fichiers média (chemins complets) présents dans un dossier."""
    try:
        return {os.path.join(folder, f) for f in os.listdir(folder)
                if f.lower().endswith(MEDIA_EXTS)}
    except OSError:
        return set()


def open_url(url):
    """Ouvre une page dans le navigateur de l'utilisateur."""
    if sys.platform == "linux":
        # Sans l'attendre : xdg-open peut durer autant que le navigateur qu'il ouvre
        try: subprocess.Popen(["xdg-open", url], env=outside_env(), start_new_session=True, stdin=subprocess.DEVNULL,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); return
        except OSError: pass
    webbrowser.open(url)


def open_in_explorer(path):
    """Ouvre un dossier, ou sélectionne un fichier dans l'explorateur."""
    try:
        if sys.platform == "win32":
            if os.path.isfile(path):
                subprocess.run(f'explorer /select,"{os.path.normpath(path)}"')      # entre guillemets : une virgule dans le nom trompait l'explorateur
            else:
                os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.run(["open", path] if os.path.isdir(path) else ["open", "-R", path] if os.path.exists(path) else ["open", os.path.dirname(path)])
        else:
            open_url(path if os.path.isdir(path) else os.path.dirname(path))
    except OSError:
        pass
