"use strict";
// Choix de l'extrait : temps à taper, barre ou images à faire glisser, chapitres, plusieurs extraits.

const clock = s => fmtLength(s) || "0:00";
const between = (x, lo, hi) => Math.min(hi, Math.max(lo, x));

/** "80", "1:20", "1:02:03", "1m20" → secondes ; vide → null ; illisible → NaN (mêmes règles que le moteur). */
function readTime(text) {
  const s = text.trim().toLowerCase().replace(",", ".");
  if (!s) return null;
  if (/^\d+(\.\d+)?(:\d+(\.\d+)?){0,2}$/.test(s)) return s.split(":").reduce((n, x) => n * 60 + +x, 0);
  const m = s.match(/^(?:(\d+)h)?\s*(?:(\d+)m(?:in)?)?\s*(?:(\d+(?:\.\d+)?)s?)?$/);
  return m ? (m[1] || 0) * 3600 + (m[2] || 0) * 60 + +(m[3] || 0) : NaN;
}

/* ── Images de la vidéo, demandées planche par planche ───────────────── */

const film = (() => {
  let url = "", info = null, sheets = [], todo = [], running = 0, waiting = new Map(), fail = () => {};
  const place = s => between(Math.floor(s * info.fps), 0, info.n - 1);
  async function next() {
    if (running >= 3 || !todo.length) return;
    const i = todo.shift(), mine = url;
    if (sheets[i] !== undefined) return next();
    sheets[i] = null; running++;
    const src = await call("film_sheet", mine, i).catch(() => "");
    running--;
    if (mine === url) { sheets[i] = src; for (const f of [...waiting.values()]) f(); if (!src && sheets.every(x => x === "")) fail(); }
    next(); next();
  }
  return {
    open(u, f) { if (u !== url) { url = u; info = f; sheets = []; todo = []; } waiting.clear(); },
    onfail(f) { fail = f; },
    failed(u) { return u === url && sheets.length > 0 && sheets.every(s => s === ""); },
    /** Peint sur `el` l'image de la seconde s, tout de suite ou dès qu'elle arrive. */
    paint(el, s) {
      const draw = () => {
        const k = place(s), per = info.cols * info.rows, i = Math.min(Math.floor(k / per), info.sheets - 1), src = sheets[i];
        if (!src) { if (src === undefined) { todo.unshift(i); next(); } return; }
        waiting.delete(el);
        const c = k % per % info.cols, r = Math.floor(k % per / info.cols);
        el.style.backgroundImage = `url(${src})`; el.style.backgroundSize = `${info.cols * 100}% ${info.rows * 100}%`;
        el.style.backgroundPosition = `${info.cols > 1 ? c / (info.cols - 1) * 100 : 0}% ${info.rows > 1 ? r / (info.rows - 1) * 100 : 0}%`;
      };
      waiting.set(el, draw); draw();
    },
    /** Vidéo courte : toutes les planches d'avance, pour un glissement sans attente. */
    ahead() { if (info.sheets <= 24) { for (let i = 0; i < info.sheets; i++) if (sheets[i] === undefined) todo.push(i); next(); } },
  };
})();

/* ── Extraits ────────────────────────────────────────────────────────── */

