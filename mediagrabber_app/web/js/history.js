"use strict";
// Page Historique.

pages.hist = (() => {
  const P = $("#p-hist"), PAGE = 40;
  let search = "", kind = "", source = "", shown = 0, dirty = true, ticket = 0, timer, list, sum, lastDay, exportB, clearB, tools;

  function dayName(iso) {
    if (!iso) return t("no_date");
    const d = new Date(iso + "T12:00"), now = new Date(); now.setHours(12, 0, 0, 0);
    const gap = Math.round((now - d) / 864e5);
    if (gap === 0) return t("today");
    if (gap === 1) return t("yesterday");
    const s = d.toLocaleDateString(locale(), {weekday: "long", day: "numeric", month: "long", ...(d.getFullYear() !== now.getFullYear() && {year: "numeric"})});
    return s[0].toUpperCase() + s.slice(1);
  }

  function line(e) {
    const pic = picture(h("div", {class: "pic"}), small.get(e.url), e.kind === "audio"); pic.dataset.url = e.url;
    const el = h("div", {class: "li"}, pic, h("div", {class: "b"},
      h("div", null, h("div", {class: "n", title: e.title}, e.title), h("div", {class: "d"}, [e.format, e.time, e.folder_name].filter(Boolean).join(", "))),
      h("button", {class: "ic i20", label: t("redl"), onclick: () => pages.dl.open(e.url)}, icon("i-again")),
      e.folder && h("button", {class: "ic i20", label: t("open_folder"), onclick: () => call("history_open", e.folder)}, icon("i-folder")),
      iconBtn("i-x", t("hist_del"), async () => {
        await call("history_delete", e.key);
        const card = el.parentElement; el.remove(); shown--;
        if (!card.childElementCount) { card.previousElementSibling.remove(); card.remove(); }
        if (!shown) load(true); else stats();
      })));
    return el;
  }

  async function stats() { headline(await call("history", search, kind, source, 0, 0)); }
  function headline(r) {
    const some = r.total > 0, filtered = search || kind || source;
    sum.textContent = !some ? "" : filtered ? t("hist_found", {n: num(r.found), total: num(r.total)})
      : (r.total === 1 ? t("hist_sum_1") : t("hist_sum", {total: num(r.total), week: num(r.week)})) + (r.top ? `. ${t("hist_top", {site: r.top})}` : "");
    exportB.hidden = clearB.hidden = tools.hidden = !some;
  }

  async function load(fresh, count = PAGE) {
    const mine = ++ticket, r = await call("history", search, kind, source, fresh ? 0 : shown, count);
    if (mine !== ticket) return;
    dirty = false; headline(r);
    if (fresh) { list.replaceChildren(); shown = 0; lastDay = null; }
    list.querySelector(".more")?.remove();
    if (!r.found) {
      const none = r.total > 0;
      return list.replaceChildren(h("div", {class: "empty"}, !none && h("img", {src: "img/historique.webp", alt: ""}),
        h("h2", null, t(none ? "hist_none" : "hist_empty")), h("p", null, t(none ? "hist_none_t" : "hist_empty_t"))));
    }
    for (const e of r.entries) {
      if (e.day !== lastDay) { lastDay = e.day; list.append(h("h3", {class: "day"}, dayName(e.day)), h("div", {class: "card"})); }
      list.lastElementChild.append(line(e));
    }
    shown += r.entries.length;
    const left = r.found - shown;
    if (left > 0) list.append(h("button", {class: "btn more", onclick: () => load(false)}, t("hist_more", {n: num(Math.min(PAGE, left))})));
    const need = r.entries.map(e => e.url).filter(u => !small.has(u));
    if (need.length) {
      need.forEach(u => small.set(u, "")); await loadThumbs(need);
      for (const p of list.querySelectorAll(".pic[data-url]")) if (small.get(p.dataset.url)) picture(p, small.get(p.dataset.url), false);
    }
  }

  function build() {
    sum = h("p", {class: "sum", role: "status"}); list = h("div");
    exportB = btn(t("hist_export"), () => answer(call("history_export")));
    clearB = btn(t("hist_clear"), async () => {
      if (await alertSheet({title: t("hist_clear_q"), text: t("hist_clear_t"), ok: t("hist_clear"), cancel: t("cancel"), danger: true})) { await call("history_clear"); search = kind = source = ""; build(); load(true); }
    });
    const input = h("input", {placeholder: t("hist_search"), label: t("hist_search"), spellcheck: "false", value: search});
    input.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(() => { search = input.value; load(true); }, 200); });
    tools = h("div", {class: "tools"}, h("label", {class: "find"}, icon("i-search"), input),
      segmented([["", t("hist_all")], ["video", t("video")], ["audio", t("audio")]], kind, v => { kind = v; load(true); }, t("fmt")),
      popup(() => [["", t("hist_src_all")], ["youtube", "YouTube"], ["spotify", "Spotify"], ["deezer", "Deezer"]], source, v => { source = v; load(true); }, t("hist_src_all")));
    P.replaceChildren(h("div", {class: "col"}, h("div", {class: "head"}, h("div", {class: "titleline"}, h("div", null, h("h1", null, t("nav_hist")), sum), exportB, clearB), tools), list));
  }
  // Pendant une playlist, cela arrive souvent : on garde ce qui est déjà déplié, sans remonter en haut
  on("history", () => { dirty = true; if (page === "hist") load(true, Math.max(PAGE, Math.min(shown, 400))); });
  return {start: build, texts() { build(); dirty = true; if (page === "hist") load(true); }, show() { if (dirty) load(true); }};
})();
