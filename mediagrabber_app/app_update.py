"""
Mise à jour de l'application elle-même via les releases GitHub.

Publier une mise à jour = créer une release sur le dépôt UPDATE_REPO avec
un tag "vX.Y.Z" et y joindre l'installateur MediaGrabber_Setup_vX.Y.exe.
"""

import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request

from .logs import log
from .version import UPDATE_REPO, VERSION

_UA = {"User-Agent": "MediaGrabber-Updater", "Accept": "application/vnd.github+json"}


def _vtuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", v or "0"))


def enabled():
    return bool(UPDATE_REPO.strip())


def _for_linux(releases):
    """La plus récente qui a un fichier Linux : il sort à part, en bêta, et la version principale peut ne pas en avoir."""
    ours = [r for r in releases if any(a["name"].endswith("_Linux.AppImage") for a in r.get("assets", []))]
    return max(ours, key=lambda r: _vtuple(r.get("tag_name")), default={})


def latest_release():
    """Retourne la release si elle est plus récente que la version en cours, sinon None."""
    linux = sys.platform == "linux"
    url = f"https://api.github.com/repos/{UPDATE_REPO.strip()}/releases" + ("?per_page=30" if linux else "/latest")
    with urllib.request.urlopen(urllib.request.Request(url, headers=_UA), timeout=15) as r:
        rel = json.loads(r.read())
    if linux: rel = _for_linux(rel)
    tag = rel.get("tag_name", "")
    if _vtuple(tag) <= _vtuple(VERSION):
        return None
    asset = next((a for a in rel.get("assets", [])
                  if a["name"].lower().endswith(".exe") and "setup" in a["name"].lower()), None)
    return {
        "version": tag.lstrip("vV").split("-")[0],
        "page": rel.get("html_url", ""),
        "asset_url": asset["browser_download_url"] if asset else None,
        "asset_name": asset["name"] if asset else None,
        "asset_size": asset.get("size", 0) if asset else 0,
        "sha256": (asset.get("digest") or "").removeprefix("sha256:") if asset else "",
    }


def download_installer(rel, on_progress=None):
    dest = os.path.join(tempfile.gettempdir(), rel["asset_name"])
    tmp = dest + ".part"
    for old in glob.glob(os.path.join(glob.escape(tempfile.gettempdir()), "MediaGrabber_Setup_v*.exe*")):     # 125 Mo laissés par chaque mise à jour
        try: os.remove(old)
        except OSError: pass
    seen = hashlib.sha256()
    with urllib.request.urlopen(urllib.request.Request(rel["asset_url"], headers={"User-Agent": _UA["User-Agent"]}),
                                timeout=60) as r, open(tmp, "wb") as f:
        total = int(r.headers.get("Content-Length") or rel.get("asset_size") or 0)
        done = 0
        while chunk := r.read(262144):
            f.write(chunk); seen.update(chunk); done += len(chunk)
            if on_progress and total: on_progress(done / total)
    if rel.get("asset_size") and os.path.getsize(tmp) != rel["asset_size"]:
        os.remove(tmp)
        raise ValueError("téléchargement incomplet")
    if rel.get("sha256") and seen.hexdigest() != rel["sha256"]:
        os.remove(tmp)
        raise ValueError("fichier abîmé pendant le téléchargement")
    os.replace(tmp, dest)
    return dest


def run_installer(path):
    """Lance l'installateur en mode silencieux ; l'app doit se fermer juste après."""
    # Même mode d'installation que la copie actuelle, sinon on créerait une 2e installation
    exe_dir = os.path.normcase(os.path.dirname(sys.executable))
    pf = [os.path.normcase(os.environ.get(k, "")) for k in ("ProgramFiles", "ProgramFiles(x86)")]
    mode = "/ALLUSERS" if any(p and exe_dir.startswith(p) for p in pf) else "/CURRENTUSER"
    args = [path, "/SILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/CLOSEAPPLICATIONS", mode]
    log.info("Lancement de l'installateur : %s", args)
    subprocess.Popen(args, close_fds=True)
