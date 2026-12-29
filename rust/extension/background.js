"use strict";
// Seul ce fichier parle à MediaGrabber. Rien ne part sur internet.

const HOST = "com.tggsio.mediagrabber";
const text = k => chrome.i18n.getMessage(k);

/** Envoie un lien à l'application. Elle s'ouvre toute seule si elle est fermée. */
async function send(url, start = false) {
  if (!/^https?:\/\/\S{3,2000}$/.test(url || "")) return {ok: false, text: text("no_page")};
  try {
    const r = await chrome.runtime.sendNativeMessage(HOST, {url, start: !!start});
    if (r?.ok) { badge(""); return {ok: true, text: text("sent")}; }
  } catch (e) { console.info("MediaGrabber :", e.message); }
  badge("!");
  return {ok: false, text: text("missing")};
}
function badge(s) {
  chrome.action.setBadgeText({text: s}); chrome.action.setBadgeBackgroundColor({color: "#c9353c"});
}

chrome.runtime.onMessage.addListener((m, from, reply) => {
  if (from.id !== chrome.runtime.id || m?.type !== "send") return;
  send(m.url, m.start).then(reply);
  return true;        // la réponse arrive plus tard
});
chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.removeAll(() => chrome.contextMenus.create({id: "send", title: text("menu"), contexts: ["link", "page", "video"]}));
  fillOpenTabs();
});

/** Le navigateur ne pose le bouton que sur les pages ouvertes ensuite : ici, on le pose aussi sur celles déjà ouvertes. */
async function fillOpenTabs() {
  const {matches, js} = chrome.runtime.getManifest().content_scripts[0];
  for (const tab of await chrome.tabs.query({url: matches}))
    chrome.scripting.executeScript({target: {tabId: tab.id, allFrames: true}, files: js}).catch(() => {});      // onglet en veille : il se rechargera de lui-même
}
chrome.contextMenus.onClicked.addListener((c, tab) => send(c.linkUrl || c.frameUrl || c.pageUrl || tab?.url));
