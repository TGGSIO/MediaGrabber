#!/bin/bash
# Ouvre l'AppImage comme le ferait quelqu'un, avec des données à part, et essaie l'application qui en sort.
# Demande un écran, même faux : xvfb-run -a -s "-screen 0 1600x1000x24" bash tests/linux_app.sh captures
set -uo pipefail
OUT="$1"; mkdir -p "$OUT"; BOX="$(mktemp -d)"; export MEDIAGRABBER_HOME="$BOX/donnees"; DATA="$MEDIAGRABBER_HOME/MediaGrabber"; mkdir -p "$DATA"; bad=0
ok() { if [ "$1" = 0 ]; then echo "PASS $2"; else echo "FAIL $2"; bad=1; fi; }
waitlog() { for _ in $(seq 80); do grep -q "$1" "$DATA"/logs/*.log 2>/dev/null && return 0; sleep .5; done; return 1; }
shot() { import -window root "$OUT/$1.png" 2>/dev/null || true; }
APP="$BOX/Été 1/MediaGrabber.AppImage"; mkdir -p "$BOX/Été 1"; cp installer_output/*.AppImage "$APP"; chmod +x "$APP"
command -v openbox >/dev/null && { openbox >/dev/null 2>&1 & sleep 1; }

(cd "$BOX" && "$APP" --appimage-extract >/dev/null); IN="$BOX/squashfs-root/usr/lib/mediagrabber/_internal"; [ -d "$IN" ]; ok $? "AppImage lisible"
FF="$("$IN/ffmpeg" -hide_banner -encoders 2>/dev/null)"
for c in libx264 libmp3lame aac flac libopus libvorbis; do echo "$FF" | grep -qw "$c"; ok $? "ffmpeg sait faire $c"; done
"$IN/ffmpeg" -hide_banner -protocols 2>/dev/null | grep -qw https; ok $? "ffmpeg lit les liens sécurisés"
"$IN/deno" --version | head -1; ok $? "deno"
[ -d "$IN/curl_cffi" ]; ok $? "imitation d'un navigateur (Dailymotion la demande parfois)"
"$IN/spotdl" --version; ok $? "spotDL"

MISS="$(LD_LIBRARY_PATH="$IN:$IN/PySide6/Qt/lib:$IN/secours" ldd "$IN"/PySide6/Qt/libexec/QtWebEngineProcess "$IN"/PySide6/Qt/plugins/platforms/*.so "$IN"/PySide6/Qt/lib/libQt6*.so.6 | grep "not found" | sort -u)"
[ -z "$MISS" ]; ok $? "aucune bibliothèque ne manque"; echo "$MISS"

# Sans recherche de mise à jour : GitHub la refuse souvent à ses propres machines
echo '{"auto_update": false}' > "$DATA/config.json"
LANG=fr_FR.UTF-8 "$APP" > "$OUT/sortie.txt" 2>&1 & PID=$!
waitlog "Page prête"; ok $? "la page et le moteur se parlent"
sleep 5; kill -0 $PID; ok $? "application ouverte"; shot 6-application
command -v xprop >/dev/null && { xprop -root _NET_CLIENT_LIST | grep -q 0x; ok $? "fenêtre à l'écran"; }
"$APP" >/dev/null 2>&1; ok $? "2e ouverture : rend la main"
sleep 1; [ ! -e "$DATA/devant" ]; ok $? "la première a reçu la demande de passer devant"

# Le message d'un navigateur, envoyé au fichier AppImage
send() { python3 - "$APP" "$1" <<'P'
import json, struct, subprocess, sys
d = json.dumps({"url": sys.argv[2], "start": False}).encode()
r = subprocess.run([sys.argv[1], "chrome-extension://mchiifoadaijbpabjdpohboimmgkkpno/"], input=struct.pack("=I", len(d)) + d, stdout=subprocess.PIPE, timeout=30)
sys.exit(r.stdout[4:] != b'{"ok": true}')
P
}
send https://vimeo.com/1; ok $? "répond à l'extension du navigateur"
sleep 3; shot 7-lien-recu; [ -z "$(ls "$DATA/liens")" ]; ok $? "lien pris par l'application"
stop() { pkill -f usr/lib/mediagrabber/MediaGrabber; for _ in $(seq 20); do pgrep -f usr/lib/mediagrabber/MediaGrabber >/dev/null || return 0; sleep .5; done; return 1; }
stop; ok $? "application arrêtée"; wait $PID 2>/dev/null

# Application fermée : le message du navigateur l'ouvre
rm -f "$DATA"/logs/*.log; send https://vimeo.com/2; ok $? "répond aussi quand l'application est fermée"
waitlog "Page prête"; ok $? "et l'ouvre"
sleep 4; [ -z "$(ls "$DATA/liens")" ]; ok $? "avec le lien"; shot 8-ouverte-par-le-navigateur
stop
! grep -E -A12 "^[0-9-]+ [0-9:]+ (ERROR|CRITICAL|WARNING) " "$DATA"/logs/*.log; ok $? "journal sans erreur"
echo "--- sortie du programme"; tail -30 "$OUT/sortie.txt"
exit $bad
