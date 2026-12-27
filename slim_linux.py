"""Retire de l'application Linux fabriquée les parties de Qt dont rien ne se sert. Lancé par build_linux.sh."""
import glob
import os
import re
import subprocess
import sys

inside = sys.argv[1]; qt = os.path.join(inside, "PySide6", "Qt")
before = sum(os.path.getsize(p) for p in glob.glob(inside + "/**", recursive=True) if os.path.isfile(p) and not os.path.islink(p))

# Textes du moteur d'affichage (menus, messages) : l'application a les siens, dans ses 25 langues
for p in glob.glob(qt + "/translations/qtwebengine_locales/*.pak"):
    if os.path.basename(p) != "en-US.pak": os.remove(p)


def needs(path):
    r = subprocess.run(["objdump", "-p", path], capture_output=True, text=True, check=True)
    return set(re.findall(r"^\s*NEEDED\s+(\S+)", r.stdout, re.M))


# Bibliothèques Qt : seulement celles que l'application, ou une autre bibliothèque gardée, demande
libs = {os.path.basename(p): p for p in glob.glob(qt + "/lib/libQt6*.so.6")}
others = [p for p in glob.glob(inside + "/**", recursive=True) if os.path.isfile(p) and os.path.basename(p) not in libs]
todo = set()
for p in others:
    with open(p, "rb") as f: elf = f.read(4) == b"\x7fELF"
    if elf: todo |= needs(p)
kept = set()
while todo:
    name = todo.pop()
    if name in libs and name not in kept: kept.add(name); todo |= needs(libs[name])
for name in libs.keys() - kept: os.remove(libs[name])
for p in glob.glob(inside + "/**", recursive=True):
    if os.path.islink(p) and not os.path.exists(p): os.remove(p)

after = sum(os.path.getsize(p) for p in glob.glob(inside + "/**", recursive=True) if os.path.isfile(p) and not os.path.islink(p))
print(f"Qt allégé : {len(libs) - len(kept)} bibliothèques en moins, {before / 1048576:.0f} -> {after / 1048576:.0f} Mo")
