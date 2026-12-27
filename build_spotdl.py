"""
Fabrique spotDL pour Linux, à côté de ce fichier. Lancé par build_linux.sh, dans un environnement à part (python -m venv).
Celui que spotDL publie demande un Linux de 2024 ou plus récent : on refait le même ici, qui marche sur les plus anciens.
Même recette que la leur : https://github.com/spotDL/spotify-downloader/blob/v4.5.0/scripts/build.py
"""
import os
import re
import sys
from importlib.metadata import requires

import PyInstaller.__main__
import pykakasi
import yt_dlp
import ytmusicapi

WORK = os.path.abspath(sys.argv[1]); START = os.path.join(WORK, "start_spotdl.py")
os.makedirs(WORK, exist_ok=True)
with open(START, "w", encoding="utf-8") as f: f.write("from spotdl import console_entry_point\n\nconsole_entry_point()\n")
folder = lambda module, name: os.path.join(os.path.dirname(module.__file__), name)
modules = sorted({re.match(r"[\w.-]+", r)[0] for r in requires("spotdl") if "extra ==" not in r})
PyInstaller.__main__.run([
    START, "--noconfirm", "--onefile", "--console", "--name", "spotdl", "--distpath", ".", "--workpath", WORK, "--specpath", WORK,
    "--add-data", folder(ytmusicapi, "locales") + ":ytmusicapi/locales", "--add-data", folder(pykakasi, "data") + ":pykakasi/data",
    "--additional-hooks-dir", folder(yt_dlp, "__pyinstaller"), "--collect-all", "spotdl", *(f"--collect-all={m}" for m in modules)])
