"use strict";
// Le bouton posé sur la vidéo survolée. Ce fichier n'est chargé que sur les sites listés dans manifest.json.

(() => {
  const alive = () => !!chrome.runtime?.id;        // faux quand l'extension a été mise à jour ou retirée depuis
  if (window.mediagrabber?.()) return;             // déjà posé sur cette page
  window.mediagrabber = alive;
  const at = location.hostname.replace(/^(www|m|mobile|old|new)\./, "");
  const site = s => at === s || at.endsWith("." + s);
  const here = re => re.test(location.pathname) ? location.href : "";
  const inside = (v, box, link) => v.closest(box)?.querySelector(link)?.href || "";

  /** Adresse de la vidéo montrée. Dans un fil d'actualité, ce n'est pas celle de la page. Vide : pas de bouton. */
  function linkOf(v) {
    if (site("youtube.com") || site("youtube-nocookie.com")) return here(/^\/(watch|shorts\/|live\/|embed\/|clip\/)/);
    if (site("x.com") || site("twitter.com")) return inside(v, "article", 'a[href*="/status/"]') || here(/\/status\//);
    if (site("instagram.com")) return here(/^\/([^/]+\/)?(p|reel|reels|tv)\/[^/]+/) || inside(v, "article", 'a[href*="/p/"], a[href*="/reel/"]');
    if (site("tiktok.com")) return here(/\/video\/|\/embed\//);
    if (site("facebook.com")) return here(/^\/(watch|reel\/|share\/|plugins\/video)|\/videos\//);
    if (site("reddit.com")) { const p = v.closest("shreddit-post")?.getAttribute("permalink"); return p ? new URL(p, location.origin).href : here(/\/comments\//); }
    return here(/^\/./);
  }

  let box, button, words, video, shown = true, timer, busy = false;
  const text = k => { try { return chrome.i18n.getMessage(k); } catch { return ""; } };

  function build() {
    box = document.createElement("div");
    box.style.cssText = "all:initial;position:fixed;z-index:2147483647;display:none";
    const inner = box.attachShadow({mode: "closed"}), style = document.createElement("style");
    style.textContent = `button{display:flex;align-items:center;gap:7px;max-width:300px;min-height:34px;margin:0;padding:6px 13px 6px 8px;border:0;border-radius:10px;cursor:pointer;
      background:rgba(28,28,30,.86);color:#fff;font:500 13px/1.35 system-ui,sans-serif;text-align:start;box-shadow:0 2px 10px rgba(0,0,0,.35);backdrop-filter:blur(12px)}
      button:hover{background:#0071e3}button:focus-visible{outline:2px solid #fff;outline-offset:2px}img{width:20px;height:20px;flex:none}`;
    button = document.createElement("button"); button.type = "button";
    const logo = document.createElement("img"); logo.alt = "";
    logo.src = "data:image/svg+xml," + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="10" cy="10" r="7.6"/><path d="M10 6.2v7M7.2 10.6l2.8 2.8 2.8-2.8"/></svg>');
    words = document.createElement("span"); words.textContent = text("button");
    button.append(logo, words); inner.append(style, button);
    button.addEventListener("click", click);
    for (const k of ["mousedown", "mouseup", "pointerdown", "pointerup", "dblclick", "touchstart"]) button.addEventListener(k, e => e.stopPropagation());
    document.documentElement.append(box);
  }

  async function click(e) {
    e.preventDefault(); e.stopPropagation();
    if (!e.isTrusted || busy) return;        // un vrai clic seulement, pas un clic fabriqué par la page
    const url = video && linkOf(video); if (!url) return;
    busy = true;
    let r;
    try { r = await chrome.runtime.sendMessage({type: "send", url}); } catch { r = {text: text("reload") || "Reload the page"}; }
    words.textContent = r.text; clearTimeout(timer);
    timer = setTimeout(() => { busy = false; words.textContent = text("button"); hide(); }, r.ok ? 1800 : 7000);
  }
  function hide() { if (!busy && box) { box.style.display = "none"; video = null; } }

  function find(x, y) {
    for (const v of document.querySelectorAll("video")) {
      const r = v.getBoundingClientRect();
      if (r.width >= 200 && r.height >= 110 && x >= r.left && x <= r.right && y >= r.top && y <= r.bottom) return [v, r];
    }
    return [];
  }
  let last = 0;
  document.addEventListener("mousemove", function move(e) {
    if (!alive()) { box?.remove(); document.removeEventListener("mousemove", move, {capture: true}); return; }      // une version plus récente a pris le relais
    if (busy || !shown || e.timeStamp - last < 80) return;
    last = e.timeStamp;
    if (box && e.composedPath().includes(box)) return clearTimeout(timer);
    const [v, r] = document.fullscreenElement ? [] : find(e.clientX, e.clientY);
    if (!v || !linkOf(v)) return hide();
    if (!box?.isConnected) build();
    video = v;
    box.style.display = "block";
    box.style.top = `${Math.max(8, r.top + 12)}px`; box.style.left = `${Math.max(8, r.left + 12)}px`;
    clearTimeout(timer); timer = setTimeout(hide, 2200);
  }, {capture: true, passive: true});
  addEventListener("scroll", hide, {capture: true, passive: true});
  document.addEventListener("fullscreenchange", hide);

  chrome.storage.local.get({button: true}).then(s => { shown = s.button; });
  chrome.storage.onChanged.addListener(c => { if (c.button) { shown = c.button.newValue; if (!shown) hide(); } });
})();
