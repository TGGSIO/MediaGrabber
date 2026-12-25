"use strict";
// Outils communs : lien avec le moteur, textes, boutons, menus, messages.

const $ = (s, r = document) => r.querySelector(s);
const root = document.documentElement;

/* ── Lien avec le moteur ─────────────────────────────────────────────── */

const bridge = new Promise(res => {
  if (location.protocol !== "file:") return res((name, args) =>       // tests dans un navigateur
    fetch("/api", {method: "POST", body: JSON.stringify([name, args])}).then(r => r.json()));
  const ok = () => res((name, args) => window.pywebview.api.call(name, args));
  if (window.pywebview?.api?.call) ok(); else addEventListener("pywebviewready", ok);
});

async function call(name, ...args) {
  const r = await (await bridge)(name, args);
  if (r && "error" in r) throw new Error(`${name} : ${r.error}`);
  return r?.value;
}

const handlers = {};
const on = (type, fn) => (handlers[type] ??= []).push(fn);

async function listen(seq) {
  for (;;) {
    let r;
    try { r = await call("events", seq); }
    catch { await new Promise(ok => setTimeout(ok, 1000)); continue; }
    if (r.closing) return;
    seq = r.seq;
    for (const e of r.events) for (const fn of handlers[e.type] || []) {
      try { fn(e.data); } catch (err) { report(err); }
    }
  }
}

let reported = 0;
function report(err) {
  console.error(err);
  if (reported++ > 5) return;
  call("page_error", String(err?.stack || err)).catch(() => {});
  if (reported === 1) alertSheet({title: t("error_title"), text: t("error_unexpected")});
}
addEventListener("error", e => report(e.error || e.message));
addEventListener("unhandledrejection", e => report(e.reason));

/* ── Textes, tailles, durées ─────────────────────────────────────────── */

let T = {}, LANG = "FR", BOOT = null, SET = null;
const t = (k, v) => { let s = T[k] ?? k; for (const n in v) s = s.replace(`{${n}}`, () => rtl() ? `\u2068${v[n]}\u2069` : v[n]); return s; };
// Chiffres 0-9 partout (-u-nu-latn), comme dans les durées et les vitesses
const LOCALES = {FR: "fr-FR", EN: "en-US", ES: "es-ES", DE: "de-DE", IT: "it-IT", PT: "pt-BR", NL: "nl-NL", PL: "pl-PL", TR: "tr-TR", RU: "ru-RU", UK: "uk-UA",
  AR: "ar-u-ca-gregory-nu-latn", FA: "fa-IR-u-nu-latn", UR: "ur-PK-u-nu-latn", HI: "hi-IN-u-nu-latn", BN: "bn-BD-u-nu-latn", TA: "ta-IN-u-nu-latn",
  ZH: "zh-CN", JA: "ja-JP", KO: "ko-KR", VI: "vi-VN", TH: "th-TH-u-nu-latn", ID: "id-ID", TL: "fil-PH", SW: "sw-KE"};
const locale = () => LOCALES[LANG];
const rtl = () => root.dir === "rtl";       // arabe, persan, ourdou : la fenêtre est retournée
const ltr = s => rtl() ? `\u2066${s}\u2069` : s;       // « 12 MB/s » garde son ordre au milieu d'un texte arabe
const num = (n, d = 0) => n.toLocaleString(locale(), {minimumFractionDigits: d, maximumFractionDigits: d});

function fmtSize(b) {
  const u = LANG === "FR" ? ["Ko", "Mo", "Go"] : ["KB", "MB", "GB"];
  if (!b) return ltr(`0 ${u[1]}`);
  if (b >= 1024 ** 3) return ltr(`${num(b / 1024 ** 3, 1)} ${u[2]}`);
  if (b >= 1024 ** 2) return ltr(`${num(b / 1024 ** 2, b < 10 * 1024 ** 2 ? 1 : 0)} ${u[1]}`);
  return ltr(`${num(Math.max(1, b / 1024))} ${u[0]}`);
}
const fmtSpeed = b => ltr(`${fmtSize(b)}/s`);
function fmtEta(s) {
  s = Math.max(1, Math.round(s));
  if (s < 60) return ltr(`${s} s`);
  const m = Math.round(s / 60);
  return ltr(m < 60 ? `${m} min` : `${Math.floor(m / 60)} h ${String(m % 60).padStart(2, "0")}`);
}
function fmtLength(s) {
  if (!s) return "";
  const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = Math.floor(s % 60), p = n => String(n).padStart(2, "0");
  return h ? `${h}:${p(m)}:${p(x)}` : `${m}:${p(x)}`;
}

function applyTexts() {
  root.lang = LANG.toLowerCase(); root.dir = ["AR", "FA", "UR"].includes(LANG) ? "rtl" : "ltr";
  for (const e of document.querySelectorAll("[data-t]")) e.textContent = t(e.dataset.t);
  for (const e of document.querySelectorAll("[data-t-label]")) { const s = t(e.dataset.tLabel); e.setAttribute("aria-label", s); if (e.tagName === "BUTTON") e.title = s; }
}

