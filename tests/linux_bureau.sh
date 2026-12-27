#!/bin/bash
# L'AppImage dans un vrai bureau Linux (XFCE), avec un vrai navigateur et de vrais téléchargements. Pour une machine jetable :
# les réglages sont écrits à leur place habituelle. xvfb-run -a -s "-screen 0 1600x1000x24" dbus-run-session -- bash tests/linux_bureau.sh captures
set -uo pipefail
mkdir -p "$1"; OUT="$(realpath "$1")"; HERE="$(cd "$(dirname "$0")" && pwd)"
export XDG_CURRENT_DESKTOP=XFCE DESKTOP_SESSION=xfce XDG_SESSION_TYPE=x11 LANG=fr_FR.UTF-8 XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-$(mktemp -d)}"
unset WAYLAND_DISPLAY
mkdir -p ~/.config/xdg-desktop-portal ~/.config/google-chrome ~/Downloads
printf '[preferred]\ndefault=gtk\n' > ~/.config/xdg-desktop-portal/portals.conf        # comme Xubuntu
mkdir -p ~/.config/xfce4; echo 'WebBrowser=google-chrome' > ~/.config/xfce4/helpers.rc          # un navigateur choisi, comme sur un vrai poste
dbus-update-activation-environment --all 2>/dev/null
xfce4-session > "$OUT/bureau.txt" 2>&1 & sleep 7
dbus-monitor "interface='org.freedesktop.Notifications',member='Notify'" > "$OUT/notifications.txt" 2>/dev/null &
APP="$HOME/Applications/MediaGrabber.AppImage"; mkdir -p "$(dirname "$APP")"; cp "$HERE"/../installer_output/*.AppImage "$APP"; chmod +x "$APP"
timeout 540 python3 "$HERE/linux_bureau.py" "$APP" "$OUT"
