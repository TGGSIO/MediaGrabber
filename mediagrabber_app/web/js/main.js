"use strict";
// Démarrage.

(async () => {
  BOOT = await call("boot"); T = BOOT.strings; SET = BOOT.settings; LANG = SET.lang;
  applyTexts(); applyLook();
  pages.dl.start(BOOT.download); pages.conv.start(BOOT.convert); pages.hist.start(); pages.set.start();
  for (const b of document.querySelectorAll("#nav button")) b.onclick = () => go(b.dataset.page);
  go("dl");
  $("#theme").onclick = () => setLook(SET.appearance === "dark" ? "light" : "dark");
  $("#lang").onclick = () => setLang(LANG === "FR" ? "EN" : "FR");
  $("#main").addEventListener("scroll", e => { $("#bartop").classList.toggle("on", e.target.scrollTop > 8); closeMenu(); });

  for (const b of document.querySelectorAll("#ctl button")) b.onclick = () => call(b.dataset.win).catch(() => {});
  const maxi = () => $("#maxi").setAttribute("href", outerWidth >= screen.availWidth ? "#w-restore" : "#w-max");
  addEventListener("resize", maxi); maxi();

  on("message", m => m.kind === "error" ? alertSheet(m) : note(m.title));
  on("ask_quit", async what => {
    const k = what === "conv" ? "quit_conv" : "quit";
    if (await alertSheet({title: t(k + "_title"), text: t(k + "_text"), ok: t("quit_go"), cancel: t("cancel"), danger: true})) call("win_close", true);
  });

  /* Glisser-déposer : les liens passent par ici, les fichiers par la fenêtre (elle seule connaît leur chemin) */
  let depth = 0;
  const over = yes => $("#drop").classList.toggle("on", yes);
  const useful = e => ["Files", "text/uri-list", "text/plain"].some(k => e.dataTransfer?.types.includes(k));
  addEventListener("dragenter", e => { if (useful(e)) { depth++; over(true); } });
  addEventListener("dragleave", () => { if (depth && !--depth) over(false); });
  addEventListener("dragover", e => { e.preventDefault(); if (e.dataTransfer) e.dataTransfer.dropEffect = "copy"; });
  addEventListener("drop", e => {
    e.preventDefault(); depth = 0; over(false);
    if (e.dataTransfer.files.length) {
      if (document.documentElement.dataset.os === "mac") call("win_drop");
      return;
    }
    const text = e.dataTransfer.getData("text/uri-list") || e.dataTransfer.getData("text/plain");
    if (/https?:\/\//.test(text)) call("drop", [], text.split(/\r?\n/).filter(l => !l.startsWith("#")).join("\n"));
  });
  addEventListener("contextmenu", e => e.preventDefault());

  // À l'ouverture, Windows pose le curseur sur le premier bouton venu : on le remet au bon endroit
  addEventListener("focus", () => setTimeout(() => (sheet.open ? sheet : $("#url")).focus(), 60), {once: true});

  listen(BOOT.seq);
  await document.fonts.ready;
  await call("page_ready").catch(() => {});
  if (BOOT.guide) openGuide();
})().catch(report);