/* ── Fabrique d'éléments. Tout texte passe par textContent : un titre venu
      d'Internet ne peut jamais devenir du code ─────────────────────────── */

function h(tag, props, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v == null || v === false) continue;
    if (k === "class") e.className = v;
    else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (k === "label") { e.setAttribute("aria-label", v); if (tag === "button") e.title = v; }
    else e.setAttribute(k, v === true ? "" : v);
  }
  if (props?.class === "n") e.dir = "auto";       // un titre se lit dans le sens de sa langue
  e.append(...kids.flat().filter(k => k != null && k !== false));
  return e;
}
function icon(id) {
  const s = document.createElementNS("http://www.w3.org/2000/svg", "svg"), u = document.createElementNS("http://www.w3.org/2000/svg", "use");
  u.setAttribute("href", "#" + id); s.setAttribute("aria-hidden", "true"); s.append(u); return s;
}
const btn = (text, fn, cls = "") => h("button", {class: `btn ${cls}`, onclick: fn}, text);
const iconBtn = (id, label, fn, cls = "") => h("button", {class: `ic ${cls}`, label, onclick: fn}, icon(id));
const row = (label, control, small) => h("div", {class: "row"},
  h("span", {class: "lab"}, label, small && h("small", null, small)), h("span", null, control));

const shownPics = new Set();       // une image déjà vue réapparaît sans fondu
function picture(el, src, audio) {
  if (el.dataset.src === (src || "") + audio) return el;
  el.dataset.src = (src || "") + audio;
  const img = src && h("img", {src, alt: "", class: shownPics.has(src) ? "" : "fresh"});
  if (src) shownPics.add(src);
  el.replaceChildren(img || icon(audio ? "i-note" : "i-film"));
  return el;
}

const bare = u => u.replace(/^https?:\/\/(www\.)?/, "");

/* ── Miniatures, demandées une seule fois ────────────────────────────── */

const small = new Map(), big = new Map();
async function loadThumbs(urls, map = small) {
  const need = [...new Set(urls)].filter(u => !map.get(u));
  if (need.length) for (const [u, s] of Object.entries(await call("thumbs", need, map === big))) map.set(u, s);
}

/* ── Boutons à choix, interrupteurs, menus ───────────────────────────── */

function segmented(options, current, pick, label) {
  const knob = h("i"), el = h("div", {class: "seg", role: "radiogroup", label}, knob);
  const set = v => {
    const i = options.findIndex(o => o[0] === v);
    knob.style.width = `calc((100% - 4px) / ${options.length})`;
    knob.style.transform = `translateX(calc(${i * 100}% * var(--dir)))`;
    el.querySelectorAll("button").forEach((b, j) => { b.setAttribute("aria-checked", j === i); b.tabIndex = j === i ? 0 : -1; });
  };
  options.forEach(([v, text]) => el.append(h("button", {role: "radio", onclick: () => { set(v); pick(v); }}, text)));
  el.addEventListener("keydown", e => {
    const d = {ArrowRight: 1, ArrowLeft: -1}[e.key] * (rtl() ? -1 : 1); if (!d) return;
    const bs = [...el.querySelectorAll("button")], n = bs[(bs.indexOf(document.activeElement) + d + bs.length) % bs.length];
    n.focus(); n.click(); e.preventDefault();
  });
  set(current); el.set = set;
  return el;
}

function toggle(value, fn, label) {
  const b = h("button", {class: "sw", role: "switch", "aria-checked": String(!!value), label, onclick: () => {
    const v = b.getAttribute("aria-checked") !== "true"; b.setAttribute("aria-checked", v); fn(v); }});
  b.removeAttribute("title");
  return b;
}

let openMenu = null;
function closeMenu(focus) {
  if (!openMenu) return;
  openMenu.menu.remove(); openMenu.from.setAttribute("aria-expanded", "false");
  if (focus) openMenu.from.focus();
  openMenu = null;
}
/** options() renvoie [[valeur, texte, note], …] au moment de l'ouverture ; short(valeur) : ce que montre le bouton, si ce n'est pas le texte */
function popup(options, current, pick, label, short) {
  const text = h("span"), el = h("button", {class: "pop", "aria-haspopup": "menu", "aria-expanded": "false"}, text, icon("i-ud"));
  const set = v => { el.value = v; const o = options().find(o => o[0] === v); text.textContent = short ? short(v) : o ? o[1] : label; el.setAttribute("aria-label", `${label} : ${o ? o[1] : ""}`); };
  el.addEventListener("click", e => {
    e.stopPropagation();
    if (openMenu?.from === el) return closeMenu();
    closeMenu();
    const menu = h("div", {class: "menu", role: "menu"}, options().map(([v, s, note]) =>
      h("button", {role: "menuitemradio", "aria-checked": String(v === el.value), onclick: () => { closeMenu(true); set(v); pick(v); }},
        icon("i-ok"), s, note && h("em", null, note))));
    document.body.append(menu); openMenu = {menu, from: el}; el.setAttribute("aria-expanded", "true");
    const r = el.getBoundingClientRect(), up = r.bottom + menu.offsetHeight + 12 > innerHeight;
    menu.classList.toggle("up", up);
    menu.style.left = `${Math.max(8, rtl() ? Math.min(r.left, innerWidth - menu.offsetWidth - 8) : r.right - menu.offsetWidth)}px`;
    menu.style.top = `${Math.max(8, up ? r.top - menu.offsetHeight - 4 : r.bottom + 4)}px`;
    menu.querySelector("[aria-checked=true]")?.scrollIntoView({block: "nearest"});
    if (!e.detail) (menu.querySelector("[aria-checked=true]") || menu.firstChild)?.focus();   // ouvert au clavier
    menu.addEventListener("keydown", k => {
      const bs = [...menu.children], i = bs.indexOf(document.activeElement);
      if (k.key === "ArrowDown") bs[(i + 1) % bs.length].focus();
      else if (k.key === "ArrowUp") bs[(i - 1 + bs.length) % bs.length].focus();
      else if (k.key === "Escape" || k.key === "Tab") closeMenu(true);
      else return;
      k.preventDefault(); k.stopPropagation();
    });
  });
  set(current); el.set = set;
  return el;
}
addEventListener("click", () => closeMenu());
addEventListener("resize", () => closeMenu());
addEventListener("keydown", e => { if (e.key === "Escape") { if (openMenu) closeMenu(true); else closeSheet(false); } });

