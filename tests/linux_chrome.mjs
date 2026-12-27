// Un vrai Chrome, avec la vraie extension, qui envoie un lien à MediaGrabber. node linux_chrome.mjs <extension> <profil> <lien> <0|1 : tout de suite>
import {spawn} from "node:child_process";
const [ext, profile, url, now] = process.argv.slice(2);
const c = spawn("google-chrome", ["--remote-debugging-pipe", "--enable-unsafe-extension-debugging", "--no-first-run", "--no-default-browser-check", "--password-store=basic", `--user-data-dir=${profile}`, "about:blank"],
  {stdio: ["ignore", "ignore", "ignore", "pipe", "pipe"]});
let n = 0, buf = ""; const wanted = new Map(), wait = ms => new Promise(r => setTimeout(r, ms));
const cdp = (method, params = {}, sessionId) => new Promise((ok, no) => { const id = ++n; wanted.set(id, m => m.error ? no(new Error(method + " : " + m.error.message)) : ok(m.result)); c.stdio[3].write(JSON.stringify({id, method, params, sessionId}) + "\0"); });
c.stdio[4].on("data", d => { buf += d; let i; while ((i = buf.indexOf("\0")) >= 0) { const m = JSON.parse(buf.slice(0, i)); buf = buf.slice(i + 1); wanted.get(m.id)?.(m); wanted.delete(m.id); } });
setTimeout(() => { console.log("trop long"); c.kill(); process.exit(1); }, 17000);
try {
  const {id} = await cdp("Extensions.loadUnpacked", {path: ext}); await wait(1200);
  const {targetInfos} = await cdp("Target.getTargets"), t = targetInfos.find(t => t.type === "service_worker" && t.url.includes(id));
  const {sessionId} = await cdp("Target.attachToTarget", {targetId: t.targetId, flatten: true});
  const r = await cdp("Runtime.evaluate", {expression: `send(${JSON.stringify(url)}, ${now === "1"})`, awaitPromise: true, returnByValue: true}, sessionId);
  console.log(JSON.stringify(r.result.value ?? r)); await cdp("Browser.close").catch(() => {});
} catch (e) { console.log(e.message); }
await wait(800); c.kill(); process.exit(0);
