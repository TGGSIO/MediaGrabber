"""
Les nouveautés dans la VRAIE fenêtre : extrait (images, barre, chapitres, plusieurs), recherche, titres d'une playlist,
déjà téléchargé, Réessayer, file gardée. Le moteur est rempli de données d'essai : aucun accès à internet.
"""
import json, os, sys, tempfile, threading, time, traceback
from io import BytesIO
SANDBOX = tempfile.mkdtemp(prefix="mg_extrait_")
os.environ["APPDATA"] = os.environ["LOCALAPPDATA"] = SANDBOX
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT); os.chdir(PROJECT)
from mediagrabber_app import paths, storage, utils
from mediagrabber_app.engine.explore import data_uri
from mediagrabber_app.logs import setup_logging; setup_logging()
from mediagrabber_app.window import app
from PIL import Image

OUT = os.path.join(SANDBOX, "Sorties"); os.makedirs(OUT)
storage.save_json(paths.CONFIG_FILE, {"lang": "FR", "appearance": "light", "out_folder": OUT, "conv_folder": OUT, "auto_update": False, "clipboard_watch": False, "format_key": "fmt_mp4_720"})
storage.save_json(paths.QUEUE_FILE, [{"url": "https://exemple.com/hier", "fmt_key": "fmt_mp4_720", "clip": None, "items": None, "title": "Vidéo d'hier", "error": None}])
results = []
def check(name, ok, info=""): results.append((name, bool(ok))); print("PASS" if ok else "FAIL", name, "" if ok else f" ({info})", flush=True)
U = "https://www.youtube.com/watch?v=film000000"

def drive(host):
    try: scene(host)
    except BaseException: traceback.print_exc(); check("scénario terminé", False)
    host.close()

