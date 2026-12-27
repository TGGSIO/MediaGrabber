"""
Télécharge ffmpeg, spotDL, Deno et l'outil AppImage pour Linux (PC 64 bits), à côté de ce fichier. Lancé par build_linux.sh.
Versions fixes : chaque fichier est comparé à l'empreinte notée ici avant d'être gardé.
"""
import hashlib
import io
import os
import sys
import urllib.request
import zipfile

GITHUB = "https://github.com/{}/releases/download/{}"
FILES = {
    # Le ffmpeg.org officiel ne fournit pas de programme pour Linux ; imageio en publie un sur PyPI
    "ffmpeg": ("https://files.pythonhosted.org/packages/5d/14/3b70aad546d18016d41ab45f41046ea0ab857a9b353fdf12f3f07a7a6f15/imageio_ffmpeg-0.8.2-py3-none-manylinux_2_28_x86_64.whl",
               "4749aa8d7c46c0c194373e97d0dba0b8cee66cd1c4fcea84a91ac37d46f79dc1"),
    "deno": (GITHUB.format("denoland/deno", "v2.9.6/deno-x86_64-unknown-linux-gnu.zip"),
             "394f07f4da2bebe6ce6f1e7ce0fa16429b29b08c35e3fac3fe25972676dff4b2"),
    "spotdl": (GITHUB.format("spotDL/spotify-downloader", "v4.5.0/spotdl-4.5.0-linux"),
               "78421ad44509465cb04c89e2ff565b1484bec412a033a329431ad22ccb08786a"),
    "appimagetool": (GITHUB.format("AppImage/appimagetool", "1.9.1/appimagetool-x86_64.AppImage"),
                     "ed4ce84f0d9caff66f50bcca6ff6f35aae54ce8135408b3fa33abfc3cb384eb0"),
    "runtime-x86_64": (GITHUB.format("AppImage/type2-runtime", "20251108/runtime-x86_64"),
                       "2fca8b443c92510f1483a883f60061ad09b46b978b2631c807cd873a47ec260d"),
}


def content(name, data):
    """Le programme lui-même, sorti de son archive s'il en a une."""
    if name not in ("ffmpeg", "deno"): return data
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return z.read(next(n for n in z.namelist() if n == "deno" or "/binaries/ffmpeg" in n))


for name, (url, digest) in FILES.items():
    if os.path.exists(name): continue
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "MediaGrabber-Build"}), timeout=120) as r:
        data = r.read()
    if hashlib.sha256(data).hexdigest() != digest: sys.exit(f"ERREUR : empreinte différente pour {url}")
    with open(name, "wb") as f: f.write(content(name, data))
    os.chmod(name, 0o755); print(f"  {name} : {os.path.getsize(name) / 1048576:.1f} Mo", flush=True)
