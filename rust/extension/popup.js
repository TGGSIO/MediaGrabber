"use strict";
const $ = s => document.querySelector(s), t = k => chrome.i18n.getMessage(k);

(async () => {
  document.documentElement.lang = chrome.i18n.getUILanguage(); document.documentElement.dir = t("@@bidi_dir");
  for (const e of document.querySelectorAll("[data-t]")) e.textContent = t(e.dataset.t);
  const say = s => { $("#state").hidden = !s; $("#state").textContent = s; };

  const [tab] = await chrome.tabs.query({active: true, currentWindow: true});
  const url = /^https?:/.test(tab?.url || "") ? tab.url : "";
  if (url) { $("#title").textContent = tab.title; $("#site").textContent = new URL(url).hostname.replace(/^www\./, ""); }
  else { $("#open").disabled = $("#now").disabled = true; say(t("no_page")); }

  const send = async start => {
    const r = await chrome.runtime.sendMessage({type: "send", url, start});
    say(r.text); if (r.ok) setTimeout(close, 1200);
  };
  $("#open").onclick = () => send(false); $("#now").onclick = () => send(true);

  $("#show").checked = (await chrome.storage.local.get({button: true})).button;
  $("#show").onchange = e => chrome.storage.local.set({button: e.target.checked});
})();
