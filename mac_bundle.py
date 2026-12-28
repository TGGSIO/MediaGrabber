"""Finitions Mac, appelées par build_mac.sh : fiche de l'application (info) et image disque (dmg)."""
import os
import platform
import plistlib
import re
import sys

from PIL import Image, ImageDraw, ImageFont

action, app = sys.argv[1:3]
VERSION = re.search(r'^VERSION\s*=\s*"([^"]*)"', open("mediagrabber_app/version.py", encoding="utf-8").read(), re.M)[1]


def info():
    path = os.path.join(app, "Contents", "Info.plist")
    with open(path, "rb") as f: d = plistlib.load(f)
    d.update({
        "CFBundleShortVersionString": VERSION, "CFBundleVersion": VERSION, "CFBundleDisplayName": "MediaGrabber",
        "LSMinimumSystemVersion": "13.0" if platform.machine() == "arm64" else "12.0", "NSHighResolutionCapable": True, "LSApplicationCategoryType": "public.app-category.utilities",
        "CFBundleDevelopmentRegion": "fr", "CFBundleLocalizations": ["fr", "en", "es", "de", "it", "pt-BR"], "NSHumanReadableCopyright": "© 2026 Thomas Joao, licence MIT",
        "NSAppleEventsUsageDescription": "Pour éteindre le Mac à la fin des téléchargements, si tu le demandes.",
        "NSLocalNetworkUsageDescription": "Pour envoyer un fichier à ton téléphone avec le QR code.",
    })
    with open(path, "wb") as f: plistlib.dump(d, f)


def background(path):
    """Fond de l'image disque : une flèche de l'application vers le dossier Applications."""
    k = 2; im = Image.new("RGB", (600 * k, 380 * k), "#f5f5f7"); d = ImageDraw.Draw(im)
    font = lambda n: ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", n * k)
    d.text((300 * k, 56 * k), "Glisse MediaGrabber dans Applications", "#1d1d1f", font(21), anchor="mm")
    d.text((300 * k, 84 * k), "Drag MediaGrabber into Applications", "#6e6e73", font(14), anchor="mm")
    d.line([(262 * k, 205 * k), (336 * k, 205 * k)], "#0071e3", 5 * k)
    d.polygon([(332 * k, 191 * k), (354 * k, 205 * k), (332 * k, 219 * k)], "#0071e3")
    im.save(path, dpi=(144, 144))


def dmg():
    import dmgbuild
    out = f"installer_output/MediaGrabber_v{VERSION}_Mac_{'Apple' if platform.machine() == 'arm64' else 'Intel'}.dmg"
    background("build/fond.png")
    if os.path.exists(out): os.remove(out)
    dmgbuild.build_dmg(out, "MediaGrabber", settings={
        "files": [app], "symlinks": {"Applications": "/Applications"}, "background": "build/fond.png", "icon": "mediagrabber.icns",
        "format": "ULMO", "window_rect": ((200, 200), (600, 400)), "default_view": "icon-view", "icon_size": 112, "text_size": 13,
        "icon_locations": {"MediaGrabber.app": (150, 205), "Applications": (450, 205)}})
    print(out, f"{os.path.getsize(out) / 1048576:.0f} Mo")


{"info": info, "dmg": dmg}[action]()
