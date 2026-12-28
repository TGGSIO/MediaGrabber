"use strict";
// Page Réglages.

const systemDark = matchMedia("(prefers-color-scheme: dark)");
const isDark = () => SET.appearance === "auto" ? systemDark.matches : SET.appearance === "dark";
systemDark.addEventListener("change", () => { if (SET?.appearance === "auto") { applyLook(); call("win_theme", isDark(), true).catch(() => {}); } });
function applyLook() {
  const dark = isDark();
  root.dataset.theme = dark ? "dark" : "light"; root.dataset.accent = SET.theme;
  const b = $("#theme"), s = t(dark ? "to_light" : "to_dark");
  b.querySelector("use").setAttribute("href", dark ? "#i-sun" : "#i-moon"); b.title = s; b.setAttribute("aria-label", s);
  const old = $("#lang"), had = old === document.activeElement, menu = langMenu(v => v);
  menu.id = "lang"; menu.title = t("s_lang"); old.replaceWith(menu); if (had) menu.focus();
}
const langMenu = short => popup(() => BOOT.languages, LANG, setLang, t("s_lang"), short);
let changes = 0;       // une lecture partie avant un changement ne doit pas l'écraser
async function setOption(key, value) { changes++; SET = await call("set_option", key, value); return SET; }
async function setLook(v) { await setOption("appearance", v); applyLook(); call("win_theme", isDark(), v === "auto").catch(() => {}); pages.set.build(); }
async function setLang(v) {
  await setOption("lang", v); T = await call("strings"); LANG = SET.lang;
  applyTexts(); applyLook(); for (const p of Object.values(pages)) p.texts?.();
}

