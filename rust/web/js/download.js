"use strict";
// Page Télécharger.

pages.dl = (() => {
  const P = $("#p-dl"), url = $("#url");
  let link = null;          // fiche affichée : {url, state: "wait"|"ok", ...aperçu}
  let Q = {items: [], busy: false, current: null, result: null};
  let status = {text: "", kind: "idle"}, prog = {}, dismissed = null;
  let speeds = [], cardId = null, sharing = false, lastKind = {audio: "fmt_mp3_320", video: "fmt_mp4_720"};
  let seg, qual, sound, timer;

  const isAudio = k => BOOT.formats.find(f => f.key === k)?.audio;
  const block = (id, yes) => $(id).classList.toggle("in", yes);
  const clean = s => {
    s = s.trim();
    return /^(?!https?:)([\w-]+\.)+[a-z]{2,}\/\S+$/i.test(s) ? "https://" + s : s;
  };

  /* ── Champ : un lien, ou un titre à chercher ── */

  const isLink = s => /^https?:\/\/\S+\.\S+$/.test(s);
  /** Le texte à chercher, ou "" si le champ est vide, contient un lien ou une recherche déjà faite. */
  function wanted() {
    const s = url.value.trim();
    return !s || /^https?:/i.test(clean(s)) || s === finder.text ? "" : s;
  }
  function paintField() {
    const s = url.value.trim(), words = !!s && !/^https?:/i.test(clean(s));
    $("#clear").hidden = !url.value; $("#paste").textContent = t(wanted() ? "search_go" : "paste");
    $("#url-icon").setAttribute("href", words ? "#i-search" : "#i-link");
  }
  function typed() {
    clearTimeout(timer); paintField();
    if (!url.value.trim()) { finder.close(); return setLink(null); }
    timer = setTimeout(() => { const u = clean(url.value); if (isLink(u)) read(u); }, 400);
  }
  function submit() {
    clearTimeout(timer);
    const u = clean(url.value);
    if (!u) return;
    if (wanted()) return find(wanted());
    if (!/^https?:/i.test(u)) return;
    if (!/^https?:\/\/\S+$/.test(u)) return note(t("bad_link"));
    if (link?.url === u && link.state === "ok") return send(true);
    read(u);
  }
  function find(text) { hideCopied(); setLink(null); finder.search(text, () => { paintField(); render(); }); }
  function clearLink() { url.value = ""; finder.close(); paintField(); setLink(null); url.focus(); }
  function back() { url.value = finder.text; setLink(null); paintField(); }

  async function read(u) {
    if (link?.url === u) return;
    hideCopied(u); paintField();
    if (!finder.has(u)) finder.close();
    setLink({url: u, state: "wait"});
    let p;
    try { p = await call("preview", u); } catch (e) { p = {url: u, found: false, clip: true, formats: {}}; }
    if (link?.url === u) { if (p.thumb) big.set(u, p.thumb); setLink({...p, url: u, state: "ok"}); }
  }
  /** « Compatible partout » changé dans les Réglages : les tailles et les qualités de la fiche ne sont plus les mêmes. */
  async function recount() {
    const l = link;
    if (l?.state !== "ok" || !l.formats || l.everywhere === undefined || l.everywhere === !!SET.plays_everywhere) return;
    const p = await call("preview", l.url).catch(() => null);
    if (p?.found && link === l) { l.formats = p.formats; l.best = p.best; l.everywhere = p.everywhere; renderReady(); }
  }
  function open(u) { go("dl"); url.value = u; paintField(); read(u); }

  /* ── Fiche avant de lancer ── */

  function setLink(l) {
    if (hear.url && hear.url !== l?.url) hear.stop();
    const fresh = !link || !l || link.url !== l.url;
    link = l;
    if (l && !Q.busy && Q.result) dismissed = Q.current;       // un nouveau lien remplace le bilan précédent
    if (l) { l.fresh = fresh; l.lang ??= l.langs?.[0]; clipper.reset(l); picker.reset(l); }
    render();
  }
  function renderReady() {
    block("#ready", !!link);
    if (!link) return;
    const l = link, wait = l.state === "wait", audioOnly = l.source === "spotify", key = SET.format_key;
    $("#ready .media").classList.toggle("wait", wait);
    picture($("#r-pic"), l.thumb, audioOnly || l.source === "deezer" || isAudio(key));
    $("#r-title").textContent = l.title || (wait ? t("reading") : bare(l.url));
    $("#r-sub").textContent = wait ? bare(l.url).slice(0, 60)
      : l.source === "spotify" ? t("sp_preview") : l.source === "deezer" ? t("dz_preview") : l.found ? l.author : t("no_preview");
    $("#r-sub2").textContent = !l.found ? "" : l.count != null ? t("pl_count", {n: num(l.count)})
      : l.live ? t("live") : [fmtLength(l.duration), l.best && t("up_to", {res: l.best})].filter(Boolean).join(", ");
    const ear = $("#r-hear"); ear.hidden = wait || !l.found || l.count != null || !!l.live;
    if (ear.dataset.hear !== l.url) { ear.dataset.hear = l.url; hear.paint(); }
    $("#row-fmt").hidden = $("#row-q").hidden = audioOnly;
    $("#row-lang").hidden = !(l.langs?.length > 1);
    if (l.langs?.length > 1) sound.set(l.lang);
    $("#row-clip").hidden = !wait && !l.clip;
    if (!wait && !l.clip) $("#c-fold").classList.remove("o");
    $("#back").hidden = !finder.has(l.url);
    $("#row-had").hidden = !l.had;
    if (l.had) { $("#had-t").textContent = t("had", {date: l.had.date}); $("#had-t").title = l.had.format; $("#had-b").hidden = !l.had.folder; }
    seg.set(isAudio(key) ? "audio" : "video"); qual.set(key);
    const f = l.formats?.[key], size = $("#r-size");
    size.replaceChildren(...[f?.wanted && h("b", null, t("q_lower", {want: f.wanted, res: f.res})), f?.size ? t("about_size", {size: fmtSize(f.size * clipper.share)}) : ""].filter(Boolean));
    const clips = clipper.count, some = picker.value;
    $("#r-go").textContent = clips > 1 ? t(Q.busy ? "clip_add_n" : "clip_go_n", {n: clips}) : Q.busy ? t("queue_add") : l.live ? t("live_go")
      : some ? t(some.length === 1 ? "pl_go_1" : "pl_go_n", {n: num(some.length)}) : t("dl_go");
    $("#r-go").disabled = $("#r-queue").disabled = some?.length === 0;
    $("#r-queue").hidden = Q.busy;
  }
  const qualities = () => BOOT.formats.filter(f => f.audio === !!isAudio(SET.format_key)).map(f => {
    const i = link?.formats?.[f.key];
    return [f.key, t(f.key.replace("fmt_", "q_")), i?.wanted ? "" : i?.size ? fmtSize(i.size) : ""];
  });
  /** « fr-CA » → « Français (Canada) ». La langue d'origine vient en premier. */
  function langName(code) {
    const base = code.replace(/-desc$/, "");
    let s = base;
    try { s = new Intl.DisplayNames([locale()], {type: "language"}).of(base) || base; } catch {}
    s = s[0].toUpperCase() + s.slice(1);
    return base === code ? s : t("lang_desc", {name: s});
  }
  const langs = () => (link?.langs || []).map((c, i) => [c, langName(c), i ? "" : t("lang_first")]);
  async function setFormat(key) {
    SET.format_key = key; lastKind[isAudio(key) ? "audio" : "video"] = key; renderReady();
    await call("set_format", key);
  }
  async function send(start) {
    if (!link) return;
    hear.stop();
    const sent = link, busy = Q.busy, cut = clipper.value;
    if ($("#r-go").disabled || !await answer(call("add", link.url, cut.from, cut.to, start || busy, cut.more, picker.value, link.langs?.[0] === link.lang ? null : link.lang))) return;
    if (link?.url === sent.url) { url.value = ""; finder.close(); paintField(); setLink(null); }
    if (busy || !start) note(t("queue_added"));
    $("#main").scrollTo({top: 0, behavior: "smooth"});
  }

  /* ── Carte en cours / terminée ── */

  const current = () => {
    const it = Q.items.find(i => i.id === Q.current);
    return it && (Q.busy || Q.result) && dismissed !== it.id ? it : null;
  };

  function renderCard() {
    const it = current(), over = !!it && !Q.busy, card = $("#card");
    block("#now", !!it);
    working("dl", Q.busy);
    if (!it) { cardId = null; return; }
    if (cardId !== it.id) { cardId = it.id; speeds = []; drawSpeed(); }
    if (!over) speedsOf = it.id;
    card.toggleAttribute("data-over", over);
    const src = big.get(it.url) || "";
    picture($("#n-pic"), src, it.audio);
    $("#n-amb").style.backgroundImage = src ? `url("${src}")` : "";
    if (!src && !big.has(it.url)) { big.set(it.url, ""); loadThumbs([it.url], big).then(renderCard); }
    $("#n-title").textContent = it.title || bare(it.url);
    $("#n-p").hidden = over || !it.pause;
    const name = t(over ? "close" : "cancel"); $("#n-x").title = name; $("#n-x").setAttribute("aria-label", name);
    if (over) renderOutcome(it); else { $("#n-sub").textContent = it.author || it.format; renderProgress(); }
  }
  let speedsOf = null;

  function renderProgress() {
    if (!Q.busy || !current()) return;
    const p = prog, bar = $("#n-bar"), known = p.value != null;
    bar.classList.toggle("indef", !known);
    if (known) { bar.firstElementChild.style.transform = `scaleX(${p.value})`; bar.setAttribute("aria-valuenow", Math.round(p.value * 100)); }
    else { bar.firstElementChild.style.transform = ""; bar.removeAttribute("aria-valuenow"); }
    const it = current(), many = p.count > 1, live = !!p.live;
    $("#n-live").hidden = !live; $("#n-x").hidden = live; $("#n-p").hidden = live || !it.pause;
    if (live) {
      $("#n-left").textContent = p.elapsed >= 1 ? t("live_since", {time: fmtLength(p.elapsed), size: fmtSize(p.done)}) : status.text;
      $("#n-right").textContent = "";
      return;
    }
    if (many) $("#n-sub").textContent = status.text;
    const receiving = p.speed > 0 || (p.done > 0 && p.value < 1);
    $("#n-left").textContent = many ? t("track_n", {i: p.index, n: p.count})
      : receiving && p.total ? t("of_size", {done: fmtSize(p.done), total: fmtSize(p.total)})
      : receiving && p.done ? fmtSize(p.done) : status.text;
    $("#n-right").textContent = !p.speed ? "" : p.eta ? t("eta", {speed: fmtSpeed(p.speed), time: fmtEta(p.eta)}) : fmtSpeed(p.speed);
  }
  function drawSpeed() {
    const W = 620, H = 46, N = 60, k = W / (N - 1), pts = speeds.slice(-N), max = Math.max(...pts, 1) * 1.12;
    let d = "", a = "";
    if (pts.length > 1) {
      const xy = pts.map((v, i) => [W - (pts.length - 1 - i) * k, H - 2 - v / max * (H - 5)].map(n => n.toFixed(1)));
      d = "M" + xy.map(p => p.join(" ")).join("L"); a = `${d}L${W} ${H}L${xy[0][0]} ${H}Z`;
    }
    $("#sl").setAttribute("d", d); $("#sa").setAttribute("d", a);
  }

  function renderOutcome(it) {
    const r = Q.result, acts = [], paused = it.status === "paused", stopped = paused || it.status === "cancelled", bad = !stopped && !r.ok;
    $("#n-x").hidden = false;
    $("#n-sub").textContent = it.author || it.format;
    $("#n-icon").setAttribute("href", bad ? "#i-warn" : paused ? "#i-pausec" : stopped ? "#i-stop" : "#i-okc");
    $("#n-text").textContent = bad ? t("failed") : paused ? (it.at ? t("paused_at", {pct: Math.floor(it.at * 100)}) : t("paused")) : stopped ? t("cancelled")
      : r.bad ? t("done_some", {ok: r.ok, bad: r.bad}) : !r.files ? t("done_sync")
      : r.files === 1 ? t("done_one", {size: fmtSize(r.bytes)}) : t("done_n", {n: num(r.files), size: fmtSize(r.bytes)});
    $("#n-why").textContent = it.status === "error" && it.error ? [it.error.text, it.error.hint].filter(Boolean).join("\n") : "";
    if (it.status === "error" || stopped) acts.push(btn(t(paused ? "resume" : "retry"), () => { dismissed = null; call("queue_retry", it.id); }));
    if (it.status === "error" && it.error?.hint) acts.push(btn(t("go_settings"), () => go("set", "youtube")));
    if (r.songs && SET.edit_tags) acts.push(btn(t("edit_go"), () => editTags()));
    if (r.files) acts.push(btn(t("qr_btn"), share));
    if (r.ok) acts.push(btn(t("open_folder"), () => call("open_result")));
    $("#n-acts").replaceChildren(...acts);
    if (!sharing) $("#qr").classList.remove("o");
  }
  /** Titre, artiste et pochette d'une chanson reçue. */
  async function editTags(i = null) {
    const r = await call("tags_read", i);
    if (!await answer(r)) return;
    const title = h("input", {class: "txt", label: t("edit_title"), value: r.title, dir: "auto", spellcheck: "false", autocomplete: "off"});
    const artist = h("input", {class: "txt", label: t("edit_artist"), value: r.artist, dir: "auto", spellcheck: "false", autocomplete: "off"});
    const pic = picture(h("div", {class: "pic"}), r.cover, true);
    const next = await openSheet(done => {
      const save = async () => { if (await answer(call("tags_save", r.i, title.value, artist.value))) done(null); };
      for (const e of [title, artist]) e.addEventListener("keydown", k => { if (k.key === "Enter") save(); });
      return h("div", {class: "alert tags"}, h("h2", null, t("edit_go")),
        r.files.length > 1 && popup(() => r.files.map((f, n) => [n, f]), r.i, n => done(n), t("edit_go")),
        h("div", {class: "both"}, h("div", null, pic, h("button", {class: "btn small", onclick: async () => {
          const c = await call("tags_cover"); if (await answer(c)) picture(pic, c.cover, true); }}, t("edit_cover"))),
        h("div", null, h("label", null, t("edit_title"), title), h("label", null, t("edit_artist"), artist))),
        h("div", {class: "acts"}, btn(t("cancel"), () => done(null)), btn(t("save"), save, "go")));
    });
    if (next != null) editTags(next);
  }
  async function share() {
    if (sharing) return unshare();
    const r = await call("share_start");
    if (!await answer(r)) return;
    sharing = true; $("#qr-img").src = r.image; $("#qr").classList.add("o");
  }
  function unshare() { sharing = false; $("#qr").classList.remove("o"); return call("share_stop"); }

  function closeCard() {
    if (Q.busy) return call("cancel");
    dismissed = Q.current; unshare(); call("queue_clear_finished"); url.focus();
  }

  /* ── File, journal ── */

  function renderList() {
    const cur = current(), items = Q.items.filter(i => i !== cur), pend = items.filter(i => i.status === "pending");
    const ended = items.some(i => i.status !== "pending" && i.status !== "paused");
    block("#list", items.length > 0);
    $("#l-title").textContent = t(Q.busy && pend.length === items.length ? "next" : "queue");
    $("#l-clear").hidden = !ended; $("#l-retry").hidden = !items.some(i => i.status === "error");
    $("#l-go").hidden = Q.busy || !pend.length;
    $("#l-items").replaceChildren(...items.map(i => {
      const pic = picture(h("div", {class: "pic"}), small.get(i.url), i.audio);
      const cut = i.clip ? `, ${fmtLength(i.clip[0]) || "0:00"} ${t("clip_to_word")} ${i.clip[1] ? fmtLength(i.clip[1]) : t("log_clip_end")}` : "";
      const st = i.status === "done" ? h("span", {class: "s ok"}, icon("i-okc"), t("st_done"))
        : i.status === "error" ? h("span", {class: "s bad"}, t("st_error"))
        : i.status === "cancelled" ? h("span", {class: "s"}, t("st_cancelled"))
        : i.status === "paused" ? h("span", {class: "s"}, t("st_paused")) : null;
      const again = ["error", "cancelled", "paused"].includes(i.status) && h("button", {class: "btn small", onclick: () => { if (!Q.busy) dismissed = null; call("queue_retry", i.id); }}, t(i.status === "paused" ? "resume" : "retry"));
      return h("div", {class: "li", title: i.error ? i.error.text : i.url}, pic, h("div", {class: "b"},
        h("div", null, h("div", {class: "n"}, i.title || bare(i.url)),
          h("div", {class: "d"}, i.error ? i.error.text : (i.title ? `${i.site}, ` : "") + i.format + (i.lang ? `, ${langName(i.lang)}` : "") + cut + (i.picked ? `, ${t("pl_picked", {n: num(i.picked)})}` : ""))),
        st, again, iconBtn("i-x", t("remove"), () => call("queue_remove", i.id))));
    }));
    const need = items.map(i => i.url).filter(u => !small.has(u));
    if (need.length) { need.forEach(u => small.set(u, "")); loadThumbs(need).then(() => need.some(u => small.get(u)) && renderList()); }
  }
  function addLog(lines) {
    const box = $("#log-lines"), end = box.scrollHeight - box.scrollTop - box.clientHeight < 30;
    box.append(...lines.map(s => h("div", null, s)));
    while (box.childElementCount > 350) box.firstChild.remove();
    if (end) box.scrollTop = box.scrollHeight;
    if (lines.length) renderLog();
  }
  function renderLog() { block("#logbox", $("#log-lines").childElementCount > 0 && (!!current() || Q.items.length > 0)); }

  function render() {
    finder.render(!link); renderReady(); renderCard(); renderList(); renderLog();
    block("#off", Q.busy); $("#off-b").setAttribute("aria-checked", !!Q.off);
    P.toggleAttribute("data-empty", !link && !finder.open && !current() && !Q.items.length);
    url.placeholder = t(link || Q.items.length ? "dl_ph_more" : "dl_ph");
  }
  function fold(b, box) {
    b.onclick = () => { const o = box.classList.toggle("o"); b.setAttribute("aria-expanded", o); if (b.id === "log-t") $("#log-c").hidden = !o; };
  }

  /* ── Lien copié ── */

  let copied = null, copiedHad = null, copiedTimer;
  function hideCopied(u) {
    if (u && u !== copied) return;
    $("#copied").hidden = true; copied = null; clearTimeout(copiedTimer);
  }
  function showCopied({url: u, had}) {
    if (!SET.clipboard_watch || u === link?.url || u === clean(url.value)) return;
    copied = u; copiedHad = had; $("#copied").hidden = true; paintCopied();
    clearTimeout(copiedTimer);
    // Fenêtre cachée par une autre : ceci attend qu'elle revienne, et les 20 secondes partent de là
    requestAnimationFrame(() => { if (copied !== u) return; $("#copied").hidden = false; clearTimeout(copiedTimer); copiedTimer = setTimeout(hideCopied, 20000); });
  }
  function paintCopied() {
    const u = copied, take = async start => {
      hideCopied(); go("dl");
      const busy = Q.busy;
      if (await answer(call("add", u, "", "", start)) && (!start || busy)) note(t("queue_added"));
    };
    $("#copied").replaceChildren(h("div", {class: "top"}, h("div", null, h("b", null, t("clip_seen")), h("p", null, bare(u)), copiedHad && h("p", null, t("had", {date: copiedHad.date}))), iconBtn("i-x", t("close"), () => hideCopied())),
      h("div", {class: "acts"}, btn(t("queue_add"), () => take(false)), btn(t("dl_go"), () => take(true), "go")));
  }

  /* ── Mise en place ── */

  function texts() {
    seg = segmented([["video", t("video")], ["audio", t("audio")]], "video", v => setFormat(lastKind[v]), t("fmt"));
    qual = popup(qualities, SET.format_key, setFormat, t("quality"));
    sound = popup(langs, link?.lang, v => { link.lang = v; }, t("lang")); $("#r-lang").replaceChildren(sound);
    $("#r-seg").replaceChildren(seg); $("#r-qual").replaceChildren(qual);
    folder(); clipper.texts(); picker.texts(); paintField(); render();
    if (copied) paintCopied();
  }
  function folder() { $("#r-folder").textContent = SET.out_folder.name; $("#r-folder").title = SET.out_folder.path; }

  function start(d) {
    lastKind[isAudio(SET.format_key) ? "audio" : "video"] = SET.format_key;
    Q = d.queue; status = d.status; prog = d.progress;
    $("#noffmpeg").hidden = BOOT.ffmpeg;
    url.oninput = typed; url.onkeydown = e => { if (e.key === "Enter") submit(); else if (e.key === "Escape" && url.value) clearLink(); };
    $("#clear").onclick = clearLink;
    $("#paste").onclick = async () => {
      if (wanted()) return submit();
      const s = await call("paste"); if (!s) return note(t("clip_empty"));
      const u = clean(s.split(/\s/)[0]);
      if (/^https?:\/\/\S+$/.test(u)) { url.value = u; paintField(); return read(u); }
      if (s.length > 120 || /[\r\n]/.test(s)) return note(t("bad_link"));      // sûrement pas un titre
      url.value = s; paintField(); submit();
    };
    finder.onpick(u => { url.value = u; paintField(); read(u); }); $("#back").onclick = back;
    clipper.onchange(() => link && renderReady()); picker.onchange(renderReady);
    $("#had-b").onclick = () => call("history_open", link.had.folder);
    $("#l-retry").onclick = () => { dismissed = null; call("queue_retry_all"); };
    $("#import").onclick = () => answer(call("import_list"));
    $("#r-choose").onclick = async () => { SET.out_folder = await call("choose_folder"); folder(); };
    $("#r-go").onclick = () => send(true); $("#r-queue").onclick = () => send(false);
    for (const i of [$("#c-from"), $("#c-to")]) i.onkeydown = e => { if (e.key === "Enter") send(true); };
    $("#n-p").onclick = () => call("pause"); $("#n-keep").onclick = () => call("live_stop");
    $("#n-x").onclick = closeCard; $("#qr-stop").onclick = unshare;
    $("#l-go").onclick = () => { dismissed = null; call("queue_start"); };
    $("#l-clear").onclick = () => { if (!Q.busy) dismissed = Q.current; call("queue_clear_finished"); };
    $("#off-b").onclick = () => call("off_set", !Q.off);
    fold($("#log-t"), $("#log")); $("#log-c").onclick = () => { $("#log-lines").replaceChildren(); $("#log-t").click(); renderLog(); call("log_clear"); };
    texts(); addLog(d.log);
    url.focus();
  }

  on("queue", q => {
    if (q.busy && !Q.busy) { dismissed = null; sharing = false; }
    Q = q; if (q.busy) prog = q.current !== cardId ? {} : prog; render();
  });
  on("status", s => { status = s; renderProgress(); });
  on("progress", p => {
    prog = p; if (p.speed > 0) { speeds.push(p.speed); if (speeds.length > 120) speeds.shift(); drawSpeed(); }
    renderProgress();
  });
  on("log", s => addLog([s]));
  // Tout est fini et l'ordinateur va s'éteindre : une minute pour changer d'avis
  let offTimer;
  on("off", async seconds => {
    clearInterval(offTimer);
    if (!seconds) { if (offTimer) closeSheet("over"); offTimer = null; return; }
    const end = Date.now() + seconds * 1000, left = () => t("off_text", {n: Math.max(0, Math.round((end - Date.now()) / 1000))});
    const asked = alertSheet({title: t("off_title"), text: left(), ok: t("off_now"), cancel: t("cancel"), danger: true});       // « danger » : Entrée ne suffit pas
    offTimer = setInterval(() => { sheet.querySelector(".alert p").textContent = left(); }, 500);
    const yes = await asked;
    if (yes === "over") return;
    clearInterval(offTimer); offTimer = null; call(yes ? "off_now" : "off_cancel");
  });
  on("clip", showCopied);
  on("browser", u => { closeSheet(null); dismissed = Q.busy ? dismissed : Q.current; open(u); });
  on("browser_added", r => { go("dl"); answer(r); });
  on("dropped", r => { if (r.text) note(r.text); if (r.files) go("conv"); else if (r.links) go("dl"); });

  return {start, texts, open, render, show() { folder(); renderReady(); recount(); url.focus(); }, hideCopied};
})();
