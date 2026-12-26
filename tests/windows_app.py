"""
Essaie l'application Windows fabriquée, comme tests/mac_app.sh pour Mac.
  python tests/windows_app.py captures                  dist\\MediaGrabber, sans rien installer
  python tests/windows_app.py captures --installateur   installe, essaie, désinstalle (machines de GitHub)
Réglages et historique : dossiers temporaires.
"""
import ctypes, glob, json, os, re, struct, subprocess, sys, tempfile, time, winreg
from ctypes import wintypes as W

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, PROJECT); os.chdir(PROJECT)
BOX = tempfile.mkdtemp(prefix="mg_win_"); ENV = dict(os.environ, APPDATA=BOX, LOCALAPPDATA=BOX)
from test_interface_photo import capture
SETUP = "--installateur" in sys.argv; OUT = sys.argv[1] if len(sys.argv) > 1 else "captures"; os.makedirs(OUT, exist_ok=True)
KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\MediaGrabber_is1"
VERSION = re.search(r'^VERSION\s*=\s*"([^"]+)"', open("mediagrabber_app/version.py", encoding="utf-8").read(), re.M).group(1)
fails = []


def check(name, ok, info=""):
    print("PASS" if ok else "FAIL", name, "" if ok or info == "" else f" ({info})", flush=True)
    if not ok: fails.append(name)


def installed():
    for root in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        for view in (winreg.KEY_WOW64_64KEY, winreg.KEY_WOW64_32KEY):
            try:
                with winreg.OpenKey(root, KEY, 0, winreg.KEY_READ | view) as k: return winreg.QueryValueEx(k, "DisplayVersion")[0]
            except OSError: pass


def until(f, sec):
    end = time.monotonic() + sec
    while time.monotonic() < end:
        if f(): return True
        time.sleep(.3)
    return bool(f())


def output(name, *args):
    r = subprocess.run([os.path.join(INNER, name), *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90, env=ENV)
    return r.stdout if r.returncode == 0 else ""


def window(pid):
    """La fenêtre visible de ce programme."""
    u = ctypes.WinDLL("user32"); seen = []; proto = ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
    def look(hwnd, _):
        p = W.DWORD(); u.GetWindowThreadProcessId(W.HWND(hwnd), ctypes.byref(p)); r = W.RECT(); u.GetClientRect(W.HWND(hwnd), ctypes.byref(r))
        if p.value == pid and u.IsWindowVisible(W.HWND(hwnd)) and r.right > 300: seen.append(hwnd)
        return True
    u.EnumWindows(proto(look), 0); return seen[0] if seen else None


def logs(): return "".join(open(f, encoding="utf-8", errors="replace").read() for f in glob.glob(BOX + r"\MediaGrabber\logs\*.log"))


# Sans recherche de mise à jour : GitHub la refuse souvent à ses propres machines
os.makedirs(BOX + r"\MediaGrabber"); json.dump({"auto_update": False, "clipboard_watch": False}, open(BOX + r"\MediaGrabber\config.json", "w"))

if SETUP:
    if installed(): sys.exit(f"MediaGrabber {installed()} est déjà installé ici : l'essai le remplacerait puis l'effacerait. Rien n'a été fait.")
    setups = glob.glob(r"installer_output\*.exe"); check("un seul installateur", len(setups) == 1, setups)
    APP = os.path.join(BOX, "app")
    r = subprocess.run([setups[0], "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/CURRENTUSER", f"/DIR={APP}"], env=ENV, timeout=300)
    check("installation", r.returncode == 0, r.returncode); check("version annoncée à Windows", installed() == VERSION, installed())
    # Après une installation silencieuse (mise à jour), l'application se relance seule. On la ferme pour ouvrir la nôtre
    ps = "Get-Process MediaGrabber -ErrorAction SilentlyContinue | Where-Object Path -eq '%s'" % os.path.join(APP, "MediaGrabber.exe").replace("'", "''")
    found = lambda: subprocess.run(["powershell", "-NoProfile", "-Command", ps + " | ForEach-Object Id"], capture_output=True, text=True).stdout.split()
    check("relancée après l'installation", until(found, 20)); time.sleep(3)
    for pid in found(): subprocess.run(["taskkill", "/F", "/T", "/PID", pid], capture_output=True)
    for f in glob.glob(BOX + r"\MediaGrabber\logs\*.log"): os.remove(f)
else:
    APP = os.path.abspath(r"dist\MediaGrabber")
EXE, INNER = os.path.join(APP, "MediaGrabber.exe"), os.path.join(APP, "_internal")

info = subprocess.run(["powershell", "-NoProfile", "-Command", "[Console]::OutputEncoding=[Text.Encoding]::UTF8; $v=(Get-Item -LiteralPath $env:MG_EXE).VersionInfo; $v.ProductName; $v.ProductVersion; $v.LegalCopyright"],
                      capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, MG_EXE=EXE)).stdout.split("\n")
check("nom, version et licence du programme", info[0] == "MediaGrabber" and info[1].startswith(VERSION) and "MIT" in info[2], info)
codecs = output("ffmpeg.exe", "-hide_banner", "-encoders").split()
for c in ("libx264", "libmp3lame", "aac", "flac", "libopus", "libvorbis"): check(f"ffmpeg sait faire {c}", c in codecs)
check("ffmpeg lit les liens sécurisés", "https" in output("ffmpeg.exe", "-hide_banner", "-protocols").split())
for tool in ("deno", "spotdl"):
    want = re.search(r'^VERSION\s*=\s*"([^"]+)"', open(f"download_{tool}.py", encoding="utf-8").read(), re.M).group(1); got = output(f"{tool}.exe", "--version")
    check(f"{tool} {want}", want in got, got[:80])

app = subprocess.Popen([EXE], env=ENV)
try:
    check("la page et le moteur se parlent", until(lambda: "Page prête" in logs(), 60)); time.sleep(3)
    check("application ouverte", app.poll() is None and window(app.pid))
    if window(app.pid): capture(window(app.pid), os.path.join(OUT, "windows-1-application.png"))
    data = json.dumps({"url": "https://vimeo.com/1", "start": False}).encode()      # le message d'un navigateur, envoyé au programme fabriqué
    r = subprocess.run([EXE, "chrome-extension://mchiifoadaijbpabjdpohboimmgkkpno/"], input=struct.pack("=I", len(data)) + data, capture_output=True, timeout=30, env=ENV)
    check("répond à l'extension du navigateur", r.stdout[4:] == b'{"ok": true}', r.stdout + r.stderr); time.sleep(3)
    if window(app.pid): capture(window(app.pid), os.path.join(OUT, "windows-2-lien-recu.png"))
finally:
    subprocess.run(["taskkill", "/F", "/T", "/PID", str(app.pid)], capture_output=True)
bad = [l for l in logs().splitlines() if re.match(r"[0-9-]+ [0-9:]+ (ERROR|CRITICAL|WARNING) ", l)]; check("journal sans erreur", not bad, bad[:5])

if SETUP:
    time.sleep(2); subprocess.run([os.path.join(APP, "unins000.exe"), "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"], env=ENV, timeout=120)
    check("désinstallation complète", until(lambda: not os.path.exists(APP) and not installed(), 40), os.listdir(APP) if os.path.exists(APP) else installed())
print(f"\nRESULTAT: {'TOUT OK' if not fails else fails}", flush=True); sys.exit(bool(fails))
