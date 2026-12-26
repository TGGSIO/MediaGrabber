"""
Télécharge spotdl.exe (Windows) depuis GitHub pour le bundler dans le .exe final.
"""
import hashlib
import urllib.request
import os
import sys

# Version fixe, comparée à son empreinte : pour en changer, modifier les deux lignes ensemble
VERSION  = "4.5.0"
SHA256   = "55286c6dccf6adc973e0888a34e69db1a45cce67d2fab231feb785605f499bfc"
URL      = f"https://github.com/spotDL/spotify-downloader/releases/download/v{VERSION}/spotdl-{VERSION}-win32.exe"
OUT_FILE = "spotdl.exe"


def progress_hook(count, block_size, total_size):
    if total_size <= 0:
        return
    pct  = min(count * block_size / total_size * 100, 100)
    done = int(pct / 5)
    bar  = "█" * done + "░" * (20 - done)
    mb   = min(count * block_size, total_size) / 1_048_576
    tot  = total_size / 1_048_576
    print(f"\r  [{bar}] {pct:5.1f}%  ({mb:.1f} / {tot:.1f} MB)", end="", flush=True)


print()
print(f"  Téléchargement de spotdl {VERSION}...")

try:
    urllib.request.urlretrieve(URL, OUT_FILE, reporthook=progress_hook)
    print()
    with open(OUT_FILE, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != SHA256:
            raise ValueError("empreinte différente de celle attendue, fichier refusé")
    size_mb = os.path.getsize(OUT_FILE) / 1_048_576
    print(f"  spotdl.exe téléchargé ({size_mb:.1f} MB)")
except Exception as e:
    print(f"\n  ERREUR : {e}")
    if os.path.exists(OUT_FILE):
        os.remove(OUT_FILE)
    sys.exit(1)

print("  OK — spotdl.exe prêt pour le build.")
