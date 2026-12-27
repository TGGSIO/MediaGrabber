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

IMPORTANT : activate() doit passer AVANT tout "import yt_dlp". Le code de l'app
ne l'importe donc jamais directement : il demande load().
"""

import hashlib
import importlib.util
import json
import marshal
import os
import re
import shutil
import sys
import threading
import urllib.request
import zipfile

from .logs import log
from .paths import CONFIG_DIR
from .storage import load_json, save_json, typed

YTDLP_DIR  = os.path.join(CONFIG_DIR, "ytdlp")
STATE_FILE = os.path.join(YTDLP_DIR, "state.json")
_API = "https://api.github.com/repos/yt-dlp/yt-dlp/releases/latest"
_UA  = {"User-Agent": "MediaGrabber-Updater"}

active_zip = None   # chemin du zip actif, ou None = copie intégrée
_lock = threading.RLock(); _module = None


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


def load():
    """
    Le module yt_dlp, importé une seule fois (0,3 à 0,9 s) : la fenêtre s'ouvre
    sans l'attendre, il est préparé juste après, en arrière-plan.
    """
    global _module
    with _lock:
        if _module is None:
            activate()
            import yt_dlp
            _module = yt_dlp
    return _module


def _downloaded():
    """État du yt-dlp téléchargé s'il est utilisable et plus récent que l'intégré, sinon None."""
    st = typed(load_json(STATE_FILE, {}), {"file": str, "version": str})
    zp = st.get("file")
    if not zp or not os.path.isfile(zp) or st.get("bad"):
        return None
    if _vtuple(st.get("version")) <= _vtuple(bundled_version()):
        return None   # l'exe a été mis à jour entre-temps avec un yt-dlp plus récent
    return st


def activate():
    """Met le yt-dlp téléchargé en tête de sys.path s'il est plus récent que l'intégré."""
    global active_zip
    st = _downloaded()
    if not st:
        return None
    zp, ver = st["file"], st["version"]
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
    """Version en cours, ou celle qui va être chargée si yt-dlp ne l'est pas encore."""
    if "yt_dlp.version" in sys.modules:
        return sys.modules["yt_dlp.version"].__version__
    st = _downloaded()
    return st["version"] if st else bundled_version()


def is_updated():
    """Vrai si le yt-dlp utilisé est celui téléchargé, pas celui de l'exe."""
    return bool(active_zip or (_module is None and _downloaded()))


def pending_version():
    """Version téléchargée mais pas encore chargée (il faut redémarrer), ou None."""
    st = typed(load_json(STATE_FILE, {}), {"file": str, "version": str})
    v = st.get("version")
    if v and not st.get("bad") and os.path.isfile(st.get("file") or "") and _vtuple(v) > _vtuple(current_version()):
        return v
    return None


def _ready_to_run(path, final):
    """
    Ajoute au zip la forme compilée des fichiers utiles à chaque ouverture. Sans elle, Python recompilait
    yt-dlp à chaque lancement (3 fois plus long). En cas de souci, le zip d'origine sert tel quel.
    """
    extra = path + ".pyc"
    def useful(n):
        head, _, name = n.rpartition("/")
        return n.endswith(".py") and (head != "yt_dlp/extractor" or name in (
            "__init__.py", "common.py", "lazy_extractors.py", "extractors.py", "generic.py", "openload.py"))
    try:
        shutil.copyfile(path, extra)
        with zipfile.ZipFile(extra, "a", zipfile.ZIP_DEFLATED) as z:
            for n in [n for n in z.namelist() if n.startswith(("yt_dlp/", "yt_dlp_ejs/")) and useful(n)]:
                src = z.read(n); code = compile(src, os.path.join(final, *n.split("/")), "exec", dont_inherit=True)
                # Indicateur 1 : fichier lié à sa source, sans la relire. Un autre Python l'ignore et recompile.
                z.writestr(n + "c", importlib.util.MAGIC_NUMBER + (1).to_bytes(4, "little")
                           + importlib.util.source_hash(src) + marshal.dumps(code))
        os.replace(extra, path)
    except Exception:
        log.exception("Préparation du yt-dlp téléchargé")
        try: os.remove(extra)
        except OSError: pass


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
    st = typed(load_json(STATE_FILE, {}), {"file": str, "version": str})
    if st.get("bad") and _vtuple(st.get("version")) == _vtuple(tag):
        return None  # déjà essayée, elle ne marche pas ici : inutile de la reprendre à chaque fois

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
    _ready_to_run(tmp, dest)
    os.replace(tmp, dest)
    save_json(STATE_FILE, {"file": dest, "version": version, "bad": False})
    log.info("yt-dlp %s téléchargé (%s)", version, dest)

    # Ménage : on garde le zip en cours d'utilisation (zipimport le relit) et le nouveau
    keep = {os.path.normcase(dest), os.path.normcase(active_zip or "")}
    for f in os.listdir(YTDLP_DIR):
        p = os.path.join(YTDLP_DIR, f)
        if f.endswith((".zip", ".part", ".pyc")) and os.path.normcase(p) not in keep:
            try: os.remove(p)
            except OSError: pass
    return version
