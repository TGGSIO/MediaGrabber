#!/bin/bash
# Fabrique MediaGrabber.app et son image disque (.dmg). À lancer sur un Mac : ./build_mac.sh
set -euo pipefail
cd "$(dirname "$0")"
PY="${PYTHON:-python3}"

"$PY" -m pip install --quiet -r requirements.txt dmgbuild
"$PY" -m pip install --quiet --upgrade yt-dlp
"$PY" download_mac.py
"$PY" gen_build_files.py
"$PY" -m compileall -q mediagrabber_app mediagrabber.py

rm -rf build dist
"$PY" -m PyInstaller --noconfirm --clean --onedir --noupx --windowed --name MediaGrabber \
  --icon mediagrabber.icns --osx-bundle-identifier com.tggsio.mediagrabber \
  --add-data "mediagrabber_app/web:mediagrabber_app/web" --add-data "extension:extension" \
  --collect-data certifi --hidden-import mutagen.id3 --hidden-import qrcode.image.pil \
  --exclude-module tkinter --exclude-module setuptools --exclude-module jinja2 --exclude-module markupsafe \
  --exclude-module pydoc mediagrabber.py

APP=dist/MediaGrabber.app
# Copiés après coup : PyInstaller modifierait ces programmes, et spotDL ne le supporte pas
for t in ffmpeg deno spotdl; do [ -f "$t" ] && cp "$t" "$APP/Contents/Frameworks/$t"; done
"$PY" mac_bundle.py info "$APP"

# Signature locale, gratuite : obligatoire pour s'ouvrir sur une puce Apple
for t in ffmpeg deno spotdl; do
  f="$APP/Contents/Frameworks/$t"
  [ -f "$f" ] && { codesign --verify "$f" 2>/dev/null || codesign --force --sign - "$f"; }
done
codesign --force --sign - "$APP"
codesign --verify --deep --strict "$APP"

mkdir -p installer_output
"$PY" mac_bundle.py dmg "$APP"