function slider(min, max, value, show, save, label) {
  const out = h("span", {class: "num"}), el = h("input", {type: "range", min, max, value, label});
  const paint = () => { out.textContent = show(+el.value); el.style.setProperty("--p", `${(el.value - min) / (max - min) * 100}%`); };
  el.addEventListener("input", paint); el.addEventListener("change", () => save(+el.value)); paint();
  return [out, el];
}

/* ── Messages dans la fenêtre ────────────────────────────────────────── */

let pillTimer;
function note(text) {
  if (!text) return;
  const p = $("#pill"); p.textContent = text; p.classList.add("on");
  clearTimeout(pillTimer); pillTimer = setTimeout(() => p.classList.remove("on"), 2600 + text.length * 35);
}

// Pas de showModal() : il bloquerait aussi les boutons de la fenêtre (réduire, fermer)
const sheet = $("#sheet"), veil = $("#veil"), behind = ["aside", "main", "#copied"].map(s => $(s));
let closeSheet = () => {};
sheet.tabIndex = -1;
sheet.addEventListener("keydown", e => {       // Entrée = bouton principal, sauf s'il détruit quelque chose
  if (e.key === "Enter" && e.target === sheet) { sheet.querySelector("[data-main]")?.click(); e.preventDefault(); }
});
/** Ouvre une feuille ; la promesse rend la valeur choisie, ou null si on la ferme (Échap). */
function openSheet(build) {
  return new Promise(res => {
    closeSheet(null);
    const back = document.activeElement;
    closeSheet = v => {
      closeSheet = () => {};
      sheet.close(); veil.hidden = true; behind.forEach(e => { e.inert = false; });
      back?.focus?.(); res(v);
    };
    closeMenu();
    sheet.replaceChildren(build(v => closeSheet(v)));
    behind.forEach(e => { e.inert = true; }); veil.hidden = false; sheet.show();
    sheet.setAttribute("aria-label", sheet.querySelector("h2")?.textContent || "");
    sheet.focus();
  });
}
function alertSheet({title, text, ok = t("ok"), cancel, danger}) {
  return openSheet(done => h("div", {class: "alert"}, h("h2", null, title), text && h("p", null, text),
    h("div", {class: "acts"}, cancel && btn(cancel, () => done(false)),
      h("button", {class: `btn ${danger ? "red" : "go"}`, "data-main": !danger, onclick: () => done(true)}, ok))));
}

/** Réponse d'une action : montre le message d'erreur s'il y en a un. */
async function answer(promise) {
  const r = await promise;
  if (!r || r.ok) { if (r?.text) note(r.text); return true; }
  if (r.code === "none") return false;
  if (r.code === "spot_no_key") {
    if (await alertSheet({title: "Spotify", text: r.text, ok: t("go_settings"), cancel: t("cancel")})) go("set", "spotify");
  } else if (["queue_dup", "import_empty", "conv_none", "bad_link", "u_busy", "qr_none"].includes(r.code)) note(r.text);
  else await alertSheet({title: t("error_title"), text: r.text});
  return false;
}

/* ── Pages ───────────────────────────────────────────────────────────── */

const pages = {};
let page = "dl";
function go(name, arg) {
  page = name;
  for (const b of document.querySelectorAll("#nav button")) {
    b.classList.toggle("on", b.dataset.page === name);
    if (b.dataset.page === name) b.setAttribute("aria-current", "page"); else b.removeAttribute("aria-current");
    $(`#p-${b.dataset.page}`).hidden = b.dataset.page !== name;
  }
  $("#main").scrollTop = 0;
  pages[name]?.show?.(arg);
}
/** Petit point dans la barre latérale : un travail tourne sur une autre page. */
function working(name, yes) {
  const b = $(`#nav [data-page=${name}]`), dot = b.querySelector("i");
  if (yes && !dot) b.append(h("i")); else if (!yes) dot?.remove();
}
