"""Extension du navigateur : le message reçu, le lien déposé, l'installation, et ce que l'application en fait. Sans navigateur ni internet."""
import base64, hashlib, json, os, struct, subprocess, sys, tempfile, threading, time
SANDBOX = tempfile.mkdtemp(prefix="mg_ext_")
os.environ["APPDATA"] = os.environ["LOCALAPPDATA"] = os.environ["MEDIAGRABBER_HOME"] = SANDBOX
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT); os.chdir(PROJECT)
WIN, LINUX = sys.platform == "win32", sys.platform == "linux"

# Registre et dossiers personnels remplacés par des faux : rien n'est écrit chez l'utilisateur
import types
keys = {}
if WIN:
    class Key:
        def __init__(s, name): s.name = name
        def __enter__(s): return s
        def __exit__(s, *a): pass
    fake = types.ModuleType("winreg"); fake.HKEY_CURRENT_USER = "HKCU"; fake.REG_SZ = 1
    fake.CreateKey = lambda root, name: Key(name); fake.SetValueEx = lambda k, n, z, t, v: keys.__setitem__(k.name, v)
    real_reg = sys.modules.get("winreg")
else:
    os.environ["HOME"] = SANDBOX; BASE = SANDBOX + ("/.config/" if LINUX else "/Library/Application Support/"); CHROME = BASE + ("google-chrome" if LINUX else "Google/Chrome"); os.makedirs(CHROME)

from mediagrabber_app import browser, instance
from mediagrabber_app.i18n import LANGUAGES
from mediagrabber_app.logs import setup_logging; setup_logging()
from mediagrabber_app.engine import core, settings

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  ({extra})" if extra != "" and not cond else ""), flush=True)
    if not cond: fails.append(name)
threading.Timer(60, lambda: (print("FAIL délai", flush=True), os._exit(2))).start()

# ── Les fichiers de l'extension ─────────────────────────────────────────────
man = json.load(open("extension/manifest.json", encoding="utf-8"))
ident = "".join(chr(97 + int(c, 16)) for c in hashlib.sha256(base64.b64decode(man["key"])).hexdigest()[:32])
check("identifiant de l'extension", ident == browser.CHROME_ID, ident)
check("pas d'accès à tous les sites", man["permissions"] == ["nativeMessaging", "contextMenus", "activeTab", "storage", "scripting"] and man["host_permissions"] == man["content_scripts"][0]["matches"]
      and all(m.startswith("*://*.") and m.endswith("/*") and m.count(".") >= 2 for m in man["content_scripts"][0]["matches"]))
texts = {l: json.load(open(f"extension/_locales/{l}/messages.json", encoding="utf-8")) for l in os.listdir("extension/_locales")}
LOCALES = {"zh": "zh_CN", "tl": "fil"}
check("l'extension parle les langues de l'application", set(texts) == {LOCALES.get(c.lower(), c.lower()) for c, _ in LANGUAGES}, sorted(texts))
check("mêmes textes dans toutes les langues", all(t.keys() == texts["en"].keys() and all(v["message"].strip() for v in t.values()) for t in texts.values()))
code = "".join(open(f"extension/{f}", encoding="utf-8").read() for f in ("background.js", "video.js", "popup.js"))
check("rien ne part sur internet", not any(w in code for w in ("fetch(", "XMLHttpRequest", "WebSocket", "sendBeacon", "innerHTML", "eval(")))

# ── Liens acceptés ──────────────────────────────────────────────────────────
good = ["https://www.youtube.com/watch?v=abc&list=x", "http://a.fr/é%20b"]
bad = ["", None, 3, "file:///C:/x", "javascript:alert(1)", "https://a.fr/ b", "https://a.fr/\n", 'https://a.fr/"x', "https://a.fr/" + "x" * 2100, "--exec", ["https://a.fr/x"]]
check("liens web seulement", all(browser.clean_url(u) == u for u in good) and not any(browser.clean_url(u) for u in bad))

# ── Le vrai programme, lancé comme le fait un navigateur ────────────────────
lock = instance.acquire(); check("application vue comme ouverte", instance.running())
def host(msg, args=(f"chrome-extension://{browser.CHROME_ID}/",), raw=None):
    data = raw if raw is not None else json.dumps(msg).encode()
    r = subprocess.run([sys.executable, "mediagrabber.py", *args], input=struct.pack("=I", len(data)) + data, capture_output=True, timeout=20)
    return json.loads(r.stdout[4:]) if len(r.stdout) > 4 and struct.unpack("=I", r.stdout[:4])[0] == len(r.stdout) - 4 else r.stdout + r.stderr
