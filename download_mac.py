"""
Télécharge ffmpeg, spotDL et Deno pour Mac, à côté de ce fichier. Lancé par build_mac.sh.
Chaque fichier est comparé à l'empreinte publiée par sa source avant d'être gardé.
"""
import hashlib
import io
import json
import os
import platform
import sys
import urllib.request
import zipfile

ARM = platform.machine() == "arm64"


def get(url):
    headers = {"User-Agent": "MediaGrabber-Build"}
    if url.startswith("https://api.github.com/") and os.environ.get("GITHUB_TOKEN"):       # sans lui, GitHub limite vite les demandes
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120) as r:
        return r.read()


def checked(url, digest):
    data = get(url)
    if hashlib.sha256(data).hexdigest() != digest.removeprefix("sha256:"):
        sys.exit(f"ERREUR : empreinte différente pour {url}")
    return data


def asset(repo, name):
    for a in json.loads(get(f"https://api.github.com/repos/{repo}/releases/latest"))["assets"]:
        if name(a["name"]): return checked(a["browser_download_url"], a["digest"])
    sys.exit(f"ERREUR : rien pour Mac chez {repo}")


def save(name, data):
    with open(name, "wb") as f: f.write(data)
    os.chmod(name, 0o755); print(f"  {name} : {len(data) / 1048576:.1f} Mo", flush=True)


def ffmpeg():
    # Le ffmpeg.org officiel ne fournit pas de programme pour Mac ; imageio en publie un, vérifié, sur PyPI
    files = json.loads(get("https://pypi.org/pypi/imageio-ffmpeg/json"))["urls"]
    w = next(f for f in files if "macosx" in f["filename"] and f["filename"].endswith("arm64.whl" if ARM else "x86_64.whl"))
    with zipfile.ZipFile(io.BytesIO(checked(w["url"], w["digests"]["sha256"]))) as z:
        return z.read(next(n for n in z.namelist() if "/binaries/ffmpeg" in n))


def deno():
    arch = "aarch64" if ARM else "x86_64"
    with zipfile.ZipFile(io.BytesIO(asset("denoland/deno", lambda n: n == f"deno-{arch}-apple-darwin.zip"))) as z:
        return z.read("deno")


if not os.path.exists("ffmpeg"): save("ffmpeg", ffmpeg())
if not os.path.exists("deno"): save("deno", deno())
if not ARM: print("  spotDL n'existe pas pour les Mac Intel : Spotify y sera indisponible")
elif not os.path.exists("spotdl"): save("spotdl", asset("spotDL/spotify-downloader", lambda n: n.endswith("-darwin")))
