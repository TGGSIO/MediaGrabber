#!/bin/bash
# Installe l'image disque comme le ferait quelqu'un, dans un dossier à part, et essaie l'application qui en sort.
set -uo pipefail
OUT="$1"; mkdir -p "$OUT"; BOX="$(mktemp -d)"; export MEDIAGRABBER_HOME="$BOX/donnees"; mkdir -p "$MEDIAGRABBER_HOME"; bad=0
ok() { if [ "$1" = 0 ]; then echo "PASS $2"; else echo "FAIL $2"; bad=1; fi; }
hdiutil attach -nobrowse -readonly -mountpoint "$BOX/dmg" installer_output/*.dmg >/dev/null; ok $? "image disque lisible"
cp -R "$BOX/dmg/MediaGrabber.app" "$BOX/"; hdiutil detach "$BOX/dmg" >/dev/null
APP="$BOX/MediaGrabber.app"; IN="$APP/Contents/Frameworks"
codesign --verify --deep --strict "$APP"; ok $? "signature locale"
file "$APP/Contents/MacOS/MediaGrabber"
FF="$("$IN/ffmpeg" -hide_banner -encoders 2>/dev/null)"
for c in libx264 libmp3lame aac flac libopus libvorbis; do echo "$FF" | grep -qw "$c"; ok $? "ffmpeg sait faire $c"; done
"$IN/ffmpeg" -hide_banner -protocols 2>/dev/null | grep -qw https; ok $? "ffmpeg lit les liens sécurisés"
"$IN/deno" --version | head -1; ok $? "deno"
[ -d "$IN/curl_cffi" ]; ok $? "imitation d'un navigateur (Dailymotion la demande parfois)"
if [ "$(uname -m)" = arm64 ]; then "$IN/spotdl" --version; ok $? "spotDL"; fi
# Sans recherche de mise à jour : GitHub la refuse souvent à ses propres machines
mkdir -p "$MEDIAGRABBER_HOME/MediaGrabber"; echo '{"auto_update": false}' > "$MEDIAGRABBER_HOME/MediaGrabber/config.json"
"$APP/Contents/MacOS/MediaGrabber" & PID=$!
for i in $(seq 40); do grep -q "Démarrage" "$MEDIAGRABBER_HOME"/MediaGrabber/logs/*.log 2>/dev/null && break; sleep .5; done
sleep 9; kill -0 $PID; ok $? "application ouverte"
grep -q "Page prête" "$MEDIAGRABBER_HOME"/MediaGrabber/logs/*.log; ok $? "la page et le moteur se parlent"
screencapture -x "$OUT/6-application.png"
# Le message d'un navigateur, envoyé au programme fabriqué
python3 - "$APP/Contents/MacOS/MediaGrabber" <<'P'
import json, struct, subprocess, sys
d = json.dumps({"url": "https://vimeo.com/1", "start": False}).encode()
r = subprocess.run([sys.argv[1], "chrome-extension://mchiifoadaijbpabjdpohboimmgkkpno/"], input=struct.pack("=I", len(d)) + d, capture_output=True, timeout=30)
sys.exit(r.stdout[4:] != b'{"ok": true}')
P
ok $? "répond à l'extension du navigateur"
sleep 3; screencapture -x "$OUT/7-lien-recu.png"
kill $PID; wait $PID 2>/dev/null
! grep -E -A8 "^[0-9-]+ [0-9:]+ (ERROR|CRITICAL|WARNING) " "$MEDIAGRABBER_HOME"/MediaGrabber/logs/*.log; ok $? "journal sans erreur"
exit $bad
