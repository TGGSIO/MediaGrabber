"use strict";
// Guide de bienvenue, en 4 pages, dans la fenêtre.

async function openGuide() {
  const last = 3; let arrows;
  const seen = await openSheet(done => {
    const words = h("div", {class: "words"}), art = h("img", {alt: ""}), dots = h("div", {class: "pages", "aria-hidden": "true"}, [0, 1, 2, 3].map(() => h("i")));
    const prev = btn(t("gd_prev"), () => show(i - 1)), next = h("button", {class: "btn go", "data-main": true, onclick: () => i === last ? done(true) : show(i + 1)});
    let i = 0;
    const show = n => {
      i = n; prev.hidden = !n; next.textContent = t(n === last ? "gd_end" : "gd_next");
      art.src = `img/guide-${n}.webp`;
      words.replaceChildren(h("div", {class: "swap"}, h("h2", null, t(`gd${n}_t`)), h("p", null, t(`gd${n}_b`))));
      [...dots.children].forEach((d, k) => d.classList.toggle("on", k === n));
    };
    show(0);
    const box = h("div", {class: "guide"}, h("div", {class: "art"}, art), words,
      h("div", {class: "foot2"}, h("div", null, h("button", {class: "link", onclick: () => done(true)}, t("gd_skip"))), dots, h("div", {class: "acts"}, prev, next)));
    arrows = e => { const d = {ArrowRight: 1, ArrowLeft: -1}[e.key] * (rtl() ? -1 : 1); if (d > 0 && i < last) show(i + 1); else if (d < 0 && i) show(i - 1); };
    sheet.addEventListener("keydown", arrows);
    return box;
  });
  sheet.removeEventListener("keydown", arrows);
  if (seen) call("guide_done");      // fermé avec Échap : il reviendra au prochain lancement
}