t0 = time.monotonic(); r = host({"url": good[0], "start": True}); sec = time.monotonic() - t0
check("lien reçu, réponse propre", r == {"ok": True}, r); check("réponse rapide", sec < 3, sec)
check("Firefox aussi", host({"url": good[1]}, ("C:\\x\\firefox.json", browser.FIREFOX_ID)) == {"ok": True})
check("liens repris une seule fois, dans l'ordre", browser.pick_up() == [(good[0], True), (good[1], False)] and browser.pick_up() == [])
check("mauvais lien refusé", host({"url": "file:///C:/x"}) == {"ok": False} and host(None, raw=b"[1]") == {"ok": False} and host(None, raw=b"pas du json") == {"ok": False} and browser.pick_up() == [])
check("autre extension : pas un appel", not browser.is_host_call(["x", "chrome-extension://" + "a" * 32 + "/"]) and not browser.is_host_call(["x"]))
browser.drop(good[0]); p = os.path.join(browser.INBOX, os.listdir(browser.INBOX)[0]); json.dump({"url": good[0], "at": time.time() - 900}, open(p, "w"))
open(os.path.join(browser.INBOX, "1.json"), "w").write("cassé"); check("lien oublié ou fichier abîmé : ignoré et retiré", browser.pick_up() == [] and os.listdir(browser.INBOX) == [])
opened = []; real_popen = browser.subprocess.Popen
if WIN:
    browser.subprocess.Popen = lambda cmd, **k: opened.append((cmd, k.get("creationflags"))); browser._open_app(); browser.subprocess.Popen = real_popen
    check("application lancée à part du navigateur", len(opened) == 1 and opened[0][1] & 0x01000000 and opened[0][0][-1].endswith("mediagrabber.py"), opened)

# ── Installation ────────────────────────────────────────────────────────────
if WIN: sys.modules["winreg"] = fake
folder = browser.install()
check("dossier prêt à glisser", os.path.isfile(os.path.join(browser.COPY, "manifest.json")) and os.path.dirname(browser.COPY) == folder)
if WIN:
    check("présenté aux navigateurs", len(keys) == 6 and all(k.endswith(browser.HOST) for k in keys) and all(os.path.isfile(v) for v in keys.values()), keys)
    chrome = json.load(open(next(v for k, v in keys.items() if "Chrome" in k))); fox = json.load(open(next(v for k, v in keys.items() if "Mozilla" in k)))
else:
    chrome = json.load(open(f"{CHROME}/NativeMessagingHosts/{browser.HOST}.json")); fox = json.load(open((SANDBOX + "/.mozilla/native-messaging-hosts/" if LINUX else BASE + "Mozilla/NativeMessagingHosts/") + browser.HOST + ".json"))
    check("rien pour un navigateur absent", not os.path.exists(BASE + ("vivaldi" if LINUX else "Vivaldi")))
check("seule notre extension est acceptée", chrome["allowed_origins"] == [f"chrome-extension://{browser.CHROME_ID}/"] and fox["allowed_extensions"] == [browser.FIREFOX_ID] and "allowed_origins" not in fox)
data = json.dumps({"url": good[0]}).encode()
r = subprocess.run([chrome["path"], chrome["allowed_origins"][0]], input=struct.pack("=I", len(data)) + data, capture_output=True, timeout=20)
check("le programme annoncé au navigateur répond", r.stdout[4:] == b'{"ok": true}', r.stdout + r.stderr); browser.pick_up()

# ── Dans l'application ──────────────────────────────────────────────────────
e = core.Engine(); e._fill_titles = lambda urls: None; ran = []; e._dl_worker = lambda url, *a, **k: (ran.append(url), e._finish_ok(SANDBOX, []))
threading.Thread(target=e._clip_watch, daemon=True).start(); time.sleep(.2)
browser.drop(good[0]); time.sleep(.9); ev = [(k, d) for _, k, d in e._events]
check("lien montré dans la fenêtre, sans rien lancer", ("browser", good[0]) in ev and not ran and not e._queue)
browser.drop(good[1], True); time.sleep(1); ev = [(k, d) for _, k, d in e._events if k == "browser_added"]
check("« tout de suite » : lancé", ran == [good[1]] and ev[0][1]["ok"], (ran, ev))
shown = []; settings.open_in_explorer = shown.append
check("bouton Installer des réglages", e.extension_install() == {"ok": True} and shown == [folder] and e._config["extension"])
real = browser.install; browser.install = lambda: (_ for _ in ()).throw(OSError("disque plein"))
check("installation impossible : c'est dit", e.extension_install()["text"] == "disque plein"); browser.install = real; e.close()

print(f"\nRESULTAT: {'TOUT OK' if not fails else fails}", flush=True); sys.stdout.flush(); os._exit(bool(fails))
