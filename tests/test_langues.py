"""
Les 25 langues dans la VRAIE fenêtre, à sa plus petite taille : rien d'oublié, rien de coupé, rien qui dépasse ;
arabe, persan et ourdou : tout est retourné. Réglages et historique : dossiers temporaires. Aucun accès à internet.

    test_langues.py [--photos DOSSIER] [CODE…]        sans code : toutes, en trois fenêtres à la fois
"""
import json, os, subprocess, sys, tempfile, threading, time, traceback

args = sys.argv[1:]; SHOTS = ""
if "--photos" in args: i = args.index("--photos"); SHOTS = os.path.abspath(args[i + 1]); del args[i:i + 2]
SANDBOX = tempfile.mkdtemp(prefix="mg_langues_")
os.environ["APPDATA"] = os.environ["LOCALAPPDATA"] = SANDBOX
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT); os.chdir(PROJECT)
from mediagrabber_app import i18n
CODES = [c for c, _ in i18n.LANGUAGES]

if not args:
    runs = [subprocess.Popen([sys.executable, __file__, *(["--photos", SHOTS] if SHOTS else []), *CODES[k::3]], stdout=subprocess.PIPE, text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}) for k in range(3)]
    out = [r.communicate()[0] for r in runs]; bad = [r.returncode for r in runs if r.returncode]
    print("\n".join(l for o in out for l in o.splitlines() if l.startswith(("PASS", "FAIL"))))
    print(f"\nRESULTAT: {'TOUT OK' if not bad else 'ECHEC(S)'}"); sys.exit(bool(bad))

from mediagrabber_app import paths, storage, utils
from mediagrabber_app.logs import setup_logging; setup_logging()
from mediagrabber_app.window import app

OUT = os.path.join(SANDBOX, "Sorties"); os.makedirs(OUT); URL = "https://www.youtube.com/watch?v=test0000001"
storage.save_json(paths.CONFIG_FILE, {"appearance": "light", "out_folder": OUT, "conv_folder": OUT, "auto_update": False, "clipboard_watch": False, "format_key": "fmt_mp4_720", "subtitle_mode": "all"})
for f in (paths.ONBOARDING_FLAG, paths.FIRST_RUN): storage.save_json(f, {})
results = []


def check(name, ok, info=""):
    results.append(bool(ok)); print("PASS" if ok else "FAIL", name, "" if ok else f" ({info})", flush=True)


# Ce qui dépasse de la page (hors éléments repliés exprès), ou un bouton dont le texte est coupé ou passe sur deux lignes
CUT = """const vis=e=>e.offsetParent&&getComputedStyle(e).visibility!=='hidden'&&e.clientHeight+(getComputedStyle(e).display==='inline')>0&&!e.closest('.cut:not(.o)'), m=document.querySelector('#main').getBoundingClientRect(), out=e=>{const r=e.getBoundingClientRect(); return e.closest('#main')&&(r.right>m.right+1||r.left<m.left-1)};
  return [...document.querySelectorAll('#nav button span,.page:not([hidden]) :is(.btn,.pop,.seg button,h1,h2,h3,.lab,.val,.link,.disc,.sw,.txt,.acts,.end,.cut)')].filter(vis)
    .filter(e=>(e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!=='inline'&&!e.matches('.cutword,.end,.acts'))||out(e)||(e.matches('.btn,.pop,.seg button,.link')&&e.getBoundingClientRect().height>44)||(e.matches('.cut')&&e.clientHeight>31)||(e.matches('h1')&&e.scrollHeight>e.clientHeight+2))
    .map(e=>e.className+' : '+e.textContent)"""