pages.set = (() => {
  const P = $("#p-set");
  let updBox, howOpen = false;

  const group = (id, title, intro, ...rows) => h("section", {class: "group", id: `g-${id}`}, h("h3", null, title), intro && h("p", null, intro), h("div", {class: "card"}, rows));
  const sw = (key, small) => { const label = t({clipboard_watch: "s_watch", playlist_sync: "s_sync", lyrics: "s_lyrics", auto_update: "u_auto", skip_sponsors: "s_sponsor",
    keep_awake: "s_awake", same_volume: "s_level", edit_tags: "edit_go", keep_chapters: "s_chapters", plays_everywhere: "s_plays"}[key]);
    return row(label, toggle(SET[key], v => { setOption(key, v); if (key === "clipboard_watch" && !v) pages.dl.hideCopied(); }, label), small && t(small)); };

  function spotify() {
    const id = h("input", {class: "txt", label: t("sp_id"), value: SET.spotify_id, spellcheck: "false", autocomplete: "off"});
    const secret = h("input", {class: "txt", type: "password", label: t("sp_secret"), placeholder: SET.spotify_secret_set ? "••••••••••••" : "", autocomplete: "off"});
    const done = SET.spotify_id && SET.spotify_secret_set, st = h("span", {class: `st ${done ? "ok" : ""}`, role: "status"}, t(done ? "sp_ok" : "sp_none"));
    const save = async () => {
      // Case secrète laissée vide : on garde l'ancienne, sauf si tout est effacé
      const keep = !secret.value && id.value.trim();
      SET = await call("spotify_save", id.value, keep ? null : secret.value);
      const full = SET.spotify_id && SET.spotify_secret_set, half = SET.spotify_id || SET.spotify_secret_set;
      st.className = `st ${full ? "ok" : half ? "warn" : ""}`; st.textContent = t(full ? "sp_ok" : half ? "sp_partial" : "sp_none");
      secret.value = ""; secret.placeholder = SET.spotify_secret_set ? "••••••••••••" : "";
    };
    for (const i of [id, secret]) i.addEventListener("keydown", e => { if (e.key === "Enter") save(); });
    const how = h("div", {class: `fold ${howOpen ? "o" : ""}`}, h("div", null,
      h("ol", {class: "steps"}, ["sp_s1", "sp_s2", "sp_s3", "sp_s4"].map(k => h("li", null, t(k)))), h("div", null, btn(t("sp_open"), () => call("open_link", "spotify")))));
    const more = h("button", {class: "disc", "aria-expanded": String(howOpen), onclick: () => { howOpen = how.classList.toggle("o"); more.setAttribute("aria-expanded", howOpen); }}, icon("i-chev"), t("sp_how"));
    return group("spotify", t("g_sp"), t("sp_intro"), h("div", {class: "row"}, more, h("span")), how,
      row(t("sp_id"), id), row(t("sp_secret"), secret, t({win32: "sp_secret_t", darwin: "sp_secret_mac"}[SET.os] || "sp_secret_linux")), row(st, btn(t("save"), save)));
  }

  let extOpen = false;
  function extension() {
    const steps = h("div", {class: `fold ${extOpen ? "o" : ""}`}, h("div", null, h("ol", {class: "steps"}, ["ext_s1", "ext_s2", "ext_s3", "ext_s4"].map(k => h("li", null, t(k))))));
    return group("extension", t("g_ext"), t("ext_intro"),
      row(t("ext_on"), btn(t("ext_go"), async () => { if (await answer(call("extension_install"))) { extOpen = true; steps.classList.add("o"); } })), steps);
  }

  function cookies() {
    const names = {none: t("ck_none"), ...(SET.os === "darwin" && {safari: "Safari"}), firefox: "Firefox", chrome: "Chrome", edge: "Edge", brave: "Brave", opera: "Opera", vivaldi: "Vivaldi", file: t("ck_file")};
    const choose = async () => { SET = await call("cookies_choose"); build(); };
    const menu = popup(() => Object.entries(names), SET.cookies_source, async v => { await setOption("cookies_source", v); if (v === "file" && !SET.cookies_file) await choose(); build(); }, t("s_cookies"));
    return group("youtube", t("g_yt"), null, row(t("s_cookies"), menu, t("s_cookies_t")),
      SET.cookies_source === "file" && row(t("ck_file"), [h("span", {class: "val cutword"}, SET.cookies_file || t("ck_missing")), h("button", {class: "btn small", onclick: choose}, t("ck_choose"))]));
  }

  function updates() {
    const u = SET.update, v = SET.versions;
    updBox = h("div", {class: "card"},
      row(t("u_app"), h("span", {class: "val"}, v.app)),
      row(t("u_engine"), h("span", {class: "val"}, `${v.engine}, ${t(v.engine_updated ? "u_updated" : "u_bundled")}`)),
      sw("auto_update"),
      row(h("span", {class: `st ${u.kind}`, role: "status"}, u.text), u.offer ? btn(t(u.offer.install ? "u_install" : "u_page"), () => answer(call("update_accept")), "go")
        : h("button", {class: "btn", disabled: u.kind === "work", onclick: () => call("check_updates", true)}, t("u_check"))));
    return h("section", {class: "group", id: "g-updates"}, h("h3", null, t("g_upd")), updBox);
  }

  const kb = n => n < 1 ? fmtSize(0) : fmtSize(n * 1024);

  function build() {
    if (!SET) return;
    const colors = h("div", {class: "dots", role: "radiogroup", label: t("s_color")}, ["blue", "green", "dark-blue"].map(c =>
      h("button", {class: `dot ${c}`, role: "radio", label: t("c_" + c), "aria-checked": String(SET.theme === c), onclick: async () => { await setOption("theme", c); applyLook(); build(); $(`.dot.${c}`).focus(); }})));
    const subLang = row(t("s_sub_lang"), popup(() => BOOT.languages, SET.subtitle_lang, v => setOption("subtitle_lang", v), t("s_sub_lang")));
    subLang.hidden = SET.subtitle_mode === "none";
    P.replaceChildren(h("div", {class: "col"}, h("div", {class: "head"}, h("h1", null, t("nav_set"))),
      group("look", t("g_look"), null,
        row(t("s_theme"), segmented([["light", t("light")], ["dark", t("dark")], ["auto", t("auto")]], SET.appearance, setLook, t("s_theme"))),
        row(t("s_color"), colors),
        row(t("s_lang"), langMenu())),
      group("dl", t("g_dl"), null,
        row(t("s_limit"), slider(0, 20, SET.speed_limit, v => v ? `${v} ${LANG === "FR" ? "Mo/s" : "MB/s"}` : t("unlimited"), v => setOption("speed_limit", v), t("s_limit"))),
        sw("playlist_sync", "s_sync_t"), sw("clipboard_watch", "s_watch_t"), sw("keep_awake", "s_awake_t")),
      group("video", t("video"), null, sw("plays_everywhere", "s_plays_t"),
        row(t("s_subs"), popup(() => ["none", "auto", "all"].map(k => [k, t("sub_" + k)]), SET.subtitle_mode, v => { subLang.hidden = v === "none"; setOption("subtitle_mode", v); }, t("s_subs")), t("s_subs_t")),
        subLang, sw("keep_chapters", "s_chapters_t"), sw("skip_sponsors", "s_sponsor_t")),
      group("audio", t("audio"), null, sw("lyrics", "s_lyrics_t"), sw("same_volume", "s_level_t"), sw("edit_tags", "s_edit_t")),
      extension(), cookies(), spotify(),
      group("deezer", t("g_dz"), t("dz_intro"), row(t("s_parallel"), slider(1, 10, SET.deezer_parallel, v => String(v), v => setOption("deezer_parallel", v), t("s_parallel")), t("s_parallel_t"))),
      updates(),
      group("help", t("g_help"), null,
        row(t("h_guide"), btn(t("h_open"), () => openGuide())),
        row(t("h_report"), btn(t("h_copy"), () => answer(call("report_copy"))), t("h_report_t")),
        row(t("h_logs"), btn(t("h_open"), () => call("logs_open"))),
        SET.os === "win32" && row(t("h_shortcut"), btn(t("h_shortcut_go"), async () => note((await call("shortcut")).text))),
        row(t("h_cache"), [h("span", {class: "val"}, kb(SET.cache_kb)), h("button", {class: "btn", onclick: async () => { SET = await call("cache_clear"); small.clear(); big.clear(); build(); note(t("h_cache_ok")); }}, t("h_cache_go"))])),
      h("p", {class: "foot"}, `${BOOT.name} ${BOOT.version}. ${t("made_by", {name: BOOT.author})}.`)));
  }

  let offered = null;
  on("update", async u => {
    SET.update = u;
    if (updBox?.isConnected) { const keep = $("#main").scrollTop; $("#g-updates").replaceWith(updates()); $("#main").scrollTop = keep; }
    if (u.offer && !u.offer.quiet && u.kind === "ok" && offered !== u.offer.version) offer(u.offer);
  });
  // Nouvelle version : proposée une fois, et jamais au milieu d'un téléchargement
  async function offer(o) {
    offered = o.version;
    while (sheet.open || document.querySelector("nav button i")) await new Promise(r => setTimeout(r, 3000));
    const text = t(o.install ? "u_new_t" : "u_new_src");
    const yes = await alertSheet({title: t("u_new", {v: o.version}), text, ok: t(o.install ? "u_install" : "u_page"), cancel: t("u_later")});
    if (yes) {
      if (o.install) go("set", "updates");
      answer(call("update_accept"));
    } else if (yes === false) call("update_later");      // « Plus tard » ou Échap
  }

  return {start: build, build, texts: build, async show(where) {
    const n = changes, s = await call("settings");
    if (n === changes) SET = s;
    build();
    if (where) $(`#g-${where}`)?.scrollIntoView({block: "center"});
  }};
})();
