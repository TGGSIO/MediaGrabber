"""
Télécharge spotdl.exe (Windows) depuis GitHub pour le bundler dans le .exe final.
À chaque fabrication : YouTube finit par refuser les anciennes versions. Rien n'est retéléchargé si c'est déjà la dernière,
et le fichier présent n'est remplacé que par un fichier complet, à l'empreinte annoncée par GitHub.
"""
import hashlib
import urllib.request
import json
import os
import sys

API_URL  = "https://api.github.com/repos/spotDL/spotify-downloader/releases/latest"
OUT_FILE = "spotdl.exe"
TMP_FILE = "spotdl_temp.exe"


def sha256(path):
    with open(path, "rb") as f:
        return "sha256:" + hashlib.file_digest(f, "sha256").hexdigest()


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
print("  Recherche de la dernière version de spotdl...")

try:
    req = urllib.request.Request(API_URL, headers={"User-Agent": "MediaGrabber-Build"})
    with urllib.request.urlopen(req, timeout=15) as r:
        data = json.loads(r.read())
except Exception as e:
    print(f"  ERREUR API GitHub : {e}")
    sys.exit(1)

tag = data.get("tag_name", "?")
print(f"  Version : {tag}")

# Cherche l'asset Windows .exe
asset_url = None
for asset in data.get("assets", []):
    name = asset["name"].lower()
    if name.endswith(".exe") and ("win" in name or "windows" in name):
        asset_url = asset["browser_download_url"]
        asset_name = asset["name"]
        digest = asset.get("digest")
        break

if not asset_url:
    # Fallback : cherche juste le .exe sans "win" dans le nom (certaines versions)
    for asset in data.get("assets", []):
        if asset["name"].endswith(".exe"):
            asset_url = asset["browser_download_url"]
            asset_name = asset["name"]
            digest = asset.get("digest")
            break

if not asset_url:
    print("  ERREUR : Aucun exécutable Windows trouvé dans les assets.")
    print("  Assets disponibles :", [a["name"] for a in data.get("assets", [])])
    sys.exit(1)

if digest and os.path.exists(OUT_FILE) and sha256(OUT_FILE) == digest:
    print("  OK — spotdl.exe est déjà à jour.")
    sys.exit(0)

print(f"  Téléchargement de {asset_name}...")

try:
    urllib.request.urlretrieve(asset_url, TMP_FILE, reporthook=progress_hook)
    if digest and sha256(TMP_FILE) != digest:
        raise ValueError("empreinte différente de celle annoncée par GitHub")
    os.replace(TMP_FILE, OUT_FILE)
    print()
    size_mb = os.path.getsize(OUT_FILE) / 1_048_576
    print(f"  spotdl.exe téléchargé ({size_mb:.1f} MB)")
except Exception as e:
    print(f"\n  ERREUR : {e}")
    if os.path.exists(TMP_FILE):
        os.remove(TMP_FILE)
    sys.exit(1)

print("  OK — spotdl.exe prêt pour le build.")
