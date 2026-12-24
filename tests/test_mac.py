"""La vraie fenêtre, sur Mac : page, boutons, presse-papier, Dock, fermeture. Avec un argument : dossier des captures."""
import os, subprocess, sys, tempfile, threading, time
SANDBOX = tempfile.mkdtemp(prefix="mg_mac_"); os.environ["MEDIAGRABBER_HOME"] = SANDBOX
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, PROJECT); os.chdir(PROJECT)
SHOTS = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else SANDBOX; os.makedirs(SHOTS, exist_ok=True)
from mediagrabber_app.logs import setup_logging; setup_logging()
from mediagrabber_app import browser, instance
from mediagrabber_app.window import mac
import AppKit

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  ({extra})" if extra != "" and not cond else ""), flush=True)
    if not cond: fails.append(name)
threading.Timer(110, lambda: (print("FAIL délai", flush=True), os._exit(2))).start()

def drive(host):
    e, w = host.engine, host.window
    js = lambda s: w.evaluate_js(f"(()=>{{{s}}})()")
    def wait(expr, sec=10):
        end = time.monotonic() + sec
        while time.monotonic() < end:
            if js(f"return !!({expr})"): return True
            time.sleep(.1)
        return False
    def shot(n): time.sleep(.6); subprocess.run(["screencapture", "-x", os.path.join(SHOTS, n + ".png")])
    try:
        check("page affichée", wait("document.querySelector('#nav button').textContent.includes('Télécharger')")); shot("1-accueil")
        check("adaptée au Mac", js("return document.documentElement.dataset.os") == "mac" and js("return getComputedStyle(document.querySelector('#ctl')).display") == "none")
        check("fenêtre visible, barre de titre fondue", w.native.isVisible() and w.native.titlebarAppearsTransparent())
        check("la page remplit la fenêtre", js("return innerHeight") >= mac.SIZE[1] - 2, js("return [innerWidth,innerHeight]"))
        check("ffmpeg trouvé", js("return document.querySelector('#noffmpeg').hidden"))
        for page in ("conv", "hist", "set"): js(f"go({page!r})"); check(f"page {page}", wait(f"document.querySelector('#p-{page}').offsetHeight>100")); shot("2-" + page)
        check("pas de raccourci Windows", js("return !document.querySelector('#p-set').textContent.includes(T.h_shortcut)"))
        check("Safari proposé pour les cookies", e.set_option("cookies_source", "safari") is not None or e.settings()["cookies_source"] == "safari"); e.set_option("cookies_source", "none")
        js("document.querySelector('#theme').click()"); check("thème sombre", wait("document.documentElement.dataset.theme==='dark'")); time.sleep(.3)
        check("barre de titre sombre", "Dark" in str(w.native.effectiveAppearance().name())); shot("3-sombre"); js("document.querySelector('#theme').click()")
        n = host.clipboard_seq(); host.set_clipboard("é https://exemple.fr"); check("presse-papier", host.clipboard_text() == "é https://exemple.fr" and host.clipboard_seq() != n)
        check("presse-papier non surveillé d'office", e.settings()["clipboard_watch"] is False)
        host.taskbar(.42); time.sleep(.4); check("avancement sur le Dock", AppKit.NSApp.dockTile().badgeLabel() == "42 %"); host.taskbar(None)
        browser.drop("https://www.youtube.com/watch?v=test0000001"); check("lien venu du navigateur", wait("page==='dl' && document.querySelector('#url').value.includes('test0000001')", 5))
        check("une seule fenêtre", instance.acquire() is None and instance.running())
        # Quitter pendant un travail : la question est posée dans la fenêtre
        busy = e.busy; e.busy = lambda: "dl"; mac.AppHelper.callAfter(lambda: w.native.performClose_(None))
        check("fermer pendant un travail : question", wait("document.querySelector('#sheet').open", 5)); shot("4-quitter"); e.busy = busy
        js("document.querySelector('#sheet .btn').click()"); time.sleep(.3); check("fenêtre toujours là", w.native.isVisible())
    except Exception as ex:
        import traceback; traceback.print_exc(); check("script", False, ex)
    mac.AppHelper.callAfter(lambda: w.native.performClose_(None))

code = mac.run(drive)
check("fermeture", code == 0)
print(f"\nRESULTAT: {'TOUT OK' if not fails else fails}", flush=True); sys.stdout.flush(); os._exit(bool(fails))
