// Le bouton de l'extension dans un vrai Chrome, profil temporaire, fausses pages : ni internet, ni clic, ni MediaGrabber.
// node tests/test_extension_chrome.mjs
import {spawn} from "node:child_process"; import fs from "node:fs"; import os from "node:os"; import path from "node:path"; import {fileURLToPath} from "node:url";
const EXT = path.join(path.dirname(path.dirname(fileURLToPath(import.meta.url))), "extension");
const CHROME = [process.env.CHROME, "C:/Program Files/Google/Chrome/Application/chrome.exe", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"].find(p => p && fs.existsSync(p));
if (!CHROME) { console.log("SAUTÉ : Chrome absent"); process.exit(0); }
const wait = ms => new Promise(r => setTimeout(r, ms)), fails = [];
const check = (name, cond, extra) => { console.log((cond ? "PASS " : "FAIL ") + name + (cond ? "" : "  " + JSON.stringify(extra))); if (!cond) fails.push(name); };

const c = spawn(CHROME, ["--headless=new", "--remote-debugging-pipe", "--enable-unsafe-extension-debugging", "--no-first-run", "--disable-gpu",
  `--user-data-dir=${fs.mkdtempSync(path.join(os.tmpdir(), "mg_chr_"))}`, "about:blank"], {stdio: ["ignore", "ignore", "ignore", "pipe", "pipe"]});
const end = code => { c.kill(); process.exit(code); };
setTimeout(() => { console.log("FAIL délai"); end(2); }, 50000);
let n = 0, buf = ""; const wanted = new Map();
const cdp = (method, params = {}, sessionId) => new Promise((ok, no) => { const id = ++n; wanted.set(id, m => m.error ? no(new Error(method + " : " + m.error.message)) : ok(m.result)); c.stdio[3].write(JSON.stringify({id, method, params, sessionId}) + "\0"); });
const HTML = Buffer.from("<!doctype html><body style='margin:0'><video style='width:640px;height:360px;background:#246'></video>").toString("base64");
c.stdio[4].on("data", d => { buf += d; let i; while ((i = buf.indexOf("\0")) >= 0) { const m = JSON.parse(buf.slice(0, i)); buf = buf.slice(i + 1);
  if (m.id) { wanted.get(m.id)?.(m); wanted.delete(m.id); }
  else if (m.method === "Fetch.requestPaused") cdp("Fetch.fulfillRequest", {requestId: m.params.requestId, responseCode: 200, responseHeaders: [{name: "Content-Type", value: "text/html"}], body: HTML}, m.sessionId).catch(() => {}); } });

async function open(url) {
  const {targetId} = await cdp("Target.createTarget", {url: "about:blank"}), {sessionId: s} = await cdp("Target.attachToTarget", {targetId, flatten: true});
  await cdp("Fetch.enable", {patterns: [{urlPattern: "*"}]}, s); await cdp("Page.navigate", {url}, s); await wait(700); return s;
}
let x = 200;
/** Passe la souris sur la vidéo et compte les boutons visibles. */
async function buttons(s) {
  await cdp("Page.bringToFront", {}, s); await wait(200);
  for (let i = 0; i < 3; i++) { await cdp("Input.dispatchMouseEvent", {type: "mouseMoved", x: x = 200 + (x + 17) % 200, y: 200}, s); await wait(150); }
  const js = "[...document.documentElement.children].filter(e=>e.tagName==='DIV'&&e.style.zIndex==='2147483647'&&e.style.display==='block').length";
  return (await cdp("Runtime.evaluate", {expression: js, returnByValue: true}, s)).result.value;
}

try {
  const before = await open("https://www.youtube.com/watch?v=avant"), other = await open("https://example.com/watch?v=autre");
  check("pas de bouton sans l'extension", await buttons(before) === 0);
  await cdp("Extensions.loadUnpacked", {path: EXT}); await wait(1500);
  let k = await buttons(before); check("page déjà ouverte : le bouton apparaît sans recharger", k === 1, k);
  const after = await open("https://www.youtube.com/watch?v=apres");
  k = await buttons(after); check("page ouverte ensuite : un seul bouton", k === 1, k);
  k = await buttons(other); check("rien sur un autre site", k === 0, k);
  await cdp("Extensions.loadUnpacked", {path: EXT}); await wait(1500);
  k = [await buttons(before), await buttons(after)]; check("extension mise à jour : toujours un seul bouton", k.join() === "1,1", k);
} catch (e) { check("test mené au bout", false, e.message); }
console.log("\nRESULTAT: " + (fails.length ? JSON.stringify(fails) : "TOUT OK")); end(fails.length ? 1 : 0);
