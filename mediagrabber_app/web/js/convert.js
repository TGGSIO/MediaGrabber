"use strict";
// Page Convertir.

pages.conv = (() => {
  const P = $("#p-conv");
  let S = null, logOpen = false, shape = "";

  const pick = (action) => answer(call(action));

  function empty() {
    return h("div", {class: "col"}, h("div", {class: "zone"},
      h("img", {src: "img/convertir.webp", alt: ""}), h("h1", null, t("conv_title")), h("p", null, t("conv_drop")),
      h("div", {class: "acts"}, btn(t("conv_folder"), () => pick("conv_pick_folder")), btn(t("conv_files"), () => pick("conv_pick"), "go"))));
  }

  function line(f) {
    const end = f.status === "done" ? h("span", {class: "s ok"}, icon("i-okc"))
      : f.status === "error" ? h("span", {class: "s bad"}, t("st_error"))
      : f.status === "cancelled" ? h("span", {class: "s"}, t("st_cancelled"))
      : f.status === "running" ? h("span", {class: "s"}, h("span", {class: "meter"}, h("i"))) : null;
    const el = h("div", {class: "li", title: f.error || f.path},
      h("div", {class: "pic"}, icon(/\.(mp3|m4a|wav|flac|ogg|opus)$/i.test(f.name) ? "i-note" : "i-film")),
      h("div", {class: "b"}, h("div", null, h("div", {class: "n"}, f.name), h("div", {class: "d"}, f.error || fmtSize(f.size))), end,
        !S.running && !S.result && iconBtn("i-x", t("remove"), () => call("conv_remove", f.id))));
    if (f.status === "running") el.querySelector(".meter i").style.transform = `scaleX(${f.value})`;
    return el;
  }

  function headline() {
    const n = S.files.length, r = S.result;
    if (S.running) return t("conv_running", {i: Math.min(n, S.files.filter(f => ["done", "error"].includes(f.status)).length + 1), n});
    if (!r) return n === 1 ? t("conv_1") : t("conv_n", {n: num(n)});
    if (r.cancelled) return t("conv_cancelled");
    return r.n === 1 ? t(r.ok ? "conv_done_1" : "conv_failed") : t("conv_done_n", {ok: num(r.ok), n: num(r.n)});
  }

  function full() {
    const lock = S.running || S.result;
    const where = h("span", {class: "val cutword", title: S.folder.path}, S.folder.name);
    const actions = S.running ? [btn(t("cancel"), () => call("conv_cancel"))]
      : S.result ? [btn(t("conv_new"), () => call("conv_clear")), S.result.ok && btn(t("open_folder"), () => call("conv_open"), "go")]
      : [btn(t("conv_go"), () => answer(call("conv_start")), "go")];
    const lines = h("div", {class: "log"}, S.log.map(s => h("div", null, s)));
    const logBox = h("div", {class: `fold ${logOpen ? "o" : ""}`}, h("div", null, lines));
    const disc = h("button", {class: "disc", "aria-expanded": String(logOpen), onclick: () => {
      logOpen = logBox.classList.toggle("o"); disc.setAttribute("aria-expanded", logOpen); }}, icon("i-chev"), h("span", null, t("log")));
    return h("div", {class: "col"},
      h("div", {class: "head titleline"}, h("div", null, h("h1", null, t("nav_conv")), h("p", {class: "sum", role: "status"}, headline())),
        !lock && btn(t("conv_folder"), () => pick("conv_pick_folder")), !lock && btn(t("conv_add"), () => pick("conv_pick"))),
      h("div", {class: "card scroll"}, S.files.map(line)),
      h("div", {class: "card gap"},
        row(t("conv_to"), lock ? h("span", {class: "val"}, S.format) : popup(() => S.formats.map(f => [f, f]), S.format, async f => { S.format = await call("conv_set_format", f); }, t("conv_to"))),
        row(t("save_in"), [where, !lock && h("button", {class: "btn small", onclick: async () => {
          const f = await call("conv_choose_folder"); S.folder = f; where.textContent = f.name; where.title = f.path; }}, t("modify"))])),
      h("div", {class: "end"}, h("p"), actions),
      S.log.length > 0 && h("div", {class: "lhead slim"}, disc), S.log.length > 0 && logBox);
  }

  function set(s) {
    const old = S; S = s;
    working("conv", s.running);
    // Pendant la conversion, seules les barres bougent : on ne redessine pas la page
    const now = JSON.stringify([s.running, s.result, s.folder, s.format, s.log.length, s.files.map(f => [f.id, f.status])]);
    if (old && now === shape) {
      const lines = P.querySelectorAll(".li");
      s.files.forEach((f, i) => {
        const m = f.status === "running" && lines[i]?.querySelector(".meter i");
        if (m) m.style.transform = `scaleX(${f.value})`;
      });
      return;
    }
    shape = now;
    const top = P.querySelector(".scroll")?.scrollTop || 0;
    P.replaceChildren(s.files.length ? full() : empty());
    const list = P.querySelector(".scroll"); if (list) list.scrollTop = top;
    if (s.running) P.querySelector(".meter")?.closest(".li").scrollIntoView({block: "nearest"});
  }
  on("convert", set);
  return {start: set, texts() { shape = ""; set(S); }};
})();
