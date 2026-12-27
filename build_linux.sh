#!/bin/bash
# Fabrique MediaGrabber pour Linux, un seul fichier .AppImage. À lancer sur un PC Linux 64 bits : bash build_linux.sh
# L'application marchera sur les Linux aussi récents que celui-ci, ou plus : GitHub la fabrique sur Ubuntu 22.04.
set -euo pipefail
cd "$(dirname "$0")"
PY="${PYTHON:-python3}"

"$PY" -m pip install --quiet -r requirements.txt
"$PY" -m pip install --quiet --upgrade yt-dlp
"$PY" download_linux.py
"$PY" gen_build_files.py
"$PY" -m compileall -q mediagrabber_app mediagrabber.py

rm -rf build dist
mkdir -p build
SPOTDL=0
if [ ! -f spotdl ]; then        # en même temps que l'application, et dans un environnement à part : il a ses propres versions
  ( "$PY" -m venv build/venv-spotdl && build/venv-spotdl/bin/pip install --quiet "spotdl==4.5.0" pyinstaller &&
    build/venv-spotdl/bin/python build_spotdl.py build/spotdl ) > build/spotdl.txt 2>&1 & SPOTDL=$!
fi
"$PY" -m PyInstaller --noconfirm --onedir --noupx --name MediaGrabber \
  --add-data "mediagrabber_app/web:mediagrabber_app/web" --add-data "extension:extension" \
  --collect-data certifi --hidden-import mutagen.id3 --hidden-import qrcode.image.pil --hidden-import secretstorage \
  --hidden-import webview.platforms.qt \
  --exclude-module tkinter --exclude-module setuptools --exclude-module jinja2 --exclude-module markupsafe \
  --exclude-module pydoc --exclude-module gi --exclude-module plyer mediagrabber.py
if [ "$SPOTDL" != 0 ]; then wait "$SPOTDL" || { tail -40 build/spotdl.txt; exit 1; }; fi

IN=dist/MediaGrabber/_internal; QT="$IN/PySide6/Qt"
# Ce que l'application n'utilise pas. libqgtk3 remplacerait les sélecteurs de fichiers du bureau et demande GTK
rm -rf "$QT/qml" "$QT/plugins/platformthemes/libqgtk3.so" "$IN"/libgtk-3.so* "$IN"/libgdk-3.so* "$QT"/resources/qtwebengine_devtools_resources*.pak "$QT"/translations/*.qm
"$PY" slim_linux.py "$IN"
# D'habitude fournie par le bureau, et toujours prise chez lui d'abord : la nôtre ne sert que si elle manque (window/linux.py)
mkdir "$IN/secours"; cp -L "$(/sbin/ldconfig -p | awk '/libwayland-server\.so\.0 .*x86-64/ {print $NF; exit}')" "$IN/secours/libwayland-server.so.0"
# Copiés après coup : PyInstaller modifierait ces programmes, et spotDL ne le supporte pas
cp ffmpeg deno spotdl "$IN/"; strip "$IN/ffmpeg"

APP=build/MediaGrabber.AppDir
mkdir -p "$APP/usr/lib" installer_output
cp -a dist/MediaGrabber "$APP/usr/lib/mediagrabber"
"$PY" - "$APP" <<'P'
import sys
from PIL import Image
im = Image.open("mediagrabber.ico"); im.size = max(im.info["sizes"]); im.convert("RGBA").resize((256, 256), Image.LANCZOS).save(sys.argv[1] + "/mediagrabber.png")
P
ln -s mediagrabber.png "$APP/.DirIcon"
cat > "$APP/mediagrabber.desktop" <<'D'
[Desktop Entry]
Type=Application
Name=MediaGrabber
Comment=Download and convert videos and music
Comment[fr]=Télécharge et convertit vidéos et musique
Exec=MediaGrabber
Icon=mediagrabber
Categories=AudioVideo;Network;
StartupWMClass=MediaGrabber
Terminal=false
D
cat > "$APP/AppRun" <<'R'
#!/bin/sh
exec "$(dirname "$(readlink -f "$0")")/usr/lib/mediagrabber/MediaGrabber" "$@"
R
chmod +x "$APP/AppRun"

VERSION="$("$PY" -c 'import re; print(re.search(r"^VERSION\s*=\s*\"([^\"]*)\"", open("mediagrabber_app/version.py", encoding="utf-8").read(), re.M)[1])')"
OUT="installer_output/MediaGrabber_v${VERSION}_Linux.AppImage"
rm -f "$OUT"
# Sans FUSE : une machine de fabrication n'en a pas toujours
ARCH=x86_64 ./appimagetool --appimage-extract-and-run --no-appstream --mksquashfs-opt -Xcompression-level --mksquashfs-opt 22 --runtime-file runtime-x86_64 "$APP" "$OUT"
du -m "$OUT"
