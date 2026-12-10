"""
Mise à jour automatique de yt-dlp, sans recompiler l'application.

YouTube change régulièrement son site et casse les anciennes versions de
yt-dlp. Celle intégrée à l'exe est figée au moment du build : sans mise à
jour, l'app arrêtait de marcher chez tout le monde.

Principe : yt-dlp publie un "zipimport" (un .zip contenant yt_dlp + yt_dlp_ejs).
On le télécharge dans %APPDATA%\\MediaGrabber\\ytdlp\\, on vérifie son SHA-256,
et au démarrage suivant on le place en tête de sys.path : PyInstaller 6
résout les imports dans l'ordre de sys.path, donc le zip passe devant la
copie intégrée. Si le zip ne s'importe pas, on revient à la copie intégrée.

IMPORTANT : activate() doit être appelé AVANT tout "import yt_dlp".
"""

import hashlib
import json
import os
import re
import sys
import urllib.request
import zipfile

from .logs import log
from .paths import CONFIG_DIR
from .storage import load_json, save_json

YTDLP_DIR  = os.path.join(CONFIG_DIR, "ytdlp")
STATE_FILE = os.path.join(YTDLP_DIR, "state.json")
_API = "https://api.github.com/repos/yt-dlp/yt-dlp/releases/latest"
_UA  = {"User-Agent": "MediaGrabber-Updater"}

active_zip = None   # chemin du zip actif, ou None = copie intégrée


def _vtuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", v or "0"))


def bundled_version():
    """Version de yt-dlp intégrée à l'exe (écrite au build par gen_build_files.py)."""
    try:
        from ._build_info import YTDLP_VERSION
        return YTDLP_VERSION
    except ImportError:
        pass
    try:
        from importlib.metadata import version
        return version("yt-dlp")
    except Exception:
        return "0"


def _purge_modules():
    for m in list(sys.modules):
        if m == "yt_dlp" or m.startswith(("yt_dlp.", "yt_dlp_ejs")):
            del sys.modules[m]


def activate():
    """Met le yt-dlp téléchargé en tête de sys.path s'il est plus récent que l'intégré."""
    global active_zip
    st = load_json(STATE_FILE, {})
    zp, ver = st.get("file"), st.get("version")
    if not zp or not os.path.isfile(zp) or st.get("bad"):
        return None
    if _vtuple(ver) <= _vtuple(bundled_version()):
        return None   # l'exe a été mis à jour entre-temps avec un yt-dlp plus récent
    sys.path.insert(0, zp)
    try:
        import yt_dlp
        if not os.path.normcase(yt_dlp.__file__).startswith(os.path.normcase(zp)):
            raise ImportError(f"yt_dlp chargé depuis {yt_dlp.__file__}")
        active_zip = zp
        log.info("yt-dlp %s chargé depuis %s", ver, zp)
        return ver
    except Exception:
        log.exception("yt-dlp téléchargé inutilisable, retour à la version intégrée")
        sys.path.remove(zp)
        _purge_modules()
        st["bad"] = True
        save_json(STATE_FILE, st)
        return None


def current_version():
    import yt_dlp.version
    return yt_dlp.version.__version__


def pending_version():
    """Version téléchargée mais pas encore chargée (il faut redémarrer), ou None."""
    st = load_json(STATE_FILE, {})
    v = st.get("version")
    if v and not st.get("bad") and os.path.isfile(st.get("file") or "") and _vtuple(v) > _vtuple(current_version()):
        return v
    return None


def check_and_download():
    """
    Télécharge la dernière version si elle est plus récente que celle en cours.
    Retourne la nouvelle version (active au prochain démarrage) ou None.
    Lève une exception en cas d'échec réseau / d'intégrité.
    """
    with urllib.request.urlopen(urllib.request.Request(_API, headers=_UA), timeout=15) as r:
        rel = json.loads(r.read())
    tag = rel.get("tag_name", "")
    if _vtuple(tag) <= _vtuple(current_version()):
        return None
    if pending_version() == tag:
        return tag   # déjà téléchargée, en attente de redémarrage

    assets = {a["name"]: a["browser_download_url"] for a in rel.get("assets", [])}
    if "yt-dlp" not in assets or "SHA2-256SUMS" not in assets:
        raise ValueError("release yt-dlp incomplète")

    with urllib.request.urlopen(urllib.request.Request(assets["SHA2-256SUMS"], headers=_UA), timeout=15) as r:
        sums = r.read().decode("utf-8", "replace")
    m = re.search(r"^([0-9a-f]{64})\s+\*?yt-dlp\s*$", sums, re.M)
    if not m:
        raise ValueError("empreinte SHA-256 introuvable")
    expected = m.group(1)

    os.makedirs(YTDLP_DIR, exist_ok=True)
    dest = os.path.join(YTDLP_DIR, f"yt-dlp-{tag}.zip")
    tmp = dest + ".part"
    h = hashlib.sha256()
    with urllib.request.urlopen(urllib.request.Request(assets["yt-dlp"], headers=_UA), timeout=60) as r, \
         open(tmp, "wb") as f:
        while chunk := r.read(65536):
            h.update(chunk); f.write(chunk)
    if h.hexdigest() != expected:
        os.remove(tmp)
        raise ValueError("fichier yt-dlp corrompu (SHA-256 différent)")

    with zipfile.ZipFile(tmp) as z:
        src = z.read("yt_dlp/version.py").decode("utf-8", "replace")
        if "yt_dlp/__init__.py" not in z.namelist():
            raise ValueError("archive yt-dlp invalide")
    vm = re.search(r"__version__\s*=\s*['\"]([^'\"]+)", src)
    version = vm.group(1) if vm else tag
    os.replace(tmp, dest)
    save_json(STATE_FILE, {"file": dest, "version": version, "bad": False})
    log.info("yt-dlp %s téléchargé (%s)", version, dest)

    # Ménage : on garde le zip en cours d'utilisation (zipimport le relit) et le nouveau
    keep = {os.path.normcase(dest), os.path.normcase(active_zip or "")}
    for f in os.listdir(YTDLP_DIR):
        p = os.path.join(YTDLP_DIR, f)
        if f.endswith(".zip") and os.path.normcase(p) not in keep:
            try: os.remove(p)
            except OSError: pass
    return version