const clipper = (() => {
  const from = $("#c-from"), to = $("#c-to"), sw = $("#clip"), tog = $("#c-view"), foldBox = $("#c-fold"), box = $("#trim"), chips = $("#c-chips");
  let link = null, dur = 0, on = false, list = [{f: "", t: ""}], cur = 0, paint = () => {}, changed = () => {}, built = "";

  const pictures = () => !!link?.film && !film.failed(link.url);
  const usable = () => dur >= 2;
  /** Extrait en secondes [début, fin], ou null si un temps est illisible. */
  function span({f, t: e}) {
    const a = readTime(f) ?? 0, b = readTime(e) ?? dur;
    return isNaN(a) || isNaN(b) || b <= a ? null : [a, b];
  }
  function keep() { list[cur] = {f: from.value, t: to.value}; }
  function put(a, b) { from.value = clock(Math.round(a)); to.value = clock(Math.round(b)); refresh(); }
  function now() { keep(); return span(list[cur]) || [0, dur]; }

  function refresh() {
    keep(); paint(); renderChips(); changed();
  }

  const drag = (el, down, move, up) => {
    el.addEventListener("pointerdown", e => {
      if (e.button) return;
      e.preventDefault(); el.focus?.(); el.setPointerCapture(e.pointerId);
      const c = down(e), go = m => move(m, c), end = () => { el.removeEventListener("pointermove", go); up(); };
      el.addEventListener("pointermove", go);
      el.addEventListener("lostpointercapture", end, {once: true});
    });
  };
  const steps = (el, step) => {
    el.addEventListener("wheel", e => { if (e.deltaY) { e.preventDefault(); step(e.deltaY < 0 ? 1 : -1); } }, {passive: false});
    el.addEventListener("keydown", e => {
      const up = ["ArrowUp", ...(el.tagName === "INPUT" ? [] : ["ArrowRight"])], down = ["ArrowDown", ...(el.tagName === "INPUT" ? [] : ["ArrowLeft"])];
      const d = up.includes(e.key) ? 1 : down.includes(e.key) ? -1 : 0;
      if (d) { e.preventDefault(); step(d * (e.shiftKey ? 10 : 1)); }
    });
  };
  const moveFrom = x => { const [, b] = now(); put(between(x, 0, b - 1), b); };
  const moveTo = x => { const [a] = now(); put(a, between(x, a + 1, dur)); };

  function build() {
    const kind = pictures() ? "film" : "plain", id = kind + link.url + LANG;
    if (built === id) return;
    built = id;
    const track = h("div", {class: "track"}), strip = h("div", {class: "strip"}), others = h("div", {class: "oth"});
    const offA = h("div", {class: "off l"}), offB = h("div", {class: "off r"}), mid = h("div", {class: "in"});
    const A = h("div", {class: "hd a", role: "slider", tabindex: "0", "aria-label": t("clip_from")}), B = h("div", {class: "hd b", role: "slider", tabindex: "0", "aria-label": t("clip_to")});
    const pic = h("i"), time = h("span"), bub = h("div", {class: "bub"}, pic, time), len = h("b");
    track.append(strip, others, offA, offB, mid, A, B, bub);
    if (kind === "film") {
      const f = link.film, r = f.w / f.h, n = between(Math.round((box.clientWidth || 640) / (48 * r)), 6, 24);
      film.open(link.url, f);
      for (let i = 0; i < n; i++) { const c = h("i"); strip.append(c); film.paint(c, (i + .5) / n * dur); }
      pic.style.height = `${r < 1 ? 170 : 108}px`; pic.style.width = `${Math.round((r < 1 ? 170 : 108) * r)}px`;
      film.ahead();
    }
    const pct = x => `${x / dur * 100}%`;
    const bubble = s => {
      bub.classList.toggle("on", s != null);
      if (s == null) return;
      const w = track.clientWidth, half = bub.offsetWidth / 2 - 14;
      bub.style.left = `${between(s / dur * w, half, w - half)}px`; time.textContent = clock(Math.round(s));
      if (kind === "film") film.paint(pic, s);
    };
    for (const [el, get, set] of [[A, () => now()[0], moveFrom], [B, () => now()[1], moveTo]]) {
      drag(el, e => ({x: e.clientX, s: get()}), (e, c) => { set(c.s + (e.clientX - c.x) / track.clientWidth * dur); bubble(get()); }, () => bubble(null));
      steps(el, d => set(get() + d));
    }
    drag(mid, e => ({x: e.clientX, r: now()}), (e, c) => {
      const l = c.r[1] - c.r[0], a = between(c.r[0] + (e.clientX - c.x) / track.clientWidth * dur, 0, dur - l);
      put(a, a + l); bubble(a);
    }, () => bubble(null));

    const ch = link.chapters || [];
    const pop = ch.length ? popup(() => ch.map(([a, b, name], i) => [i, name.length > 54 ? name.slice(0, 53) + "…" : name || String(i + 1), clock(a)]), -1,
      i => put(ch[i][0], Math.min(ch[i][1], dur)), t("chapters")) : null;
    const more = h("button", {class: "link", onclick: another}, t("clip_more"));
    box.className = `trim ${kind}`;
    box.replaceChildren(track, h("div", {class: "ends"}, h("span", null, "0:00"), len, h("span", null, clock(dur))), h("div", {class: "more-row"}, pop || h("span"), more));

    paint = () => {
      const [a, b] = now();
      A.style.left = mid.style.left = pct(a); B.style.left = pct(b); mid.style.width = pct(b - a);
      offA.style.width = `calc(${pct(a)} + 14px)`; offB.style.width = `calc(${pct(dur - b)} + 14px)`;
      len.textContent = t("clip_len", {time: clock(Math.round(b - a))});
      for (const [el, v] of [[A, a], [B, b]]) for (const [k, x] of [["valuemin", 0], ["valuemax", dur], ["valuenow", Math.round(v)], ["valuetext", clock(Math.round(v))]]) el.setAttribute("aria-" + k, x);
      pop?.set(ch.findIndex(c => c[0] === Math.round(a) && Math.min(c[1], dur) === Math.round(b)));
      others.replaceChildren(...list.map((c, i) => {
        const s = i !== cur && span(c); if (!s) return null;
        const z = h("i"); z.style.left = pct(s[0]); z.style.width = pct(s[1] - s[0]); return z;
      }).filter(Boolean));
    };
  }

  /* Plusieurs extraits : celui qu'on règle est en couleur */
  function another() {
    const [a, b] = now(), l = b - a, start = dur - b >= 1 ? b : 0;
    keep(); list.push({f: "", t: ""}); cur = list.length - 1;
    put(start, Math.min(dur, start + Math.min(l, dur - start)));
  }
  function choose(i) { keep(); cur = i; from.value = list[i].f; to.value = list[i].t; refresh(); }
  function drop(i) {
    keep(); list.splice(i, 1); if (i < cur || cur === list.length) cur--;
    from.value = list[cur].f; to.value = list[cur].t; refresh();
  }
  function renderChips() {
    const yes = on && list.length > 1;
    chips.hidden = !yes;
    chips.replaceChildren(...!yes ? [] : list.map((c, i) => h("span", {class: `chip ${i === cur ? "on" : ""}`},
      h("button", {"aria-pressed": String(i === cur), onclick: () => choose(i)}, `${c.f || "0:00"} ${t("clip_to_word")} ${c.t || t("log_clip_end")}`),
      iconBtn("i-x", t("clip_del"), () => drop(i)))));
  }

  /* Interrupteur, et bouton qui montre ou cache la barre */
  let openTimer;
  function layout() {
    const show = on && usable() && !!SET?.clip_view;
    sw.setAttribute("aria-checked", on); $("#cut").classList.toggle("o", on); $("#cut").inert = !on;
    tog.hidden = !on || !usable(); tog.textContent = t(pictures() ? "film_btn" : "bar_btn"); tog.title = t("view_show"); tog.setAttribute("aria-pressed", show);
    clearTimeout(openTimer); foldBox.classList.remove("free"); foldBox.classList.toggle("o", show);
    if (show) {
      if (!from.value.trim()) from.value = "0:00";
      if (!to.value.trim()) to.value = clock(dur);
      build(); openTimer = setTimeout(() => foldBox.classList.add("free"), 460);     // l'image agrandie dépasse du cadre
    }
    refresh();
  }
  function turn(yes) { on = yes; layout(); if (on && !SET.clip_view) from.focus(); }

  sw.onclick = () => turn(!on);
  tog.onclick = async () => { SET.clip_view = !SET.clip_view; layout(); await setOption("clip_view", SET.clip_view); };
  for (const [i, move, get] of [[from, moveFrom, () => now()[0]], [to, moveTo, () => now()[1]]]) {
    i.addEventListener("input", refresh);
    i.addEventListener("focus", () => i.select());
    steps(i, d => { if (usable()) move(get() + d); });
  }
  film.onfail(() => { if (link && on) layout(); });      // images indisponibles : la barre simple prend le relais

  return {
    onchange(f) { changed = f; },
    /** Nouvelle fiche : tout repart de zéro. */
    reset(l) {
      link = l?.state === "ok" ? l : null; dur = link?.duration || 0;
      if (l?.fresh) { on = false; list = [{f: "", t: ""}]; cur = 0; from.value = to.value = ""; built = ""; }
      layout();
    },
    texts() { if (link) { built = ""; layout(); } },
    get on() { return on && link?.clip !== false; },
    get count() { return this.on ? list.length : 0; },
    /** Part de la vidéo gardée, 0 à 1 par extrait (pour estimer la taille). */
    get share() {
      if (!this.on || !usable()) return 1;
      keep(); return list.reduce((n, c) => { const s = span(c); return n + (s ? (Math.min(s[1], dur) - Math.min(s[0], dur)) / dur : 1); }, 0);
    },
    get value() { keep(); return this.on ? {from: list[cur].f, to: list[cur].t, more: list.filter((_, i) => i !== cur).map(c => [c.f, c.t])} : {from: "", to: "", more: []}; },
  };
})();
