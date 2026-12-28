"""La vraie fenêtre, sur Linux : page, thème, presse-papier, dépôt, fermeture. Avec un argument : dossier des captures. Demande xclip."""
import base64, json, os, subprocess, sys, tempfile, threading, time
SANDBOX = tempfile.mkdtemp(prefix="mg_linux_"); os.environ["MEDIAGRABBER_HOME"] = SANDBOX
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, PROJECT); os.chdir(PROJECT)
SHOTS = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else SANDBOX; os.makedirs(SHOTS, exist_ok=True)
from mediagrabber_app.logs import setup_logging; setup_logging()
from mediagrabber_app import browser, instance, paths, utils
from mediagrabber_app.engine import updates

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  ({extra})" if extra != "" and not cond else ""), flush=True)
    if not cond: fails.append(name)
threading.Timer(110, lambda: (print("FAIL délai", flush=True), os._exit(2))).start()

# ── Programmes du système lancés depuis l'AppImage ──────────────────────────
start = paths._START_ENV; sys.frozen, sys._MEIPASS = True, "/tmp/.mount_x/usr/lib/mediagrabber/_internal"; I = sys._MEIPASS
paths._START_ENV = {"HOME": "/home/a", "LD_LIBRARY_PATH": I + ":/opt/b", "LD_LIBRARY_PATH_ORIG": "/opt/b", "QT_PLUGIN_PATH": I + "/PySide6/Qt/plugins", "PATH": f"{I}:/usr/bin:/bin",
                    "_PYI_ARCHIVE_FILE": "x", "APPIMAGE": "/a.AppImage", "APPDIR": "/tmp/.mount_x", "XDG_DATA_DIRS": "/usr/share:/usr/local/share"}
env = paths.outside_env()
check("un programme du système garde ses bibliothèques", env == {"HOME": "/home/a", "LD_LIBRARY_PATH": "/opt/b", "PATH": "/usr/bin:/bin", "XDG_DATA_DIRS": "/usr/share:/usr/local/share"}, env)
del paths._START_ENV["LD_LIBRARY_PATH_ORIG"]; paths._START_ENV["LD_LIBRARY_PATH"] = I
check("rien d'inventé s'il n'y en avait pas", "LD_LIBRARY_PATH" not in paths.outside_env())
exe, sys.executable = sys.executable, "/tmp/.mount_x/usr/lib/mediagrabber/MediaGrabber"; os.environ.update(APPIMAGE="/home/a/M.AppImage", APPDIR="/tmp/.mount_x")
check("le navigateur reçoit l'adresse du fichier AppImage", paths.program() == "/home/a/M.AppImage")
os.environ["APPDIR"] = "/tmp/.mount_y"; check("pas celle d'une autre AppImage", paths.program() == sys.executable)
del os.environ["APPIMAGE"], os.environ["APPDIR"], sys.frozen, sys._MEIPASS; sys.executable = exe; paths._START_ENV = start
check("en développement : rien à changer", paths.outside_env() is None)
opened = []; real = utils.subprocess.Popen; utils.subprocess.Popen = lambda cmd, **k: opened.append(cmd)
utils.open_in_explorer(SANDBOX); utils.open_url("https://exemple.fr"); utils.subprocess.Popen = real
check("dossier et page ouverts par le bureau", opened == [["xdg-open", SANDBOX], ["xdg-open", "https://exemple.fr"]], opened)

from mediagrabber_app.window import linux
from mediagrabber_app.window.host import BACKGROUND
from PySide6.QtCore import QMimeData, QPoint, Qt, QUrl
from PySide6.QtTest import QTest

