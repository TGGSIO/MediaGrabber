"""La vraie fenêtre, sur Mac : page, boutons, presse-papier, Dock, fermeture. Avec un argument : dossier des captures."""
import json, os, subprocess, sys, tempfile, threading, time
SANDBOX = tempfile.mkdtemp(prefix="mg_mac_"); os.environ["MEDIAGRABBER_HOME"] = SANDBOX
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, PROJECT); os.chdir(PROJECT)
SHOTS = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else SANDBOX; os.makedirs(SHOTS, exist_ok=True)
from mediagrabber_app.logs import setup_logging; setup_logging()
from mediagrabber_app import browser, instance, paths
from mediagrabber_app.window import mac
import AppKit

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  ({extra})" if extra != "" and not cond else ""), flush=True)
    if not cond: fails.append(name)
threading.Timer(110, lambda: (print("FAIL délai", flush=True), os._exit(2))).start()

def drive(host):
    e, w = host.engine, host.window
    js = lambda s: json.loads(w.run_js(f"JSON.stringify((() => {{ {s} }})() ?? null)"))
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
        check("la page remplit la fenêtre", abs(js("return innerHeight") - w.native.frame().size.height) < 2, (js("return [innerWidth,innerHeight]"), str(w.native.frame().size)))
        check("ffmpeg trouvé", js("return document.querySelector('#noffmpeg').hidden"))
        for page in ("conv", "hist", "set"): js(f"go({page!r})"); check(f"page {page}", wait(f"document.querySelector('#p-{page}').offsetHeight>100")); shot("2-" + page)
        check("pas de raccourci Windows", js("return !document.querySelector('#p-set').textContent.includes(T.h_shortcut)"))
        check("Safari proposé pour les cookies", e.set_option("cookies_source", "safari") is not None or e.settings()["cookies_source"] == "safari"); e.set_option("cookies_source", "none")
        dark = lambda: "Dark" in str(w.native.effectiveAppearance().name())
        check("thème sombre au départ, barre de titre comprise", js("return document.documentElement.dataset.theme") == "dark" and dark())
        js("document.querySelector('#theme').click()"); check("thème clair", wait("document.documentElement.dataset.theme==='light'")); time.sleep(.3)
        check("barre de titre claire", not dark()); shot("3-clair")
        js("document.querySelector('#theme').click()"); check("retour au sombre", wait("document.documentElement.dataset.theme==='dark'")); time.sleep(.3)
        check("barre de titre sombre", dark())
        n = host.clipboard_seq(); host.set_clipboard("é https://exemple.fr"); check("presse-papier", host.clipboard_text() == "é https://exemple.fr" and host.clipboard_seq() != n)
        check("presse-papier non surveillé d'office", e.settings()["clipboard_watch"] is False)
        host.taskbar(.42); time.sleep(.4); check("avancement sur le Dock", AppKit.NSApp.dockTile().badgeLabel() == "42 %"); host.taskbar(None)
        browser.drop("https://www.youtube.com/watch?v=test0000001"); check("lien venu du navigateur", wait("page==='dl' && document.querySelector('#url').value.includes('test0000001')", 5))
        check("une seule fenêtre", instance.acquire() is None and instance.running())
        # Fichier lâché sur la fenêtre : WebKit note le chemin, la page prévient
        from webview.dom import _dnd_state
        wav = os.path.join(SANDBOX, "Été 1.wav"); subprocess.run([paths.FFMPEG_EXE, "-v", "error", "-f", "lavfi", "-i", "sine=d=1", wav])
        _dnd_state["paths"].append(("Été 1.wav", wav)); js("const d=new DataTransfer(); d.items.add(new File(['x'],'x.wav')); dispatchEvent(new DragEvent('drop',{dataTransfer:d,cancelable:true}))")
        check("fichier déposé dans Convertir", wait("page==='conv' && document.querySelectorAll('#p-conv .li').length===1", 5)); shot("4-convertir")
        js("document.querySelector('#p-conv .end .go').click()"); check("conversion", wait("!!document.querySelector('#p-conv .s.ok')", 15))
        # Quitter pendant un travail : la question est posée dans la fenêtre
        busy = e.busy; e.busy = lambda: "dl"; mac.AppHelper.callAfter(lambda: w.native.performClose_(None))
        check("fermer pendant un travail : question", wait("document.querySelector('#sheet').open", 5)); shot("5-quitter"); e.busy = busy
        js("document.querySelector('#sheet .btn').click()"); time.sleep(.3); check("fenêtre toujours là", w.native.isVisible())
    except Exception as ex:
        import traceback; traceback.print_exc(); check("script", False, ex)
    mac.AppHelper.callAfter(lambda: w.native.performClose_(None))

code = mac.run(drive)
check("fermeture", code == 0)
print(f"\nRESULTAT: {'TOUT OK' if not fails else fails}", flush=True); sys.stdout.flush(); os._exit(bool(fails))
