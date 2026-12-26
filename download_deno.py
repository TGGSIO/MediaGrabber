"""
Telecharge deno.exe (Windows x64) depuis GitHub pour le bundler dans le .exe final.
Requis par yt-dlp >= 2025.11 pour resoudre les signatures/n-challenges YouTube
(sans ca : formats limites ou HTTP 403). Voir https://github.com/yt-dlp/yt-dlp/wiki/EJS
"""
import hashlib
import urllib.request
import zipfile
import os
import sys

# Version fixe, comparée à son empreinte : pour en changer, modifier les deux lignes ensemble
VERSION  = "2.9.6"
SHA256   = "15e5300b0ba3c3695a7621d90160a746ec9e710228cee639afa9d580f6e3cd11"
URL      = f"https://github.com/denoland/deno/releases/download/v{VERSION}/deno-x86_64-pc-windows-msvc.zip"
ZIP_FILE = "deno_temp.zip"
OUT_FILE = "deno.exe"


def progress_hook(count, block_size, total_size):
    if total_size <= 0:
        return
    pct = min(count * block_size / total_size * 100, 100)
    done = int(pct / 5)
    bar = "█" * done + "░" * (20 - done)
    mb_done = min(count * block_size, total_size) / 1_048_576
    mb_total = total_size / 1_048_576
    print(f"\r  [{bar}] {pct:5.1f}%  ({mb_done:.1f} / {mb_total:.1f} MB)", end="", flush=True)


print()
print(f"  Telechargement de Deno {VERSION}...")

try:
    urllib.request.urlretrieve(URL, ZIP_FILE, reporthook=progress_hook)
    print("\n")
    with open(ZIP_FILE, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != SHA256:
            raise ValueError("empreinte différente de celle attendue, fichier refusé")
    print("  Extraction de deno.exe...")

    with zipfile.ZipFile(ZIP_FILE) as z:
        if "deno.exe" not in z.namelist():
            print("  ERREUR : deno.exe introuvable dans le ZIP.")
            sys.exit(1)
        data_bytes = z.read("deno.exe")
        with open(OUT_FILE, "wb") as f:
            f.write(data_bytes)

    size_mb = os.path.getsize(OUT_FILE) / 1_048_576
    print(f"  deno.exe extrait ({size_mb:.1f} MB)")

except Exception as e:
    print(f"\n  ERREUR : {e}")
    if os.path.exists(OUT_FILE):
        os.remove(OUT_FILE)
    sys.exit(1)
finally:
    if os.path.exists(ZIP_FILE):
        os.remove(ZIP_FILE)

print("  OK — deno.exe pret pour le build.")