def drive(host):
    e, w = host.engine, host.window; ask = host.desk.ask
    js = lambda s: json.loads(w.run_js(f"JSON.stringify((() => {{ {s} }})() ?? null)"))
    def wait(expr, sec=10):
        end = time.monotonic() + sec
        while time.monotonic() < end:
            if js(f"return !!({expr})"): return True
            time.sleep(.1)
        return False
    def until(f, sec=5):
        end = time.monotonic() + sec
        while time.monotonic() < end:
            if f(): return True
            time.sleep(.1)
        return False
    def press(sel):
        """Un vrai clic de souris : sans lui, la fenêtre interdit tout son."""
        x, y = js(f"const r = document.querySelector({sel!r}).getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]")
        ask(lambda: QTest.mouseClick(w.native.webview.focusProxy(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, QPoint(int(x), int(y))))
    def shot(n): time.sleep(.6); subprocess.run(["import", "-window", "root", os.path.join(SHOTS, n + ".png")])
    try:
        check("page affichée", wait("document.querySelector('#nav button').textContent.includes('Télécharger')")); shot("1-accueil")
        check("adaptée à Linux", js("return document.documentElement.dataset.os") == "linux" and js("return getComputedStyle(document.querySelector('#ctl')).display") == "none")
        check("fenêtre visible, bonne taille", ask(w.native.isVisible) and js("return [innerWidth,innerHeight]") == [1040, 720], js("return [innerWidth,innerHeight]"))
        check("ffmpeg trouvé", js("return document.querySelector('#noffmpeg').hidden"))
        for page in ("conv", "hist", "set"): js(f"go({page!r})"); check(f"page {page}", wait(f"document.querySelector('#p-{page}').offsetHeight>100")); shot("2-" + page)
        check("pas de raccourci Windows", js("return !document.querySelector('#p-set').textContent.includes(T.h_shortcut)"))
        check("clé Spotify : le bon texte", js("return document.querySelector('#p-set').textContent.includes(T.sp_secret_linux)"))
        back = lambda: ask(lambda: w.native.webview.page().backgroundColor().name())
        check("thème sombre au départ, fenêtre comprise", js("return document.documentElement.dataset.theme") == "dark" and back() == BACKGROUND["dark"], back())
        js("document.querySelector('#theme').click()"); check("thème clair", wait("document.documentElement.dataset.theme==='light'") and until(lambda: back() == BACKGROUND["light"])); shot("3-clair")
        js("document.querySelector('#theme').click()"); check("retour au sombre", wait("document.documentElement.dataset.theme==='dark'") and until(lambda: back() == BACKGROUND["dark"]))
        host.set_clipboard("é https://exemple.fr"); check("presse-papier écrit", subprocess.run(["xclip", "-o", "-selection", "clipboard"], capture_output=True, timeout=5).stdout.decode() == "é https://exemple.fr")
        n = host.clipboard_seq(); js("go('dl')")
        subprocess.run(["xclip", "-selection", "clipboard"], input="https://www.youtube.com/watch?v=test0000009".encode(), timeout=5, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        check("lien copié ailleurs : vu", until(lambda: host.clipboard_seq() != n) and host.clipboard_text().endswith("test0000009"))
        check("et proposé dans la page", until(lambda: any(k == "clip" and d["url"].endswith("test0000009") for _, k, d in e._events))); shot("3-lien-copie")
        browser.drop("https://www.youtube.com/watch?v=test0000001"); check("lien venu du navigateur", wait("page==='dl' && document.querySelector('#url').value.includes('test0000001')", 5))
        check("une seule fenêtre", instance.acquire() is None and instance.running())
        ask(w.native.showMinimized); time.sleep(.6); hidden = ask(w.native.isMinimized); instance.ask_front()
        check("rouverte : la fenêtre réduite revient", hidden and until(lambda: not ask(w.native.isMinimized)), hidden)
        # Écouter : un vrai son, joué dans la page
        mp3 = os.path.join(SANDBOX, "son.mp3"); subprocess.run([paths.FFMPEG_EXE, "-v", "error", "-y", "-f", "lavfi", "-i", "sine=440:d=2", "-af", "volume=-50dB", mp3])
        with open(mp3, "rb") as f: data = base64.b64encode(f.read()).decode()
        song = "https://www.youtube.com/watch?v=test0000002"
        e._info_cache[utils.cache_key(song)] = {"title": "Chanson d'essai", "author": "Auteur", "duration": 200, "film": None, "langs": [], "q": None}
        e.listen = lambda url: (time.sleep(1), {"ok": True, "sound": "data:audio/mpeg;base64," + data})[1]
        js("window.played = 0; const P = HTMLMediaElement.prototype, real = P.play; P.play = function () { this.addEventListener('ended', () => { if (this.src.startsWith('data:audio/mpeg')) window.played = this.currentTime; }); return real.call(this); }")
        js(f"pages.dl.open({song!r})"); check("bouton pour écouter", wait("!document.querySelector('#r-hear').hidden")); press('#r-hear')
        check("le son est joué jusqu'au bout", wait("window.played > 1.5", 12), js("return [window.played, document.querySelector('#pill').textContent, document.querySelector('#r-hear').className]")); shot("6-ecouter")
        js("document.querySelector('#clear').click()")
        # Thème automatique : celui du système, sans rien lui imposer
        js("go('set')"); wait("document.querySelector('#g-look')"); js("document.querySelectorAll('#g-look .seg button')[2].click()"); time.sleep(1); want = "dark" if host.system_dark() else "light"
        check("thème automatique", e.settings()["appearance"] == "auto" and wait(f"document.documentElement.dataset.theme==={want!r}"), (want, js("return document.documentElement.dataset.theme")))
        js("document.querySelectorAll('#g-look .seg button')[1].click()"); check("retour au sombre choisi", wait("document.documentElement.dataset.theme==='dark'") and until(lambda: back() == BACKGROUND["dark"]))
        # Veille : le programme qui la retient tourne, puis s'arrête
        from mediagrabber_app.window import power
        host.awake(True); time.sleep(.5); on = power._guard is not None; host.awake(False); check("veille : retenue, puis rendue", power._guard is None, on); print("systemd-inhibit lancé :", on, flush=True)
        # Fichier lâché sur la fenêtre : Qt note le chemin, la page prévient
        wav = os.path.join(SANDBOX, "Été 100% #1.wav"); subprocess.run([paths.FFMPEG_EXE, "-v", "error", "-f", "lavfi", "-i", "sine=d=1", wav])
        mime = QMimeData(); mime.setUrls([QUrl.fromLocalFile(wav)]); host.note_drop(mime); check("chemin du fichier exact", host._dropped == [wav], host._dropped)
        js("const d=new DataTransfer(); d.items.add(new File(['x'],'x.wav')); dispatchEvent(new DragEvent('drop',{dataTransfer:d,cancelable:true}))")
        check("fichier déposé dans Convertir", wait("page==='conv' && document.querySelectorAll('#p-conv .li').length===1", 5)); shot("4-convertir")
        js("document.querySelector('#p-conv .end .go').click()"); check("conversion", wait("!!document.querySelector('#p-conv .s.ok')", 15))
        # Sélecteur de fichiers : il s'ouvre, et l'annuler ne renvoie rien
        got = []; t = threading.Thread(target=lambda: got.append(host.pick_folder(SANDBOX))); t.start(); time.sleep(1.5); shot("5-dossier")
        from PySide6.QtWidgets import QApplication
        ask(lambda: [x.close() for x in QApplication.topLevelWidgets() if x is not w.native and x.isVisible()]); t.join(5)
        check("sélecteur annulé", got == [""], got)
        busy = e.busy; e.busy = lambda: "dl"; host.desk.job.emit(lambda: w.native.close())
        check("fermer pendant un travail : question", wait("document.querySelector('#sheet').open", 5)); shot("5-quitter"); e.busy = busy
        js("document.querySelector('#sheet .btn').click()"); time.sleep(.3); check("fenêtre toujours là", ask(w.native.isVisible))
    except Exception as ex:
        import traceback; traceback.print_exc(); check("script", False, ex)
    host.desk.job.emit(lambda: w.native.close())

code = linux.run(drive)
check("fermeture", code == 0)
print(f"\nRESULTAT: {'TOUT OK' if not fails else fails}", flush=True); sys.stdout.flush(); os._exit(bool(fails))