def scene(host):
    e, win = host.engine, host.window
    js = lambda c: win.evaluate_js("(()=>{" + c + "})()")
    def wait(c, sec=6):
        t = time.monotonic() + sec
        while time.monotonic() < t:
            if js("return !!(" + c + ")"): return True
            time.sleep(.05)
        return False
    def click(q): js(f"document.querySelector({json.dumps(q)}).click()"); time.sleep(.15)
    def key(q, k, shift=False): js(f"document.querySelector({json.dumps(q)}).dispatchEvent(new KeyboardEvent('keydown',{{key:{json.dumps(k)},shiftKey:{str(shift).lower()},bubbles:true,cancelable:true}}))")
    def write(q, v): js(f"const i=document.querySelector({json.dumps(q)});i.value={json.dumps(v)};i.dispatchEvent(new Event('input',{{bubbles:true}}))")
    def drag(q, dx):
        js(f"""const el=document.querySelector({json.dumps(q)}),r=el.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+9;el.setPointerCapture=()=>{{}};
          const ev=(n,x)=>el.dispatchEvent(new PointerEvent(n,{{clientX:x,clientY:y,pointerId:1,bubbles:true,cancelable:true,button:0}}));
          ev('pointerdown',x);for(let i=1;i<=8;i++)ev('pointermove',x+{dx}*i/8);window.bubOn=!!document.querySelector('.bub.on');ev('lostpointercapture',x+{dx})""")
    vals = lambda: js("return [document.querySelector('#c-from').value,document.querySelector('#c-to').value]")
    text = lambda q: js(f"return document.querySelector({json.dumps(q)}).textContent")
    e._fill_titles = lambda urls: None; ran = []
    def fake(url, label, fmt, clip=None, items=None): ran.append((url, clip, items)); e._finish_ok(OUT, [])
    e._dl_worker = fake
    def card(key_, **k): e._info_cache[utils.cache_key(key_)] = {"title": "Vidéo d'essai", "author": "A", "duration": 600, "film": None, "chapters": [], "q": {"h": [(720, 60_000_000)], "a": 5_000_000}, **k}
    def show(u): js(f"pages.dl.open({json.dumps(u)})"); return wait("$('#ready').classList.contains('in')&&!$('#ready').classList.contains('wait')&&$('#r-title').textContent==='Vidéo d\\'essai'")
    check("page prête", wait("window.BOOT||(typeof BOOT!=='undefined'&&BOOT)", 15))

    # ── File retrouvée ──
    check("la file d'hier est là, en attente", wait("$('#l-items').textContent.includes('Vidéo d\\'hier')") and not e._is_downloading)
    for q in list(e._queue): e.queue_remove(q["id"])

    # ── Images ──
    b = BytesIO(); Image.effect_noise((1600, 900), 90).convert("RGB").save(b, "JPEG"); sheet = data_uri(b.getvalue()); asked = []
    e.film_sheet = lambda url, n: (asked.append(n), sheet)[1]
    F = {"w": 320, "h": 180, "rows": 5, "cols": 5, "fps": .2, "n": 120, "sheets": ["a"] * 5}
    card(U, film=F, chapters=[[0, 60, "Début"], [60, 180, "Milieu"], [180, 600, "Fin"]]); show(U); click("#clip")
    check("au départ : les chiffres seuls", js("return !$('#c-fold').classList.contains('o')&&!$('#c-view').hidden&&$('#cut').classList.contains('o')") and vals() == ["", ""], vals())
    check("bouton Images", text("#c-view") == "Images"); click("#c-view")
    check("images affichées", wait("document.querySelectorAll('.strip i').length>=6&&[...document.querySelectorAll('.strip i')].every(i=>i.style.backgroundImage)")); check("chaque planche demandée une fois", sorted(asked) == [0, 1, 2, 3, 4], asked)
    check("toute la vidéo par défaut", vals() == ["0:00", "10:00"], vals()); check("les chiffres restent visibles", js("return $('#cut').classList.contains('o')&&$('#c-from').offsetWidth>40"))
    drag(".hd.a", 120); a = vals(); check("tirer le début", a[0] != "0:00" and a[1] == "10:00", a); check("image agrandie pendant le geste", js("return window.bubOn&&!document.querySelector('.bub.on')"))
    drag(".hd.b", -150); b_ = vals(); check("tirer la fin", b_[0] == a[0] and b_[1] != "10:00", b_)
    drag(".track .in", 60); c = vals(); check("déplacer tout l'extrait", c[0] != b_[0] and c[1] != b_[1], c)
    drag(".hd.a", 5000); s = js("return $('.hd.b').getAttribute('aria-valuenow')-$('.hd.a').getAttribute('aria-valuenow')"); check("le début ne dépasse pas la fin", s == 1, s)
    write("#c-from", "1:00"); write("#c-to", "2:00"); check("taper déplace la barre", js("return $('.hd.a').style.left") == "10%" and js("return $('.hd.b').style.left") == "20%")
    key(".hd.a", "ArrowRight"); key(".hd.b", "ArrowLeft", True); check("flèches du clavier", vals() == ["1:01", "1:50"], vals())
    key("#c-from", "ArrowUp"); check("flèche dans les chiffres", vals()[0] == "1:02", vals())
    write("#c-from", "abc"); check("texte illisible gardé tel quel", vals()[0] == "abc"); click("#r-go"); check("et refusé avec une explication", wait("!!document.querySelector('.alert')") and not ran, ran)
    js("document.querySelector('.alert .btn').click()"); time.sleep(.3)

    # ── Chapitres, plusieurs extraits ──
    click(".more-row .pop"); wait("document.querySelectorAll('.menu button').length===3"); js("document.querySelectorAll('.menu button')[1].click()"); time.sleep(.2)
    check("extrait par chapitre", vals() == ["1:00", "3:00"] and "Milieu" in text(".more-row .pop"), (vals(), text(".more-row .pop")))
    check("taille : 2 minutes sur 10", "11" in text("#r-size"), text("#r-size"))
    click(".more-row .link"); check("deuxième extrait", js("return document.querySelectorAll('.chip').length") == 2 and vals() == ["3:00", "5:00"] and text("#r-go") == "Télécharger 2 extraits", (vals(), text("#r-go")))
    click(".chips .chip button"); check("revenir au premier", vals() == ["1:00", "3:00"]); click("#c-view"); check("panneau refermé, extraits visibles", js("return !$('#c-fold').classList.contains('o')&&!$('#c-chips').hidden"))
    click(".more-row .link"); js("document.querySelectorAll('.chip')[2].querySelectorAll('button')[1].click()"); time.sleep(.1); check("retirer un extrait", js("return document.querySelectorAll('.chip').length") == 2)
    click("#lang"); js("[...document.querySelectorAll('.menu button')].find(b => b.textContent.includes('English')).click()"); wait("document.documentElement.lang==='en'"); check("langue changée : extraits gardés", js("return document.querySelectorAll('.chip').length") == 2 and text("#r-go") == "Download 2 clips" and text("#c-view") == "Pictures"); click("#lang"); js("[...document.querySelectorAll('.menu button')].find(b => b.textContent.includes('Français')).click()"); wait("document.documentElement.lang==='fr'")
    click("#r-go"); end = time.monotonic() + 5
    while len(ran) < 2 and time.monotonic() < end: time.sleep(.05)
    check("un téléchargement par extrait", wait("!$('#ready').classList.contains('in')") and sorted(r[1] for r in ran) == [(60, 180), (180, 300)], ran); ran.clear()

    # ── Barre, images en panne, durée inconnue ──
    card(U + "b"); show(U + "b"); check("nouvelle fiche : extrait éteint", js("return $('#clip').getAttribute('aria-checked')") == "false"); click("#clip"); check("sans images : bouton Barre", text("#c-view") == "Barre")
    click("#c-view"); check("barre simple", wait("!!document.querySelector('.trim.plain')&&!document.querySelector('.more-row .pop')"), js("return $('#trim').className+' '+$('#trim').innerHTML.slice(-300)")); drag(".hd.b", -200); check("la barre règle les chiffres", vals()[1] != "10:00", vals())
    e.film_sheet = lambda url, n: ""; card(U + "c", film=F); show(U + "c"); click("#clip"); check("images en panne : la barre prend le relais", wait("!!document.querySelector('.trim.plain')&&$('#c-view').textContent==='Barre'"))
    card(U + "d", duration=0); show(U + "d"); click("#clip"); check("durée inconnue : seulement les chiffres", js("return $('#c-view').hidden&&!$('#c-fold').classList.contains('o')"))
    e.film_sheet = lambda url, n: sheet; card(U + "v", film={**F, "w": 180, "h": 320}); show(U + "v"); click("#clip"); check("vidéo verticale", wait("document.querySelectorAll('.strip i').length>=16"), js("return document.querySelectorAll('.strip i').length"))
    check("rien ne déborde", js("return document.documentElement.scrollWidth<=innerWidth&&$('.track').getBoundingClientRect().right<=innerWidth"))

    # ── Recherche ──
    card(U + "r"); e.search = lambda q: {"ok": True, "items": [{"url": U + "r", "title": "Résultat <b>1</b>", "duration": 600, "author": "A"}] if q == "chat" else []}; e.search_pics = lambda: {U + "r": sheet}
    click("#clear"); write("#url", "chat"); check("le bouton devient Rechercher", text("#paste") == "Rechercher"); key("#url", "Enter"); click("#paste") if text("#paste") == "Rechercher" else None
    check("résultats avec miniature", wait("document.querySelectorAll('.res img').length===1") and "<b>1</b>" in text(".res .n")); click(".res"); check("résultat choisi", wait("$('#ready').classList.contains('in')&&!$('#back').hidden&&!$('#found').classList.contains('in')"))
    click("#back"); check("retour aux résultats", js("return $('#found').classList.contains('in')&&$('#url').value==='chat'&&!$('#ready').classList.contains('in')"))
    write("#url", "zzz"); click("#paste"); check("aucun résultat expliqué", wait("$('#f-title').textContent.startsWith('Aucun')")); click("#clear"); check("tout effacer", js("return !$('#found').classList.contains('in')&&$('#paste').textContent==='Coller'"))

    # ── Playlist ──
    PL = "https://www.youtube.com/playlist?list=PLessai"; card(PL, count=4, duration=0); e._lists[utils.cache_key(PL)] = [{"i": i, "title": f"Titre {i}", "duration": 60} for i in (1, 2, 4)]
    show(PL); check("pas d'extrait sur une playlist", js("return $('#row-clip').hidden&&!$('#row-pick').hidden")); click("#pk-btn"); check("titres listés, tous cochés", wait("document.querySelectorAll('.pk[aria-checked=true]').length===3"))
    click("#pk-all"); check("rien de coché : bouton bloqué", js("return $('#r-go').disabled")); js("document.querySelectorAll('.pk')[2].click()"); check("un titre", text("#r-go") == "Télécharger 1 titre" and text("#pk-val") == "1 sur 3", text("#r-go"))
    click("#r-go"); wait("!$('#ready').classList.contains('in')"); check("son vrai numéro est transmis", ran and ran[-1] == (PL, None, [4]), ran)

    # ── Déjà téléchargé, Réessayer ──
    card(U + "h"); e._history = [{"title": "T", "url": U + "h", "format": "MP4, 720p", "folder": OUT, "date": "03/12/2026 10:00"}]; opened = []; host.open_folder = opened.append
    show(U + "h"); check("déjà téléchargé signalé", js("return !$('#row-had').hidden") and text("#had-t") == "Déjà téléchargé le 03/12/2026", text("#had-t")); check("mais jamais bloqué", js("return !$('#r-go').disabled"))
    show(U + "b"); check("lien nouveau : pas de mention", js("return $('#row-had').hidden")); click("#clear")
    check("pas d'échec : pas de bouton", js("return $('#l-retry').hidden")); e._dl_worker = lambda *a, **k: e._fail("Vidéo privée", ""); e.add("https://exemple.com/a", start=False); e.add("https://exemple.com/b")
    check("échecs : bouton Réessayer", wait("!$('#l-retry').hidden")); time.sleep(.4); e._dl_worker = fake; click("#l-retry"); check("tout repart", wait("$('#l-retry').hidden") and all(q["status"] == "done" for q in e._queue), [q["status"] for q in e._queue])

    # ── Réglage, thème sombre, barre Windows ──
    js("go('set')"); time.sleep(.2); js("document.querySelectorAll('#g-video .sw')[2].click()"); time.sleep(.3); check("réglage sponsors", e.settings()["skip_sponsors"] is True)
    host.taskbar(.4); time.sleep(.4); check("avancement sur l'icône accepté par Windows", host._taskbar.error == 0, host._taskbar.error); host.taskbar(None)
    check("aucune erreur dans la page", js("return reported") == 0)

threading.Timer(75, lambda: (print("FAIL délai dépassé", flush=True), os._exit(2))).start()
app.run(drive)
bad = [n for n, ok in results if not ok]
print(f"\nRESULTAT: {'TOUT OK' if not bad else f'{len(bad)} ECHEC(S): {bad}'} ({len(results)} vérifications)", flush=True)
os._exit(1 if bad else 0)
