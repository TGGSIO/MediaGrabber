"""
Télécharge ffmpeg.exe (version de gyan.dev) pour le bundler dans le .exe final.
À lancer une seule fois avant le build.
"""

import hashlib
import urllib.request
import zipfile
import os
import sys

# Version fixe, comparée à son empreinte : pour en changer, modifier les deux lignes ensemble
FFMPEG_URL = "https://github.com/GyanD/codexffmpeg/releases/download/8.1.1/ffmpeg-8.1.1-essentials_build.zip"
SHA256     = "6f58ce889f59c311410f7d2b18895b33c03456463486f3b1ebc93d97a0f54541"
ZIP_FILE   = "ffmpeg_temp.zip"
OUT_FILE   = "ffmpeg.exe"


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
print("  Téléchargement de ffmpeg (~80 MB)...")
print("  (une seule fois — sera bundlé dans le .exe)")
print()

try:
    urllib.request.urlretrieve(FFMPEG_URL, ZIP_FILE, reporthook=progress_hook)
    print("\n")
    with open(ZIP_FILE, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != SHA256:
            raise ValueError("empreinte différente de celle attendue, fichier refusé")
    print("  Extraction de ffmpeg.exe...")

    with zipfile.ZipFile(ZIP_FILE) as z:
        ffmpeg_entry = None
        for name in z.namelist():
            # Cherche bin/ffmpeg.exe dans l'arborescence du zip
            parts = name.replace("\\", "/").split("/")
            if len(parts) >= 2 and parts[-1] == "ffmpeg.exe" and parts[-2] == "bin":
                ffmpeg_entry = name
                break

        if not ffmpeg_entry:
            print("  ERREUR : ffmpeg.exe introuvable dans le ZIP.")
            sys.exit(1)

        data = z.read(ffmpeg_entry)
        with open(OUT_FILE, "wb") as f:
            f.write(data)

        size_mb = len(data) / 1_048_576
        print(f"  ffmpeg.exe extrait  ({size_mb:.1f} MB)")

except Exception as e:
    print(f"\n  ERREUR : {e}")
    if os.path.exists(ZIP_FILE):
        os.remove(ZIP_FILE)
    sys.exit(1)
finally:
    if os.path.exists(ZIP_FILE):
        os.remove(ZIP_FILE)

print("  OK — ffmpeg.exe prêt pour le build.")
