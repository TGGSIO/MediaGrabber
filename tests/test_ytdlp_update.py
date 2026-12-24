"""Mise à jour yt-dlp : téléchargement réel + activation dans un processus neuf + repli si corrompu."""
import json, os, subprocess, sys, tempfile
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANDBOX = tempfile.mkdtemp(prefix="mg_upd_")
env = dict(os.environ, APPDATA=SANDBOX, PYTHONIOENCODING="utf-8")

def run(code):
    r = subprocess.run([sys.executable, "-c", code], cwd=PROJECT, env=env, capture_output=True, text=True, encoding="utf-8")
    return (r.stdout + r.stderr).strip()

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  ({extra})" if not cond else ""))
    if not cond: fails.append(name)

# 1. Téléchargement (on fait croire que la version en cours est ancienne)
out = run("from mediagrabber_app.logs import setup_logging; setup_logging()\n"
          "from mediagrabber_app import ytdlp_update as u\n"
          "u.current_version = lambda: '2020.01.01'\n"
          "print('NEW', u.check_and_download())")
check("téléchargement + SHA-256", "NEW 20" in out, out[-400:])
state_file = os.path.join(SANDBOX, "MediaGrabber", "ytdlp", "state.json")
st = json.load(open(state_file))
check("zip enregistré", os.path.isfile(st["file"]) and not st["bad"], st)

# 2. Même version que l'intégrée -> pas activé (évite les retours en arrière)
bundled = run("from mediagrabber_app import ytdlp_update as u; print(u.bundled_version())").split()[-1]
json.dump({**st, "version": bundled}, open(state_file, "w"))
out = run("from mediagrabber_app import ytdlp_update as u; print('ACT', u.activate())")
check("pas activé si pas plus récent", "ACT None" in out, out)

# 3. Plus récent que l'intégré -> chargé depuis le zip, au démarrage suivant
st["version"] = "2099.01.01"; json.dump(st, open(state_file, "w"))
out = run("from mediagrabber_app import ytdlp_update as u; v=u.activate()\n"
          "import yt_dlp, yt_dlp_ejs; print('ACT', v); print('FROM', yt_dlp.__file__); print('EJS', yt_dlp_ejs.__file__)\n"
          "from yt_dlp import YoutubeDL; YoutubeDL({'quiet':True}); print('OK')")
check("activé depuis le zip", "ACT 2099.01.01" in out and ".zip" in out.split("FROM")[1].split("\n")[0], out[-500:])
check("forme déjà compilée utilisée", "__init__.pyc" in out.split("FROM")[1].split("\n")[0], out[-300:])
check("yt_dlp_ejs aussi depuis le zip", ".zip" in out.split("EJS")[1].split("\n")[0] if "EJS" in out else False, out[-300:])
check("yt-dlp du zip fonctionne", out.endswith("OK"), out[-300:])

import zipfile
other = os.path.join(SANDBOX, "MediaGrabber", "ytdlp", "autre.zip")        # préparé par une autre version de Python
with zipfile.ZipFile(st["file"]) as a, zipfile.ZipFile(other, "w", zipfile.ZIP_DEFLATED) as b:
    for n in a.namelist(): b.writestr(n, b"\0\0\r\n" + a.read(n)[4:] if n.endswith(".pyc") else a.read(n))
json.dump({**st, "file": other}, open(state_file, "w"))
out = run("from mediagrabber_app import ytdlp_update as u; m = u.load(); m.YoutubeDL({'quiet': True}); print('AUTRE', m.__file__)")
check("autre version de Python : recompilé, pas d'erreur", "autre.zip" in out.split("AUTRE")[-1] and out.rstrip().endswith("__init__.py"), out[-400:])

# 4. Zip corrompu -> repli sur la version intégrée, marqué "bad"
bad = os.path.join(SANDBOX, "MediaGrabber", "ytdlp", "bad.zip"); open(bad, "wb").write(b"pas un zip")
json.dump({"file": bad, "version": "2099.01.01", "bad": False}, open(state_file, "w"))
out = run("from mediagrabber_app.logs import setup_logging; setup_logging()\n"
          "from mediagrabber_app import ytdlp_update as u; v=u.activate()\n"
          "import yt_dlp; print('ACT', v); print('FROM', yt_dlp.__file__)")
check("repli si zip corrompu", "ACT None" in out and "site-packages" in out, out[-400:])
check("zip corrompu marqué", json.load(open(state_file))["bad"] is True)

print("\nRESULTAT:", "TOUT OK" if not fails else f"{len(fails)} ECHEC(S): {fails}")
