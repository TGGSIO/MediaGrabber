#!/bin/bash
# L'AppImage dans un écran Wayland, celui des bureaux récents (Sway, sans écran réel). dbus-run-session -- bash tests/linux_wayland.sh captures
set -uo pipefail
mkdir -p "$1"; OUT="$(realpath "$1")"; HERE="$(cd "$(dirname "$0")" && pwd)"; BOX="$(mktemp -d)"; bad=0
ok() { if [ "$1" = 0 ]; then echo "PASS $2"; else echo "FAIL $2"; bad=1; fi; }
export XDG_RUNTIME_DIR="$BOX/run" MEDIAGRABBER_HOME="$BOX/donnees" XDG_SESSION_TYPE=wayland WLR_BACKENDS=headless WLR_RENDERER=pixman WLR_LIBINPUT_NO_DEVICES=1; unset DISPLAY WAYLAND_DISPLAY
mkdir -p -m 700 "$XDG_RUNTIME_DIR"; mkdir -p "$MEDIAGRABBER_HOME/MediaGrabber"; echo '{"auto_update": false}' > "$MEDIAGRABBER_HOME/MediaGrabber/config.json"
printf 'xwayland disable\noutput HEADLESS-1 resolution 1400x900\ndefault_border normal\nfor_window [app_id=".*"] floating enable\n' > "$BOX/sway"
sway -c "$BOX/sway" > "$OUT/sway.txt" 2>&1 & sleep 3
export WAYLAND_DISPLAY="$(basename "$(ls "$XDG_RUNTIME_DIR"/wayland-? | head -1)")"
chmod +x "$HERE"/../installer_output/*.AppImage; "$HERE"/../installer_output/*.AppImage > "$OUT/sortie-wayland.txt" 2>&1 & PID=$!
for _ in $(seq 60); do grep -q "Page prête" "$MEDIAGRABBER_HOME"/MediaGrabber/logs/*.log 2>/dev/null && break; sleep .5; done
grep -q "Page prête" "$MEDIAGRABBER_HOME"/MediaGrabber/logs/*.log; ok $? "Wayland : la page et le moteur se parlent"
sleep 5; kill -0 $PID; ok $? "Wayland : application ouverte"
PY="$(pgrep -f usr/lib/mediagrabber/MediaGrabber | tail -1)"; grep -q libwayland-client "/proc/$PY/maps"; ok $? "Wayland : c'est bien lui qui affiche"
grim "$OUT/e1-wayland.png"; ok $? "Wayland : capture"
! grep -E " (ERROR|CRITICAL) " "$MEDIAGRABBER_HOME"/MediaGrabber/logs/*.log; ok $? "Wayland : journal sans erreur"
pkill -f usr/lib/mediagrabber/MediaGrabber; tail -12 "$OUT/sortie-wayland.txt"; exit $bad
