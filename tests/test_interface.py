"""
Pilote la VRAIE fenêtre de l'application : pages, boutons, file, conversion, historique, réglages, fermeture.
Réglages, historique et téléchargements : dossiers temporaires. Aucun accès à internet.
"""
import json, os, subprocess, sys, tempfile, threading, time, traceback

SANDBOX = tempfile.mkdtemp(prefix="mg_fenetre_")
os.environ["APPDATA"] = SANDBOX
os.environ["LOCALAPPDATA"] = SANDBOX
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT); os.chdir(PROJECT)

from mediagrabber_app import paths, storage, utils
from mediagrabber_app import i18n
from mediagrabber_app.logs import setup_logging; setup_logging()
from mediagrabber_app.window import app, winclip
from test_interface_photo import capture

OUT = os.path.join(SANDBOX, "Sorties"); os.makedirs(OUT)
storage.save_json(paths.CONFIG_FILE, {"appearance": "light", "out_folder": OUT, "conv_folder": OUT, "auto_update": False, "clipboard_watch": False, "format_key": "fmt_mp4_720"})
SHOTS = sys.argv[1] if len(sys.argv) > 1 else ""
results, URL = [], "https://www.youtube.com/watch?v=test0000001"


def check(name, ok, info=""):
    results.append((name, bool(ok))); print("PASS" if ok else "FAIL", name, "" if ok else f" ({info})", flush=True)


def real_drop(host, path):
    """Dépose un vrai fichier dans la page, comme depuis l'Explorateur."""
    from System import Action
    def send():
        core = host.window.native.browser.webview.CoreWebView2
        for kind in ("dragEnter", "dragOver", "drop"):
            core.CallDevToolsProtocolMethodAsync("Input.dispatchDragEvent", json.dumps(
                {"type": kind, "x": 500, "y": 400, "data": {"items": [], "files": [path], "dragOperationsMask": 1}}))
    host.window.native.Invoke(Action(send))


def answer_dialog(text=None, cancel=False):
    """Répond à la prochaine fenêtre « choisir » de Windows ouverte par ce programme."""
    import ctypes
    from ctypes import wintypes as W
    u = ctypes.WinDLL("user32"); proto = ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM); seen = []
    u.GetDlgItem.restype = W.HWND; u.GetDlgItem.argtypes = [W.HWND, ctypes.c_int]
    u.SendMessageW.argtypes = [W.HWND, W.UINT, W.WPARAM, ctypes.c_void_p]; u.PostMessageW.argtypes = [W.HWND, W.UINT, W.WPARAM, W.LPARAM]
    def look(hwnd, _):
        pid = W.DWORD(); u.GetWindowThreadProcessId(W.HWND(hwnd), ctypes.byref(pid)); name = ctypes.create_unicode_buffer(64); u.GetClassNameW(W.HWND(hwnd), name, 64)
        if pid.value == os.getpid() and name.value == "#32770" and u.IsWindowVisible(W.HWND(hwnd)): seen.append(hwnd)
        return True
    def work():
        for _ in range(100):
            u.EnumWindows(proto(look), 0)
            if seen: break
            time.sleep(.1)
        if not seen: return
        time.sleep(.8)
        if text:
            box = u.GetDlgItem(seen[0], 0x47C) or u.GetDlgItem(seen[0], 0x480)
            u.SendMessageW(box, 0x000C, 0, ctypes.cast(ctypes.create_unicode_buffer(text), ctypes.c_void_p)); time.sleep(.2)
        u.PostMessageW(seen[0], 0x0111, 2 if cancel else 1, 0)
    threading.Thread(target=work, daemon=True).start()
    return seen


def drive(host):
    try: scenario(host)
    except Exception: check("scénario complet", False, traceback.format_exc())
    if host.window in __import__("webview").windows:
        host.engine._cancel_event.set(); host.win_close(True)


