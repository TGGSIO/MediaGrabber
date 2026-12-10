"""
Telecharge deno.exe (Windows x64) depuis GitHub pour le bundler dans le .exe final.
Requis par yt-dlp >= 2025.11 pour resoudre les signatures/n-challenges YouTube
(sans ca : formats limites ou HTTP 403). Voir https://github.com/yt-dlp/yt-dlp/wiki/EJS
"""
import urllib.request
import zipfile
import os
import sys

API_URL  = "https://api.github.com/repos/denoland/deno/releases/latest"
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
print("  Recherche de la derniere version de Deno...")

try:
    req = urllib.request.Request(API_URL, headers={"User-Agent": "MediaGrabber-Build"})
    with urllib.request.urlopen(req, timeout=15) as r:
        import json
        data = json.loads(r.read())
except Exception as e:
    print(f"  ERREUR API GitHub : {e}")
    sys.exit(1)

tag = data.get("tag_name", "?")
print(f"  Version : {tag}")

asset_url = None
for asset in data.get("assets", []):
    if asset["name"] == "deno-x86_64-pc-windows-msvc.zip":
        asset_url = asset["browser_download_url"]
        break

if not asset_url:
    print("  ERREUR : Asset Windows x64 introuvable.")
    print("  Assets disponibles :", [a["name"] for a in data.get("assets", [])])
    sys.exit(1)

print(f"  Telechargement de deno-x86_64-pc-windows-msvc.zip...")

try:
    urllib.request.urlretrieve(asset_url, ZIP_FILE, reporthook=progress_hook)
    print("\n")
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
