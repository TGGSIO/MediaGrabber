"use strict";
// Recherche par nom, écoute avant de télécharger, et choix des titres d'une playlist.

/** Dix secondes de son. Un seul extrait à la fois ; le bouton arrête celui qu'il a lancé. */
const hear = (() => {
  // Le Mac refuse un son lancé longtemps après le clic : le lecteur démarre tout de suite, sur du silence
  const SILENCE = "data:audio/wav;base64,UklGRiYAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQIAAACAgA==", player = new Audio();
  let sound = false, playing = null, ticket = 0;
  const paint = () => document.querySelectorAll("[data-hear]").forEach(b => {
    const mine = b.dataset.hear === playing, s = t(mine ? "listen_stop" : "listen");
    b.classList.toggle("on", mine); b.classList.toggle("load", mine && !sound); b.setAttribute("aria-label", s); b.title = s;
    b.querySelector("use").setAttribute("href", mine ? "#i-pause" : "#i-play");
    const text = b.querySelector("span"); if (text) text.textContent = s;
  });
  function stop() { ticket++; player.pause(); sound = false; playing = null; paint(); }
  player.onended = () => sound && stop();
  async function play(url) {
    if (playing === url) return stop();
    stop(); const mine = ticket; playing = url; paint();
    player.src = SILENCE; player.play().catch(() => {});
    const r = await call("listen", url).catch(() => ({ok: false, text: t("listen_fail")}));
    if (mine !== ticket) return;
    if (!r.ok) { stop(); return note(r.text); }
    sound = true; player.src = r.sound; paint();
    player.play().catch(() => { if (mine === ticket) { stop(); note(t("listen_fail")); } });
  }
  document.addEventListener("click", e => { const b = e.target.closest?.("[data-hear]"); if (b) play(b.dataset.hear); });
  return {paint, stop, get url() { return playing; }};
})();

const finder = (() => {
  const box = $("#found"), items = $("#f-items"), head = $("#f-title");
  let state = null, ticket = 0, pick = () => {};       // state : {text, items, pics}

  function render(show) {
    box.classList.toggle("in", !!state && show);
    if (!state) return;
    const r = state;
    head.textContent = r.items ? (r.items.length ? "YouTube" : t("search_none")) : t("searching");
    items.hidden = !r.items?.length;
    box.classList.toggle("wait", !r.items);
    items.replaceChildren(...(r.items || []).map(v => h("div", {class: "hear"}, h("button", {class: "li res", onclick: () => pick(v.url)},
      picture(h("span", {class: "pic"}), r.pics?.[v.url], false),
      h("span", {class: "b"}, h("span", null, h("span", {class: "n"}, v.title), h("span", {class: "d"}, [v.author, fmtLength(v.duration)].filter(Boolean).join(", "))))),
      h("button", {class: "ic i20", "data-hear": v.url}, icon("i-play")))));
    hear.paint();
  }
  return {
    onpick(f) { pick = f; },
    get open() { return !!state; },
    get text() { return state?.text; },
    has(u) { return !!state?.items?.some(v => v.url === u); },
    close() { state = null; ticket++; render(false); },
    render,
    async search(text, refresh) {
      const mine = ++ticket;
      state = {text}; refresh();
      const r = await call("search", text).catch(() => ({ok: false, text: t("search_fail")}));
      if (mine !== ticket) return;
      if (!r.ok) { state = null; refresh(); return note(r.text); }
      state = {text, items: r.items}; refresh();
      const pics = await call("search_pics").catch(() => ({}));
      if (mine === ticket) { state.pics = pics; refresh(); }
    },
  };
})();

const picker = (() => {
  const row = $("#row-pick"), foldBox = $("#pk-fold"), list = $("#pk-list"), all = $("#pk-all"), b = $("#pk-btn"), val = $("#pk-val");
  let link = null, items = null, off = new Set(), open = false, changed = () => {};

  const count = () => items ? items.length - off.size : null;
  function head() {
    row.hidden = !link; foldBox.classList.toggle("o", open && !!link); b.setAttribute("aria-expanded", open);
    if (!link) return;
    val.textContent = off.size ? t("pl_some", {n: num(count()), total: num(items.length)}) : t("pl_all");
    all.textContent = t(off.size ? "pl_check" : "pl_uncheck"); all.hidden = !items?.length;
  }
  function render() {
    head();
    if (!items) return list.replaceChildren(h("p", {class: "hint"}, t("pl_wait")));
    if (!items.length) return list.replaceChildren(h("p", {class: "hint"}, t("pl_none")));
    list.replaceChildren(...items.map(v => {
      const el = h("button", {class: "pk", role: "checkbox", "aria-checked": String(!off.has(v.i)), onclick: () => {
        const yes = off.has(v.i); if (yes) off.delete(v.i); else off.add(v.i);
        el.setAttribute("aria-checked", yes); head(); changed();
      }}, h("i", null, icon("i-ok")), h("span", {class: "n"}, v.title), h("span", {class: "d"}, fmtLength(v.duration)));
      return el;
    }));
  }
  b.onclick = async () => {
    open = !open; render();
    if (!open || items) return;
    const u = link.url, r = await call("playlist_items", u).catch(() => []);
    if (link?.url === u) { items = r; render(); }
  };
  all.onclick = () => { off = off.size ? new Set() : new Set(items.map(v => v.i)); render(); changed(); };
  return {
    onchange(f) { changed = f; },
    reset(l) {
      const yes = l?.state === "ok" && l.found && l.count > 1;
      if (l?.fresh || !yes) { items = null; off = new Set(); open = false; }
      link = yes ? l : null; render();
    },
    texts: render,
    /** null : toute la playlist. */
    get value() { return link && off.size ? items.filter(v => !off.has(v.i)).map(v => v.i) : null; },
  };
})();