def scenario(host):
    w, e = host.window, host.engine
    js = lambda code: json.loads(w.evaluate_js(f"JSON.stringify((() => {{ {code} }})() ?? null)"))
    def wait(code, sec=8):
        end = time.time() + sec
        while time.time() < end:
            if js("return " + code): return True
            time.sleep(.05)
        return False
    def shot(name):
        if SHOTS: time.sleep(.5); __import__("test_interface_photo").capture(host._hwnd, os.path.join(SHOTS, name + ".png"))

    check("la page se charge", wait("typeof BOOT==='object' && !!BOOT && !!SET && document.querySelectorAll('#nav button').length===4"))
    w.resize(*app.MIN_SIZE); time.sleep(.4)
    e._info_cache[utils.cache_key(URL)] = {"title": "Acoustic concert on the pier (live)", "author": "Lakeside Evenings", "duration": 2520, "film": None, "chapters": [], "langs": ["fr", "en"],
        "q": {"h": [[1080, 4 * 10**8], [720, 2 * 10**8]], "a": 4 * 10**7, "d": 2520}}
    e._history = [{"title": "Acoustic concert on the pier (live)", "url": URL, "format": "MP4, 720p", "folder": OUT, "date": time.strftime("%d/%m/%Y %H:%M")}]
    for code in args:
        T = i18n.STRINGS[code]; name = dict(i18n.LANGUAGES)[code]; bad = []
        js("document.querySelector('#lang').click()"); js(f"[...document.querySelectorAll('.menu button')].find(b=>b.textContent==={name!r}).click()")
        ok = wait(f"document.documentElement.lang==='{code.lower()}'")
        left = js("return [...document.querySelectorAll('[data-t]')].filter(x=>x.textContent!==T[x.dataset.t]).map(x=>x.dataset.t)")
        js("go('dl')"); time.sleep(.6); shot(f"{code}-accueil"); bad += js(CUT)
        js(f"url.value={URL!r}; url.dispatchEvent(new Event('input'))"); wait("document.querySelector('#ready').classList.contains('in') && !document.querySelector('#r-go').disabled"); time.sleep(.5); bad += js(CUT)
        js("document.querySelector('#clip').click()"); time.sleep(.5); shot(f"{code}-fiche"); bad += js(CUT); js("document.querySelector('#clip').click(); document.querySelector('#clear').click()")
        for p in ("conv", "hist", "set"): js(f"go('{p}')"); time.sleep(.2); shot(f"{code}-{p}"); bad += js(CUT)
        js("openGuide()"); time.sleep(.2); shot(f"{code}-guide"); bad += js("const s=document.querySelector('#sheet'); return [...s.querySelectorAll('.btn,button')].filter(e=>e.scrollWidth>e.clientWidth+1||e.getBoundingClientRect().height>44).map(e=>e.textContent)"); js("closeSheet(null)")
        check(f"{code} : affichée, rien de coupé", ok and not left and js("return document.querySelector('#nav button').textContent") == T["nav_dl"] and js("return document.querySelector('#lang').textContent") == code and not bad, (left, bad))
        side = js("const a=document.querySelector('aside').getBoundingClientRect(), c=document.querySelector('#ctl').getBoundingClientRect(); return [a.left, innerWidth-a.right, c.left, innerWidth-c.right]")
        want = "rtl" if code in ("AR", "FA", "UR") else "ltr"
        check(f"{code} : dans le bon sens", js("return document.documentElement.dir") == want and side[1 if want == "rtl" else 0] < 1 and side[2 if want == "rtl" else 3] < 1, side)
        js("document.querySelector('#g-video .pop').scrollIntoView({block:'center'})"); time.sleep(.2); js("document.querySelector('#g-video .pop').click()"); check(f"{code} : le menu reste dans la fenêtre", js("const r=document.querySelector('.menu').getBoundingClientRect(); return r.left>=0 && r.right<=innerWidth && r.bottom<=innerHeight")); js("document.body.click()")
    check("aucune erreur dans la page", js("return reported") == 0)


def drive(host):
    try: scenario(host)
    except Exception: check("scénario complet", False, traceback.format_exc())
    host.win_close(True)


threading.Timer(110, lambda: (print("FAIL délai dépassé", flush=True), os._exit(2))).start()
app.run(drive)
print(f"\nRESULTAT: {'TOUT OK' if all(results) else 'ECHEC(S)'} ({len(results)} vérifications)", flush=True)
os._exit(0 if results and all(results) else 1)