def scenario(host):
    w, e = host.window, host.engine
    js = lambda code: json.loads(w.evaluate_js(f"JSON.stringify((() => {{ {code} }})() ?? null)"))
    def wait(code, sec=8):
        end = time.time() + sec
        while time.time() < end:
            if js("return " + code): return True
            time.sleep(.08)
        return False
    click = lambda sel: js(f"const b=document.querySelector({sel!r}); if(!b) return false; b.click(); return true")
    text = lambda sel: js(f"return document.querySelector({sel!r})?.textContent")
    page = lambda p: (click(f"#nav [data-page={p}]"), time.sleep(.25))
    def named(scope, label): return js(f"const b=[...document.querySelectorAll({scope + ' button'!r})].find(b=>b.textContent==={label!r}); if(!b) return false; b.click(); return true")
    def shot(name):
        if not SHOTS: return
        time.sleep(.6)
        capture(host._hwnd, os.path.join(SHOTS, name + ".png"))

    real_pick = host.pick_folder, host.save_file

    # ── Ouverture, guide ──
    check("la page se charge", wait("typeof BOOT==='object' && !!BOOT"))
    check("aucune erreur dans la page", js("return reported") == 0)
    check("guide au premier lancement", wait("document.querySelector('#sheet').open")); shot("guide")
    key = lambda k: js(f"document.activeElement.dispatchEvent(new KeyboardEvent('keydown',{{key:{k!r},bubbles:true}}))")
    wait("document.hasFocus() && document.activeElement===sheet", 3); time.sleep(.15)
    key("Enter"); time.sleep(.1); check("guide : touche Entrée", js("return document.querySelectorAll('.pages i')[1].className") == "on", js("const a=document.activeElement; return [a.tagName,a.id,a.className,document.hasFocus()]"))
    for _ in range(2): click("#sheet .acts .go"); time.sleep(.1)
    check("guide : 4 pages", js("return document.querySelectorAll('.pages i')[3].className") == "on")
    click("#sheet .acts .go"); check("guide fermé et retenu", wait("!document.querySelector('#sheet').open") and (time.sleep(.3) or os.path.exists(paths.ONBOARDING_FLAG)))
    check("aucune image manquante", js("return [...document.images].every(i=>!i.src||!i.complete||i.naturalWidth>0)"))
    check("curseur dans le champ du lien", js("document.querySelector('#nav button').click(); return document.activeElement.id") == "url")
    shot("accueil")

    # ── Fiche, extrait, format ──
    e._info_cache[utils.cache_key(URL)] = {"title": "Vidéo <b>d'essai</b> & accents", "author": "Auteur", "duration": 754, "film": None,
        "q": {"h": [[1080, 9 * 10**7], [720, 5 * 10**7]], "a": 10**7, "d": 754}}
    calls = []
    def fake(url, label, fmt, clip=None):
        calls.append((url, fmt, clip)); e._log("ligne du journal")
        for i in range(1, 400):
            if e._cancel_event.is_set(): return e._set_status(e.t("cancelled"), "idle")
            e._set_progress(value=min(1, i / 12), done=min(i, 12) * 10**6, total=12 * 10**6, speed=2e6, eta=3); time.sleep(.06)
            if i >= 12 and "lent" not in url: break
        if "echec" in url: return e._fail("Vidéo privée", "Essaie un autre lien.")
        f = os.path.join(OUT, f"essai {len(calls)}.mp4"); open(f, "wb").write(b"x" * 2048)
        e._finish_ok(OUT, [f]); e._history_add("Vidéo d'essai", url, label, OUT)
    e._dl_worker = fake
    winclip.set_text(URL); click("#paste")
    check("Coller : la fiche apparaît", wait("document.querySelector('#r-title').textContent.includes('essai')"))
    check("un titre ne devient jamais du code", text("#r-title") == "Vidéo <b>d'essai</b> & accents" and js("return !document.querySelector('#r-title b')"))
    click("#r-qual button"); check("menu des qualités", js("return document.querySelectorAll('.menu button').length") >= 4); shot("fiche")
    js("[...document.querySelectorAll('.menu button')].find(b=>b.textContent.startsWith('480')).click()"); time.sleep(.3)
    check("qualité retenue", e.settings()["format_key"] == "fmt_mp4_480", e.settings()["format_key"])
    js("document.querySelectorAll('#r-seg button')[1].click()"); time.sleep(.3)
    check("vidéo → audio", e.settings()["format_key"].startswith("fmt_mp3"), e.settings()["format_key"])
    js("document.querySelectorAll('#r-seg button')[0].click()"); time.sleep(.3)
    check("audio → vidéo : qualité gardée", e.settings()["format_key"] == "fmt_mp4_480", e.settings()["format_key"])
    host.pick_folder = lambda start="": OUT
    click("#r-choose"); time.sleep(.3); check("dossier affiché", text("#r-folder") == "Sorties", text("#r-folder"))
    click("#clip"); js("document.querySelector('#c-from').value='bidon'"); click("#r-go")
    check("extrait incorrect : message dans la fenêtre", wait("document.querySelector('#sheet').open")); click("#sheet .go"); time.sleep(.2)
    js("document.querySelector('#c-from').value='0:10'; document.querySelector('#c-to').value='0:20'"); click("#r-go")
    check("carte en cours", wait("document.querySelector('#now').classList.contains('in')")); time.sleep(.4); shot("en-cours")
    check("carte terminée", wait("document.querySelector('#card').hasAttribute('data-over')"))
    check("extrait transmis", calls and tuple(calls[0][2] or ()) == (10, 20), calls)
    check("journal rempli", "ligne du journal" in (text("#log-lines") or ""))

    # ── Partage, file, erreurs, annulation ──
    js("[...document.querySelectorAll('#n-acts button')][0].click()")
    check("code QR", wait("document.querySelector('#qr').classList.contains('o') && document.querySelector('#qr-img').naturalWidth>50")); shot("termine")
    click("#qr-stop"); time.sleep(.3); check("partage arrêté", js("return !document.querySelector('#qr').classList.contains('o')"))
    def add(u, sel="#r-queue"):
        js(f"const i=document.querySelector('#url'); i.value={u!r}; i.dispatchEvent(new Event('input'))"); wait("document.querySelector('#ready').classList.contains('in')"); click(sel); time.sleep(.35)
    e._fill_titles = lambda urls: None          # pas de réseau
    e.preview = (lambda real: lambda u: real(u) if "test" in u else {"url": u, "found": False, "clip": True, "formats": {}, "site": "exemple.com", "source": "", "playlist": False})(e.preview)
    add("exemple.com/a"); add("https://exemple.com/echec"); add("https://exemple.com/c")
    check("https:// ajouté tout seul", e._queue[-3]["url"] == "https://exemple.com/a", [q["url"] for q in e._queue])
    n = len(e._queue); js("document.querySelector('#l-items .li:last-child .ic').click()"); time.sleep(.3)
    check("retirer de la file", len(e._queue) == n - 1); shot("file")
    click("#l-go"); wait("!!document.querySelector('nav button i')"); check("file lancée puis finie", wait("BOOT && document.querySelector('#card').hasAttribute('data-over') && !document.querySelector('nav button i')", 12))
    check("échec expliqué avec conseil", "Vidéo privée" in (text("#n-why") or "") and "autre lien" in text("#n-why"), text("#n-why"))
    k = len(calls); named("#n-acts", js("return T.retry")); check("Réessayer relance", wait("!!document.querySelector('nav button i')") and len(calls) >= k)
    wait("!document.querySelector('nav button i')")
    click("#l-clear"); time.sleep(.3); check("Retirer les terminés", js("return document.querySelectorAll('#l-items .li').length") == 0, js("return document.querySelectorAll('#l-items .li').length"))
    add("https://exemple.com/lent", "#r-go"); check("téléchargement long", wait("!!document.querySelector('nav button i')")); time.sleep(.5)
    host._on_closing(); check("quitter pendant un travail : question dans la fenêtre", wait("document.querySelector('#sheet').open")); shot("quitter")
    check("bouton Fermer encore cliquable", js("return !document.querySelector('#ctl').inert"))
    js("document.querySelector('#sheet .btn').click()"); time.sleep(.2)
    click("#n-x"); check("annuler", wait("!document.querySelector('nav button i')") and e._queue[-1]["status"] == "cancelled")
    click("#n-x"); time.sleep(.3)

    # ── Glisser-déposer ──
    js("const d=new DataTransfer(); d.setData('text/plain','https://exemple.com/depose'); window.dispatchEvent(new DragEvent('drop',{dataTransfer:d,bubbles:true,cancelable:true}))"); time.sleep(.5)
    check("lien déposé", any("depose" in q["url"] for q in e._queue), [q["url"] for q in e._queue])
    liste = os.path.join(SANDBOX, "liste.txt"); open(liste, "w").write("https://exemple.com/l1\nhttps://exemple.com/l2\n")
    host._on_drop({"dataTransfer": {"files": [{"pywebviewFullPath": liste}]}}); time.sleep(.5)
    check("liste de liens déposée", sum("/l" in q["url"] for q in e._queue) >= 2)

    # ── Convertir ──
    wav = os.path.join(SANDBOX, "Été à 100 %.wav"); subprocess.run([paths.FFMPEG_EXE, "-v", "error", "-f", "lavfi", "-i", "sine=d=2", wav], creationflags=0x08000000)
    page("conv"); shot("convertir")
    host._on_drop({"dataTransfer": {"files": [{"pywebviewFullPath": wav}]}})
    check("fichier déposé dans Convertir", wait("document.querySelectorAll('#p-conv .li').length===1"))
    js("document.querySelector('#p-conv .pop').click()"); js("[...document.querySelectorAll('.menu button')].find(b=>b.textContent==='WAV'||b.textContent==='FLAC').click()"); time.sleep(.3)
    click("#p-conv .end .go"); check("conversion", wait("!!document.querySelector('#p-conv .s.ok')", 20)); shot("converti")
    check("fichier converti présent", any(f.startswith("Été") for f in os.listdir(OUT)), os.listdir(OUT))
    js("document.querySelector('#p-conv .end .btn').click()"); check("convertir autre chose", wait("!!document.querySelector('.zone')"))

    real_drop(host, wav); check("vrai dépôt de fichier : chemin reçu", wait("document.querySelectorAll('#p-conv .li').length===1", 5) and e._conv_files[0]["path"] == wav if hasattr(e, "_conv_files") else wait("document.querySelectorAll('#p-conv .li').length===1", 5))
    check("voile de dépôt retiré", js("return !document.querySelector('#drop').classList.contains('on')"))
    js("document.querySelector('#p-conv .li .ic').click()"); wait("!!document.querySelector('.zone')")
    answer_dialog(wav); js("[...document.querySelectorAll('.zone .btn')].pop().click()")
    check("vraie fenêtre Windows : choisir un fichier", wait("document.querySelectorAll('#p-conv .li').length===1", 10))
    js("document.querySelector('#p-conv .li .ic').click()"); wait("!!document.querySelector('.zone')")
    seen = answer_dialog(cancel=True); check("vraie fenêtre Windows : dossier, annuler", real_pick[0](OUT) == "" and seen)
    seen = answer_dialog(cancel=True); check("vraie fenêtre Windows : enregistrer, annuler", real_pick[1]("historique.csv", [("Tableau CSV", ["*.csv"])]) == "" and seen)

    # ── Historique ──
    page("hist"); check("historique rempli", wait("document.querySelectorAll('#p-hist .li').length>=3")); shot("historique")
    js("const i=document.querySelector('.find input'); i.value='rien du tout'; i.dispatchEvent(new Event('input'))"); check("recherche sans résultat", wait("!!document.querySelector('#p-hist .empty')"))
    js("const i=document.querySelector('.find input'); i.value='essai'; i.dispatchEvent(new Event('input'))"); check("recherche", wait("document.querySelectorAll('#p-hist .li').length>=3"))
    n = len(e._history); js("document.querySelector('#p-hist .li [aria-label=\"'+T.hist_del+'\"]').click()"); time.sleep(.4); check("retirer une entrée", len(e._history) == n - 1)
    csv = os.path.join(SANDBOX, "h.csv"); host.save_file = lambda *a: csv
    named("#p-hist", js("return T.hist_export")); time.sleep(.4); check("export", os.path.exists(csv))
    click('#p-hist .li .b [aria-label="' + js("return T.redl") + '"]'); check("retélécharger ouvre la fiche", wait("page==='dl' && document.querySelector('#ready').classList.contains('in')")); click("#clear")
    page("hist"); named("#p-hist", js("return T.hist_clear")); time.sleep(.2); click("#sheet .red"); check("tout effacer, après confirmation", wait("!!document.querySelector('#p-hist .empty')") and not e._history); check("tout effacer remet la recherche à zéro", js("return document.querySelector('.find input').value") == ""); shot("historique-vide")

    # ── Réglages ──
    page("set"); time.sleep(.3); shot("reglages")
    js("document.querySelector('.dot.green').click()"); check("couleur appliquée tout de suite", wait("document.documentElement.dataset.accent==='green'") and e.settings()["theme"] == "green")
    js("document.querySelector('.dot.blue').click()"); time.sleep(.3)
    click("#theme"); check("thème sombre", wait("document.documentElement.dataset.theme==='dark'") and e.settings()["appearance"] == "dark"); shot("reglages-sombre")
    choose_lang = lambda code: (click("#lang"), js("[...document.querySelectorAll('.menu button')].find(b => b.textContent.includes('" + dict(i18n.LANGUAGES)[code] + "')).click()"))
    choose_lang("EN"); check("anglais", wait("document.documentElement.lang==='en'") and text("#nav button") == "Download", text("#nav button"))
    left = js("return [...document.querySelectorAll('[data-t]')].filter(x=>x.textContent===x.dataset.t).map(x=>x.dataset.t)"); check("tous les textes traduits", not left, left)
    choose_lang("FR"); wait("document.documentElement.lang==='fr'"); page("set")
    for group, i, key in (("dl", 0, "playlist_sync"), ("dl", 1, "clipboard_watch"), ("dl", 2, "keep_awake"), ("video", 0, "plays_everywhere"), ("video", 1, "keep_chapters"), ("audio", 0, "lyrics"), ("audio", 1, "same_volume"), ("audio", 2, "edit_tags")):
        before = e.settings()[key]; js(f"document.querySelectorAll('#g-{group} .sw')[{i}].click()"); time.sleep(.25); check(f"réglage {key}", e.settings()[key] != before)
    js("const r=document.querySelector('#g-dl input[type=range]'); r.value=5; r.dispatchEvent(new Event('input')); r.dispatchEvent(new Event('change'))"); time.sleep(.3); check("vitesse maximale", e.settings()["speed_limit"] == 5)
    js("const r=document.querySelector('#g-deezer input[type=range]'); r.value=6; r.dispatchEvent(new Event('input')); r.dispatchEvent(new Event('change'))"); time.sleep(.3); check("Deezer en parallèle", e.settings()["deezer_parallel"] == 6)
    js("const i=document.querySelectorAll('#g-spotify .txt'); i[0].value='identifiant-test'; i[1].value='secret-test'"); named("#g-spotify", js("return T.save")); time.sleep(.4)
    s = e.settings(); check("clé Spotify enregistrée", s["spotify_id"] == "identifiant-test" and s["spotify_secret_set"])
    check("secret illisible dans le fichier", "secret-test" not in open(paths.CONFIG_FILE, encoding="utf-8").read())
    winclip.set_text("avant"); named("#g-help", js("return T.h_copy")); time.sleep(.5); check("rapport d'erreur copié", "MediaGrabber" in winclip.get_text() and "secret-test" not in winclip.get_text())
    named("#g-help", js("return T.h_cache_go")); time.sleep(.3)

    # ── Écoute, infos d'une chanson, extinction, thème automatique ──
    from mediagrabber_app import media_edit
    from mediagrabber_app.engine import downloads
    song = os.path.join(OUT, "chanson.mp3"); subprocess.run([paths.FFMPEG_EXE, "-v", "error", "-y", "-f", "lavfi", "-i", "sine=440:d=2", "-af", "volume=-50dB", song], check=True, **paths.NO_WINDOW)
    media_edit.write_tags(song, "Titre faux", "Artiste faux")
    import base64
    e.listen = lambda url: (time.sleep(1.5), {"ok": True, "sound": "data:audio/mpeg;base64," + base64.b64encode(open(song, "rb").read()).decode()})[1]
    e._info_cache[utils.cache_key(URL)] = {"title": "Chanson d'essai", "author": "Auteur", "duration": 200, "film": None, "langs": [], "q": None}
    page("dl"); js(f"pages.dl.open({URL!r})"); check("bouton pour écouter", wait("!document.querySelector('#r-hear').hidden")); click("#r-hear")
    check("le son se lance", wait("document.querySelector('#r-hear').classList.contains('on') && !document.querySelector('#r-hear').classList.contains('load')", 5) and text("#pill") != js("return T.listen_fail"), text("#pill")); shot("ecouter")
    check("et s'arrête tout seul", wait("!document.querySelector('#r-hear').classList.contains('on')", 6)); js("document.querySelector('#clear').click()")
    e.set_option("edit_tags", True); js("SET.edit_tags = true"); fake_dl = e._dl_worker
    def one_song(url, label, fmt, clip=None): time.sleep(1.2); e._finish_ok(OUT, [song])
    e._dl_worker = one_song; offs = []; host.shutdown = lambda: offs.append(1); delay, downloads.OFF_DELAY = downloads.OFF_DELAY, 30
    e.add(URL + "&chanson=1"); check("choix « éteindre à la fin » pendant le téléchargement", wait("document.querySelector('#off').classList.contains('in')")); click("#off-b")
    check("compte à rebours", wait("document.querySelector('#sheet').open", 6) and "30" in text("#sheet p") or "29" in text("#sheet p"), text("#sheet")); shot("extinction")
    js("sheet.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}))"); time.sleep(.2); check("Entrée n'éteint pas", not offs); click("#sheet .acts .btn"); time.sleep(.4); check("annulé", not offs and not js("return sheet.open") and e._off_stop.is_set())
    check("« éteindre » n'est pas retenu", not js("return document.querySelector('#off').classList.contains('in')") and not e._off_after); downloads.OFF_DELAY = delay
    named("#n-acts", js("return T.edit_go")); check("infos de la chanson lues", wait("document.querySelector('.tags input')?.value === 'Titre faux'")); shot("infos-chanson")
    js("const i=document.querySelectorAll('.tags input'); i[0].value='Bon titre'; i[1].value='Bon artiste'"); click(".tags .btn.go"); check("et corrigées", wait("!document.querySelector('#sheet').open") and media_edit.read_tags(song)[:2] == ("Bon titre", "Bon artiste"), media_edit.read_tags(song)[:2])
    e._dl_worker = fake_dl; js("document.querySelector('#n-x').click()"); page("set"); time.sleep(.2)
    js("document.querySelectorAll('#g-look .seg button')[2].click()"); time.sleep(.5); check("thème automatique : celui de Windows", js("return document.documentElement.dataset.theme") == ("dark" if host.system_dark() else "light") and e.settings()["appearance"] == "auto"); shot("reglages-auto")
    js("document.querySelectorAll('#g-look .seg button')[1].click()"); time.sleep(.3)

    # Clic sur Télécharger pendant la lecture du lien : la lecture finit avant la réponse du clic
    slow, keep_calls = URL + "&vite=1", (e.preview, e.add)
    e.preview = lambda u: (time.sleep(.7), keep_calls[0](u))[1]; e.add = lambda *a: (time.sleep(1.4), {"ok": True})[1]
    page("dl"); js(f"pages.dl.open({slow!r})"); click("#r-go"); time.sleep(1); check("fiche encore là en attendant", js("return document.querySelector('#ready').classList.contains('in')"))
    check("clic pendant la lecture du lien : la fiche se ferme", wait("!document.querySelector('#ready').classList.contains('in')", 3) and js("return document.querySelector('#url').value") == "", js("return document.querySelector('#url').value"))
    e.preview, e.add = keep_calls; js("document.querySelector('#clear').click()")

    # ── Réglages : menus, mises à jour, guide ──
    def pick(scope, label):
        js(f"document.querySelector({scope + ' .pop'!r}).click()"); r = js(f"const b=[...document.querySelectorAll('.menu button')].find(b=>b.firstChild.nextSibling.textContent==={label!r}); if(!b) return false; b.click(); return true"); time.sleep(.3); return r
    sub_row = "[...document.querySelectorAll('#g-video .row')].find(r => r.textContent.includes(T.s_sub_lang))"; check("langue des sous-titres : cachée sans sous-titres", js(f"return {sub_row}.hidden"))
    check("sous-titres : 3 choix, retenu", pick("#g-video", js("return T.sub_all")) and e.settings()["subtitle_mode"] == "all")
    js(f"{sub_row}.querySelector('.pop').click()"); names = js("return [...document.querySelectorAll('.menu button')].map(b => b.textContent)"); js("[...document.querySelectorAll('.menu button')].find(b => b.textContent === '日本語').click()"); time.sleep(.3)
    check("puis visible, avec les 25 langues", not js(f"return {sub_row}.hidden") and names == [n for _, n in i18n.LANGUAGES] and e.settings()["subtitle_lang"] == "JA", (names, e.settings()["subtitle_lang"]))
    cookies = os.path.join(SANDBOX, "cookies.txt"); open(cookies, "w").write("# Netscape HTTP Cookie File\n"); host.pick_files = lambda *a, **k: [cookies]
    check("cookies : Firefox", pick("#g-youtube", "Firefox") and e.settings()["cookies_source"] == "firefox")
    js("document.querySelector('#g-youtube .pop').click()"); n = js("return document.querySelectorAll('.menu button').length"); js("document.body.click()"); check("cookies : 8 choix", n == 8, n)
    check("cookies : fichier demandé tout de suite", pick("#g-youtube", js("return T.ck_file")) and wait("document.querySelector('#g-youtube').textContent.includes('cookies.txt')"), e.settings()["cookies_file"])
    from mediagrabber_app import app_update, ytdlp_update
    keep = ytdlp_update.check_and_download, app_update.latest_release, app_update.enabled
    ytdlp_update.check_and_download = lambda *a, **k: None; app_update.enabled = lambda: True; app_update.latest_release = lambda: None
    named("#g-updates", js("return T.u_check")); check("vérifier : tout est à jour", wait("document.querySelector('#g-updates').textContent.includes(T.u_ok)"))
    app_update.latest_release = lambda: {"version": "9.9.9", "notes": "Nouveautés d'essai", "page": "https://exemple.invalid", "asset_url": ""}
    named("#g-updates", js("return T.u_check")); check("nouvelle version proposée dans la fenêtre", wait("sheet.open && sheet.textContent.includes(T.u_new_src)")); check("message court, dans la langue de l'app", js("return sheet.querySelector('p').textContent === T.u_new_src && !sheet.textContent.includes('essai')")); shot("mise-a-jour")
    js("document.querySelector('#sheet .btn').click()"); time.sleep(.3); check("Plus tard", not js("return sheet.open"))
    check("Plus tard : retenu", (storage.load_json(paths.CONFIG_FILE, {}).get("update_later") or {}).get("version") == "9.9.9")
    app_update.latest_release = lambda: {"version": "9.9.10", "page": "https://exemple.invalid", "asset_url": ""}
    e._save_config(update_later={"version": "9.9.10", "time": time.time()}); e.check_updates()
    check("déjà refusée : dans les Réglages, sans message", wait("document.querySelector('#g-updates').textContent.includes('9.9.10')") and (time.sleep(.6) or not js("return sheet.open")))
    ytdlp_update.check_and_download, app_update.latest_release, app_update.enabled = keep
    sw = js("return document.querySelector('#g-updates .sw').getAttribute('aria-checked')"); click("#g-updates .sw"); time.sleep(.3); check("mises à jour automatiques : interrupteur", str(e.settings()["auto_update"]).lower() != sw)
    named("#g-help", js("return T.h_open")); check("revoir le guide", wait("sheet.open")); js("document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}))"); time.sleep(.2)
    from mediagrabber_app.engine import settings as eng_set, history as eng_hist, downloads as eng_dl
    opened = []
    for m in (eng_set, eng_hist, eng_dl):
        if hasattr(m, "open_in_explorer"): m.open_in_explorer = lambda p, *a: opened.append(p)
    js("[...document.querySelectorAll('#g-help .row')][2].querySelector('button').click()"); time.sleep(.3); check("dossier des journaux", bool(opened), opened)
    named("#g-help", js("return T.h_shortcut_go")); check("raccourci : réponse affichée", wait("document.querySelector('#pill').classList.contains('on')"))

    # ── Import, filtres, grandes listes, langue pendant un travail ──
    from datetime import datetime
    e._history = [{"title": f"Titre {i}", "url": f"https://www.deezer.com/track/{i}" if i % 2 else f"https://youtu.be/t{i}", "format": "MP3, 320 kbit/s", "folder": OUT, "date": datetime.now().strftime("%d/%m/%Y %H:%M")} for i in range(60)]
    e.emit("history", {}); page("hist"); check("historique par pages", wait("document.querySelectorAll('#p-hist .li').length===40 && !!document.querySelector('.more')"))
    click(".more"); check("Afficher la suite", wait("document.querySelectorAll('#p-hist .li').length===60 && !document.querySelector('.more')"))
    pick("#p-hist", "Deezer"); check("filtre par site", wait("document.querySelectorAll('#p-hist .li').length===30"))
    js("document.querySelectorAll('#p-hist .seg button')[1].click()"); check("filtre vidéo", wait("!!document.querySelector('#p-hist .empty')"))
    js("document.querySelectorAll('#p-hist .seg button')[0].click()"); wait("document.querySelectorAll('#p-hist .li').length===30"); opened.clear()
    click('#p-hist .li [aria-label="' + js("return T.open_folder") + '"]'); time.sleep(.3); check("ouvrir le dossier d'une ligne", opened == [OUT], opened)
    page("dl"); click("#l-clear"); 
    for q in list(e._queue): e.queue_remove(q["id"])
    time.sleep(.3); host.pick_files = lambda *a, **k: [liste]; click("#import"); check("importer une liste (elle démarre)", wait("document.querySelector('#pill').textContent.includes('2')") and len(e._queue) == 2, ([q["url"] for q in e._queue], js("return document.querySelectorAll('#l-items .li').length"), js("return document.querySelector('#pill').textContent")))
    wait("!document.querySelector('nav button i')"); click("#l-clear"); time.sleep(.2)
    add("https://exemple.com/lent2", "#r-go"); wait("!!document.querySelector('nav button i')"); choose_lang("EN")
    check("langue changée pendant un téléchargement", wait("document.documentElement.lang==='en'") and e.busy() == "dl")
    check("courbe de vitesse dessinée", wait("document.querySelector('#sl').getAttribute('d').length>20")); choose_lang("FR"); wait("document.documentElement.lang==='fr'")
    n = len(e._queue); add("https://exemple.com/apres"); check("ajouter pendant un téléchargement", len(e._queue) == n + 1 and js("return !!document.querySelector('nav button i')"))
    click("#n-x"); wait("!document.querySelector('nav button i')"); page("set"); time.sleep(.3)

    # ── Pause, lien envoyé par le navigateur ──
    page("dl"); add("https://exemple.com/lent3", "#r-go"); wait("!!document.querySelector('nav button i') && !document.querySelector('#n-p').hidden"); click("#n-p")
    check("pause depuis la fenêtre", wait("!document.querySelector('nav button i') && document.querySelector('#now').textContent.includes(T.resume)") and any(q["status"] == "paused" for q in e._queue), [q["status"] for q in e._queue]); shot("pause")
    for q in list(e._queue): e.queue_remove(q["id"])
    from mediagrabber_app import browser
    page("set"); browser.drop("https://exemple.com/du-navigateur"); check("lien du navigateur : sa fiche s'ouvre", wait("page==='dl' && document.querySelector('#url').value.endsWith('/du-navigateur')", 5)); shot("navigateur"); click("#clear")
    n = len(e._queue); browser.drop("https://exemple.com/direct-navigateur", True); check("« tout de suite » : dans la file, et c'est dit", wait("document.querySelector('#pill').textContent===T.browser_got", 5) and len(e._queue) == n + 1)
    wait("!document.querySelector('nav button i')"); page("set"); check("réglage de l'extension", js("return document.querySelector('#g-extension .btn').textContent===T.ext_go")); time.sleep(.3)

    # ── Lien copié, fenêtre ──
    if not e.settings()["clipboard_watch"]: js("document.querySelectorAll('#g-dl .sw')[1].click()"); time.sleep(.3)
    winclip.set_text("https://www.youtube.com/watch?v=test0000002"); check("proposition du lien copié", wait("!document.querySelector('#copied').hidden || document.hidden && document.querySelector('#copied').textContent.includes('test0000002')", 6)); shot("lien-copie")      # cachée par une autre fenêtre, la page attend de revenir
    js("document.querySelector('#copied .ic').click()"); check("proposition refermée", js("return document.querySelector('#copied').hidden"))
    size = js("return [innerWidth,innerHeight]"); click("#ctl [data-win=win_max]"); time.sleep(.6); big = js("return [innerWidth,innerHeight]"); check("agrandir", big[0] > size[0], (size, big)); shot("agrandie")
    click("#ctl [data-win=win_max]"); time.sleep(.8); now = js("return [innerWidth,innerHeight]"); check("restaurer", now == size, (size, now))
    check("une seule fenêtre à la fois", app.instance.acquire() is None and app.instance.running())
    check("toujours aucune erreur", js("return reported") == 0)
    e._history = []; check("les vraies données ne sont pas touchées", paths.CONFIG_FILE.startswith(SANDBOX))
    click("#ctl .x"); time.sleep(4); check("la croix ferme", False, "la fenêtre est toujours là")   # sinon, run() est déjà revenu


threading.Timer(140, lambda: (print("FAIL délai dépassé", flush=True), os._exit(2))).start()
clip = winclip.get_text()
app.run(drive)
if results[-1][0] == "les vraies données ne sont pas touchées": check("la croix ferme", True)
if clip: winclip.set_text(clip)          # rend le presse-papiers comme il était
bad = [n for n, ok in results if not ok]
print(f"\nRESULTAT: {'TOUT OK' if not bad else f'{len(bad)} ECHEC(S): {bad}'} ({len(results)} vérifications)", flush=True)
os._exit(1 if bad else 0)
