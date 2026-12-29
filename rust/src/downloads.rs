//! Télécharger : file d'attente, journal, progression, presse-papier, dépôt sur la fenêtre, infos des chansons, partage.

use crate::engine::{Engine, E};
use crate::i18n::{self, Format, FORMATS};
use crate::js::*;
use crate::utils::{self, split_ext};
use crate::ytdlp::Fail;
use crate::{browser, explore, info, logs, media_edit, paths, share, storage, win};
use std::collections::BTreeSet;
use std::path::Path;

pub type Clip = Option<(f64, Option<f64>)>;
const WAITING: &[&str] = &["pending", "running", "paused"];        // pas encore terminé
const ROOM_MIN: i64 = 50 * 1024 * 1024;       // place toujours gardée libre sur le disque
const OFF_DELAY: u64 = 60;                    // secondes pour changer d'avis avant l'extinction
const PICTURES: &[&str] = &["jpg", "jpeg", "png", "webp", "gif"];

#[derive(Clone, Default)]
pub struct Item {
    pub id: i64, pub url: String, pub key: Option<&'static str>, pub label: String, pub clip: Clip, pub items: Option<Vec<i64>>, pub lang: Option<String>,
    pub status: &'static str, pub everywhere: bool, pub title: String, pub error: Value, pub at: Option<f64>, pub resumed: bool,
    /// Morceaux sur le disque, à effacer si l'élément est retiré sans avoir abouti.
    pub temp: BTreeSet<String>,
    /// (infos, fichier) déjà reçus : gardés pendant une pause.
    pub tracks: Vec<(Value, String)>,
}
impl Item { pub fn format(&self) -> &'static Format { i18n::format(self.key.unwrap_or("fmt_mp3_320")).unwrap() } }

#[derive(Default)]
pub struct Dl {
    pub queue: Vec<Item>, next: i64, pub busy: bool, pub stop_queue: bool, pausing: bool, current: Option<i64>, result: Value, status: Value, progress: Map<String, Value>, pub log: Vec<String>,
    last_ok: bool, last_path: String, last_files: Vec<String>, error: Value, saved: Value, pub off: bool, run_done: usize, songs: Vec<String>, cover: Option<Vec<u8>>, clip_last: String,
}

fn lang_code(v: &Value) -> Option<String> { v.as_str().filter(|c| utils::re!(r"^[A-Za-z0-9][A-Za-z0-9-]{1,19}$").is_match(c)).map(String::from) }
fn clip_json(c: Clip) -> Value { c.map_or(Value::Null, |(a, z)| json!([a, z])) }

impl Engine {
    // ── Journal, état, progression ──────────────────────────────────────────

    pub fn log(&self, msg: &str) {
        let m = msg.trim(); if m.is_empty() { return; }
        logs::info!("journal | {m}"); let mut d = self.dl.lock().unwrap(); d.log.push(m.into()); let n = d.log.len().saturating_sub(350); d.log.drain(..n); drop(d); self.emit("log", json!(m));
    }
    pub fn say(&self, key: &str, values: &[(&str, &str)]) { self.log(&self.tf(key, values)); }
    /// kind : idle, work, ok, warn, error.
    pub fn status(&self, text: &str, kind: &str) { let v = json!({"text": text, "kind": kind}); self.dl.lock().unwrap().status = v.clone(); self.emit("status", v); }
    pub fn progress(&self, values: Value) {
        let mut d = self.dl.lock().unwrap(); if let Value::Object(v) = values { d.progress.extend(v); } let v = Value::Object(d.progress.clone()); drop(d);
        self.emit("progress", v); self.show_taskbar();
    }
    /// Avancement de toute la file sur l'icône de la barre Windows.
    fn show_taskbar(&self) {
        let d = self.dl.lock().unwrap();
        let v = if !d.busy { None } else {
            let (value, left) = (d.progress.get("value").and_then(Value::as_f64), d.queue.iter().filter(|q| q.status == "pending").count() + 1);
            Some(if value.is_none() && d.run_done == 0 { -1.0 } else { ((d.run_done as f64 + value.unwrap_or(0.0)) / (d.run_done + left) as f64).min(1.0) })
        };
        drop(d); self.host.taskbar(v);
    }
    pub fn say_stopped(&self) { let t = self.t(if self.dl.lock().unwrap().pausing { "paused" } else { "cancelled" }); self.log(&t); self.status(&t, "idle"); }
    /// Note l'échec de l'élément en cours : journal, conseil, carte.
    pub fn fail(&self, text: &str, hint: &str) {
        self.dl.lock().unwrap().error = json!({"text": text, "hint": hint}); self.say("log_error", &[("msg", text)]); self.log(hint); self.status(&self.t("error"), "error");
    }
    /// Arrêt d'un téléchargement : annulé, plus de place, ou vraie erreur.
    pub fn ended(&self, f: Fail) {
        match f { _ if self.cancel.is_set() => self.say_stopped(), Fail::Cancel => self.say_stopped(), Fail::Room(t) => self.fail(&t, ""),
            Fail::Msg(m) if m.contains("No space left") => self.fail(&self.t("log_disk_full"), ""), Fail::Msg(m) => self.fail(m.lines().last().unwrap_or(&self.t("error")), &self.hint(&m)) }
    }
    /// À appeler par un téléchargement réussi.
    pub fn finish_ok(&self, folder: &str, files: Vec<String>) { let mut d = self.dl.lock().unwrap(); d.last_ok = true; d.last_path = folder.into(); d.last_files = files.into_iter().filter(|f| Path::new(f).is_file()).collect(); }

    // ── File d'attente : un élément à la fois, format figé à l'ajout ────────

    pub fn item<R>(&self, id: i64, f: impl FnOnce(&mut Item) -> R) -> Option<R> { self.dl.lock().unwrap().queue.iter_mut().find(|q| q.id == id).map(f) }

    fn queue_state(&self) -> Value {
        let d = self.dl.lock().unwrap(); let skip = d.queue.len().saturating_sub(200);
        let items: Vec<Value> = d.queue[skip..].iter().map(|q| {
            let i = self.cached(&q.url); let title = if q.title.is_empty() { s(&i, "title") } else { &q.title };
            json!({"id": q.id, "url": q.url, "title": title, "author": s(&i, "author"), "site": utils::domain(&q.url), "format": q.key.map_or(q.label.clone(), |k| self.t(k)), "audio": q.format().audio, "clip": clip_json(q.clip),
                "picked": q.items.as_ref().map_or(0, Vec::len), "lang": q.lang, "pause": q.clip.is_none(), "at": q.at, "status": q.status, "error": q.error})
        }).collect();
        json!({"items": items, "current": d.current, "busy": d.busy, "result": d.result, "off": d.off})
    }
    pub fn emit_queue(&self) { let v = self.queue_state(); self.emit("queue", v); self.queue_save(); }
    pub fn download_state(&self) -> Value {
        let queue = self.queue_state(); let share = self.share.lock().unwrap().as_ref().map_or(Value::Null, |s| s.info.clone()); let d = self.dl.lock().unwrap();
        json!({"queue": queue, "status": if d.status.is_null() { json!({"text": "", "kind": "idle"}) } else { d.status.clone() }, "progress": d.progress, "log": d.log, "share": share})
    }
    /// La file est gardée sur le disque : ce qui n'est pas terminé revient à la prochaine ouverture.
    fn queue_save(&self) {
        let mut d = self.dl.lock().unwrap(); if self.closing.is_set() { return; }          // en fermant, l'élément en cours passe à « annulé » : on garde la file d'avant
        let keep: Vec<Value> = d.queue.iter().filter(|q| WAITING.contains(&q.status) || q.status == "error").map(|q| json!({"url": q.url, "fmt_key": q.key, "clip": clip_json(q.clip), "items": q.items, "lang": q.lang, "everywhere": q.everywhere,
            "paused": q.status == "paused", "title": if q.title.is_empty() { s(&self.cached(&q.url), "title").to_string() } else { q.title.clone() }, "error": if q.status == "error" { q.error.clone() } else { Value::Null },
            "temp": q.temp.iter().filter(|p| p.ends_with(".part")).collect::<Vec<_>>()})).collect();
        let keep = json!(keep); if keep != d.saved { storage::save(&paths::config("queue.json"), &keep); d.saved = keep; }
    }
    /// Remet la file en attente, sans rien lancer. Une ligne illisible est ignorée.
    pub fn queue_restore(&self, saved: &[Value]) {
        for x in saved.iter().filter(|x| utils::is_link(s(x, "url"))) {
            let clip = x["clip"].as_array().and_then(|c| Some((c.first()?.as_f64()?, c.get(1).and_then(Value::as_f64)))); let key = i18n::format(s(x, "fmt_key")).map_or(self.format_key(), |f| f.key.into());
            let items = x["items"].as_array().map(|l| l.iter().filter_map(Value::as_i64).collect::<Vec<_>>()).filter(|l| !l.is_empty());
            let Ok(mut q) = self.make_item(s(x, "url"), &key, clip, items, lang_code(&x["lang"]), false) else { continue };
            q.everywhere = b(x, "everywhere"); q.title = s(x, "title").into(); q.temp = list(x, "temp").iter().filter_map(Value::as_str).filter(|p| p.ends_with(".part")).map(String::from).collect();
            if b(x, "paused") { q.status = "paused"; }
            if x["error"].is_object() { q.status = "error"; q.error = json!({"text": s(&x["error"], "text"), "hint": s(&x["error"], "hint")}); }
            self.dl.lock().unwrap().queue.push(q);
        }
    }
    fn make_item(&self, url: &str, key: &str, clip: Clip, items: Option<Vec<i64>>, lang: Option<String>, check: bool) -> Result<Item, &'static str> {
        let f = i18n::format(key).unwrap_or(&FORMATS[3]); let spot = explore::from_spotify(url);
        if spot && self.word("spotify_client_id").is_empty() { return Err("spot_no_key"); }
        if !spot && check && f.audio && !self.has_ffmpeg() { return Err("no_ffmpeg"); }
        let mut d = self.dl.lock().unwrap(); d.next += 1;
        Ok(Item { id: d.next, url: url.into(), key: (!spot).then_some(f.key), label: if spot { "MP3 (Spotify)".into() } else { self.t(f.key) }, clip, items, lang, status: "pending", everywhere: self.on("plays_everywhere"), ..Default::default() })
    }
    /// Ajoute des liens (doublons ignorés). Rend (nombre ajouté, dernier code d'erreur).
    fn queue_add(&self, urls: &[String], clip: Clip, items: Option<Vec<i64>>, lang: Option<String>) -> (usize, Option<&'static str>) {
        let (mut added, mut error) = (0, None); let key = self.format_key();
        for u in urls {
            match self.make_item(u, &key, clip, items.clone(), lang.clone(), true) {
                Err(e) => error = Some(e),
                Ok(q) => {
                    let mut d = self.dl.lock().unwrap();            // la même vidéo dans un autre format, un autre extrait ou une autre langue n'est pas un doublon
                    if d.queue.iter().any(|o| WAITING.contains(&o.status) && (&o.url, o.key, o.clip, &o.items, &o.lang) == (&q.url, q.key, q.clip, &q.items, &q.lang)) { error = error.or(Some("queue_dup")); } else { d.queue.push(q); added += 1; }
                }
            }
        }
        if added > 0 { self.emit_queue(); }
        (added, error)
    }
    /// Boutons « Télécharger » (start) et « Ajouter à la file ». more : autres extraits, un fichier chacun. items : numéros choisis dans une playlist.
    #[allow(clippy::too_many_arguments)]
    pub fn add(self: &E, url: &str, from: &str, to: &str, start: bool, more: &Value, items: &Value, lang: &Value) -> Value {
        let url = url.trim(); if !utils::is_link(url) { return self.refused("bad_link"); }
        let read = |a: &str, z: &str| -> Result<Clip, ()> { let (a, z) = (info::parse_time(a)?, info::parse_time(z)?); if a.is_none() && z.is_none() { return Ok(None); } let a = a.unwrap_or(0.0); if z.is_some_and(|z| z <= a) { Err(()) } else { Ok(Some((a, z))) } };
        let mut clips: Vec<Clip> = vec![];
        for (a, z) in more.as_array().into_iter().flatten().map(|m| (m[0].as_str().unwrap_or(""), m[1].as_str().unwrap_or(""))).chain([(from, to)]) { match read(a, z) { Ok(c) => if !clips.contains(&c) { clips.push(c) }, Err(_) => return self.refused("clip_invalid") } }
        if clips.iter().any(Option::is_some) && (!explore::source(url).is_empty() || utils::is_playlist(url)) { self.say("log_clip_no", &[]); clips = vec![None]; }
        let length = n(&self.cached(url), "duration"); if length > 0.0 && clips.iter().flatten().any(|c| c.0 >= length) { return self.refused("clip_invalid"); }
        let mut picked: Vec<i64> = items.as_array().into_iter().flatten().filter_map(Value::as_i64).filter(|i| *i > 0).collect(); picked.sort(); picked.dedup(); let picked = (!picked.is_empty()).then_some(picked);
        let (mut added, mut err) = (0, None);
        for c in clips { let (n, e) = self.queue_add(&[url.into()], c, picked.clone(), lang_code(lang)); added += n; err = e.or(err); }
        if added == 0 && !(start && err == Some("queue_dup")) { return self.refused(err.unwrap_or("bad_link")); }
        if start { self.queue_start(); }
        self.fill_titles(vec![url.into()]); json!({"ok": true})
    }
    /// Cherche en arrière-plan le titre des liens ajoutés sans aperçu (quelques-uns seulement).
    pub fn fill_titles(self: &E, urls: Vec<String>) {
        let todo: Vec<String> = urls.into_iter().filter(|u| explore::source(u).is_empty() && s(&self.cached(u), "title").is_empty()).collect(); if todo.is_empty() || todo.len() > 5 { return; }
        self.spawn("titles", move |e| for u in todo { if e.closing.is_set() { return; } if e.fetch_info(&u).is_some() { e.emit_queue(); } });
    }
    /// Retirés sans avoir abouti : leurs morceaux ne resteront pas dans le dossier. Seulement les fichiers créés par eux.
    pub fn sweep(&self, gone: &[Item]) {
        let kept: Vec<String> = self.dl.lock().unwrap().queue.iter().map(|q| q.url.clone()).collect();
        for q in gone.iter().filter(|q| !["done", "running"].contains(&q.status) && !kept.contains(&q.url)) { for p in &q.temp {
            let _ = std::fs::remove_file(p);
            if let Some(w) = p.strip_suffix(".part") {
                let _ = std::fs::remove_file(format!("{w}.ytdl")); let (dir, name) = w.rsplit_once('\\').unwrap_or((".", w)); let start = format!("{name}.part-Frag");
                for f in std::fs::read_dir(dir).into_iter().flatten().flatten() { if f.file_name().to_string_lossy().starts_with(&start) { let _ = std::fs::remove_file(f.path()); } }
            }
        } }
    }
    fn remove(&self, out: impl Fn(&Item) -> bool) -> Value {
        let mut d = self.dl.lock().unwrap(); let (gone, keep) = std::mem::take(&mut d.queue).into_iter().partition(|q| out(q)); d.queue = keep; drop(d); let gone: Vec<Item> = gone; self.sweep(&gone); self.emit_queue(); json!(true)
    }
    pub fn queue_remove(&self, id: i64) -> Value { self.remove(|q| q.id == id && q.status != "running") }
    pub fn queue_clear_finished(&self) -> Value { self.remove(|q| !WAITING.contains(&q.status)) }
    pub fn queue_retry(self: &E, id: i64) -> Value {
        self.item(id, |q| if ["error", "cancelled", "paused"].contains(&q.status) { q.resumed = q.status == "paused"; if !q.resumed { q.tracks.clear(); } q.status = "pending"; q.error = Value::Null; });
        if !self.queue_start() { self.emit_queue(); } json!(true)
    }
    pub fn queue_retry_all(self: &E) -> Value {
        for q in self.dl.lock().unwrap().queue.iter_mut().filter(|q| q.status == "error") { q.status = "pending"; q.error = Value::Null; q.tracks.clear(); }
        self.emit_queue(); self.queue_start(); json!(true)
    }
    pub fn queue_start(self: &E) -> bool {
        let mut d = self.dl.lock().unwrap(); if d.busy || !d.queue.iter().any(|q| q.status == "pending") { return false; }
        d.busy = true; d.stop_queue = false; self.cancel.clear(); d.last_files.clear(); d.result = Value::Null; d.run_done = 0; drop(d);
        self.share_stop(); self.emit_queue(); self.spawn("queue", |e| e.queue_run()); true
    }
    /// Annule l'élément en cours et arrête la file (les suivants restent). En pause, il garde sa place et ce qu'il a déjà reçu.
    pub fn stop(&self, pausing: bool) -> bool {
        let mut d = self.dl.lock().unwrap(); if d.busy { d.pausing = pausing; d.stop_queue = true; self.cancel.set(); drop(d); self.kill_all(); } true
    }
    pub fn pause(&self) -> bool {
        let d = self.dl.lock().unwrap(); let ok = d.queue.iter().any(|q| q.status == "running" && q.clip.is_none()) && d.progress.get("live") != Some(&json!(true)); drop(d); ok && self.stop(true)
    }

    // ── Place sur le disque ─────────────────────────────────────────────────

    /// Err(message) s'il n'y a pas la place. mine : morceaux déjà reçus, qui n'en prendront pas plus.
    pub fn room(&self, folder: &str, need: i64, mine: &BTreeSet<String>) -> Result<(), Fail> {
        let Some(free) = win::free_space(folder) else { return Ok(()) };         // disque réseau muet : on essaie quand même
        let have: i64 = mine.iter().filter_map(|p| std::fs::metadata(p).ok()).map(|m| m.len() as i64).sum(); let need = (need - have).max(0) + ROOM_MIN; let lang = self.lang();
        if free >= need { Ok(()) } else { Err(Fail::Room(self.tf("log_no_room", &[("need", &info::fmt_size(need as f64, &lang)), ("free", &info::fmt_size(free as f64, &lang))]))) }
    }

    // ── Déroulement de la file ──────────────────────────────────────────────

    fn run_item(self: &E, q: &Item) {
        self.host.awake(self.on("keep_awake")); if let Err(f) = self.room(&self.out_folder(), 0, &BTreeSet::new()) { return self.ended(f); }
        self.say(if q.resumed { "log_resume" } else { "log_start" }, &[("url", &q.url)]);
        if explore::from_deezer(&q.url) { self.deezer_run(q) } else if explore::from_spotify(&q.url) { self.spotify_run(q) } else { self.video_run(q) }
    }
    fn queue_run(self: &E) {
        let mut files: Vec<String> = vec![]; let (mut ok, mut bad, mut cancelled, mut paused) = (0, 0, 0, 0);
        loop {
            let mut d = self.dl.lock().unwrap(); let stop = d.stop_queue;
            let Some(q) = d.queue.iter_mut().find(|q| q.status == "pending" && !stop) else { d.busy = false; break };       // sous le verrou : un lien ajouté au même instant relancera bien la file
            q.status = "running"; let q = q.clone(); d.current = Some(q.id); self.cancel.clear(); d.pausing = false; d.last_ok = false; d.last_files.clear(); d.error = Value::Null;
            d.progress = json!({"value": null, "done": 0, "total": 0, "speed": 0, "eta": null, "index": 0, "count": 0, "live": false, "elapsed": 0}).as_object().cloned().unwrap(); drop(d);
            self.progress(json!({})); self.status(&self.t("w_prepare"), "work"); self.emit_queue(); logs::info!("Téléchargement : {} [{}]", q.url, q.label);
            // Un lien qui échoue ne bloque pas la suite de la file
            let e = self.clone(); let r = q.clone();
            if std::panic::catch_unwind(std::panic::AssertUnwindSafe(move || e.run_item(&r))).is_err() { self.fail(&self.tf("log_item_error", &[("url", &q.url), ("msg", "?")]), ""); }
            let mut d = self.dl.lock().unwrap(); let (good, halt, stopped, error, at) = (d.last_ok, d.pausing, self.cancel.is_set(), d.error.clone(), d.progress.get("value").and_then(Value::as_f64));
            files.append(&mut d.last_files); d.run_done += 1; let mut left = vec![]; let no_file = self.t("log_no_file");
            if let Some(q) = d.queue.iter_mut().find(|x| x.id == q.id) {
                if stopped && !good { q.status = if halt { paused += 1; "paused" } else { cancelled += 1; "cancelled" }; q.at = at.filter(|_| halt); }       // « Annuler » juste après la fin : le fichier est bien là
                else if good { ok += 1; q.status = "done"; q.tracks.clear(); left = std::mem::take(&mut q.temp).into_iter().filter(|p| p.ends_with(".part")).collect(); }
                else { bad += 1; q.status = "error"; q.error = if error.is_null() { json!({"text": no_file, "hint": ""}) } else { error }; }
                logs::info!("→ {} : {}", q.url, q.status);
            }
            drop(d); for p in left { let _ = std::fs::remove_file(p); }
        }
        files.retain(|f| Path::new(f).is_file()); self.host.awake(false); let mut d = self.dl.lock().unwrap(); let bytes: u64 = files.iter().filter_map(|f| std::fs::metadata(f).ok()).map(|m| m.len()).sum();
        d.result = json!({"ok": ok, "bad": bad, "cancelled": cancelled, "paused": paused, "files": files.len(), "bytes": bytes, "songs": files.iter().filter(|f| media_edit::is_song(f)).count()});
        d.last_files = files; let off = std::mem::take(&mut d.off) && !d.stop_queue; let busy = d.busy; drop(d); self.show_taskbar(); self.emit_queue();
        if off && !busy { self.off_stop.clear(); self.spawn("off", |e| e.off_wait()); }
    }
    /// Compte à rebours, une fois tout fini. Un nouveau téléchargement l'annule ; une conversion en cours le retarde.
    fn off_wait(&self) {
        while self.conv.lock().unwrap().running { if self.off_stop.wait(1000) { return; } }
        if !self.busy().is_empty() || self.closing.is_set() { return; }
        self.emit("off", json!(OFF_DELAY));
        for _ in 0..OFF_DELAY * 4 { if self.off_stop.wait(250) { return; } if !self.busy().is_empty() || self.closing.is_set() { return self.emit("off", json!(0)); } }
        self.emit("off", json!(0)); self.host.shutdown();
    }

    // ── Import d'une liste, dépôt sur la fenêtre, dossiers ──────────────────

    pub fn import_list(self: &E) -> Value {
        let picked = self.host.pick_files(&self.t("import_dialog"), &[(self.t("text_file"), vec!["txt"]), self.all_files()], false); let Some(f) = picked.first() else { return json!({"ok": false, "code": "none"}) };
        let urls = match links_in(f) { Ok(u) => u, Err(e) => return json!({"ok": false, "code": "file", "text": e.to_string()}) }; let (n, err) = self.queue_add(&urls, None, None, None);
        if n == 0 { return self.refused(err.filter(|e| *e != "queue_dup").unwrap_or("import_empty")); }
        self.say("log_import", &[("name", &utils::file_name(f)), ("n", &n.to_string())]); self.queue_start(); self.fill_titles(urls); json!({"ok": true, "text": self.tf("imported", &[("n", &n.to_string())])})
    }
    /// Liens, fichiers .txt ou fichiers à convertir lâchés sur la fenêtre.
    pub fn drop(self: &E, paths: &[String], text: &str) -> Value {
        let mut urls: Vec<String> = text.split_whitespace().filter(|w| utils::is_http(w)).map(String::from).collect(); let mut media = vec![];
        for p in paths { if Path::new(p).is_dir() || utils::is_media_file(p) && Path::new(p).is_file() { media.push(p.clone()) } else if p.to_lowercase().ends_with(".txt") { urls.extend(links_in(p).unwrap_or_default()); } }
        let mut seen = BTreeSet::new(); urls.retain(|u| seen.insert(u.clone())); let (mut links, mut said) = (0, String::new());
        if !urls.is_empty() {
            let (n, err) = self.queue_add(&urls, None, None, None); links = n;
            said = match n { 0 => self.t(err.unwrap_or("bad_link")), 1 => self.t("queue_added"), n => self.tf("imported", &[("n", &n.to_string())]) };
            if n > 0 { if self.flag("dnd_autostart", true) { self.queue_start(); } self.fill_titles(urls.clone()); }
        }
        let files = if media.is_empty() { 0 } else { self.conv_add(&media) };
        if (!urls.is_empty() || !paths.is_empty()) && links == 0 && files == 0 && said.is_empty() { said = self.t("conv_none"); }
        let r = json!({"links": links, "files": files, "text": said}); self.emit("dropped", r.clone()); r
    }
    pub fn choose_folder(&self, key: &str) -> Value {
        let now = if key == "out_folder" { self.out_folder() } else { self.conv_folder() }; let f = self.host.pick_folder(&now); if !f.is_empty() { self.save(&[(key, json!(f))]); } Self::folder_name(if f.is_empty() { &now } else { &f })
    }
    pub fn set_format(&self, key: &str) -> Value { self.save(&[("format_key", json!(i18n::format(key).map_or(i18n::DEFAULT_FORMAT, |f| f.key)))]); json!(self.format_key()) }
    /// Ouvre le dossier d'arrivée (montre le fichier s'il n'y en a qu'un).
    pub fn open_result(&self) -> Value {
        let d = self.dl.lock().unwrap(); let (files, path) = (d.last_files.clone(), d.last_path.clone()); drop(d);
        win::open(match files.as_slice() { [f] if Path::new(f).is_file() => f, _ if !path.is_empty() => &path, _ => return { win::open(&self.out_folder()); json!(true) } }); json!(true)
    }

    // ── Titre, artiste et pochette des chansons reçues ──────────────────────

    /// Sans numéro : ouvre la fiche. Sa liste ne bouge plus ensuite, même si un autre téléchargement se termine.
    pub fn tags_read(&self, i: Option<u64>) -> Value {
        let mut d = self.dl.lock().unwrap(); if i.is_none() { d.songs = d.last_files.iter().filter(|f| media_edit::is_song(f)).cloned().collect(); } d.cover = None; let songs = d.songs.clone(); drop(d); let i = i.unwrap_or(0) as usize;
        match songs.get(i).ok_or("liste vide".to_string()).and_then(|f| media_edit::read_tags(f)) {
            Ok((t, a, pic)) => json!({"ok": true, "i": i, "files": songs.iter().take(500).map(|f| utils::file_name(split_ext(f).0)).collect::<Vec<_>>(), "title": t, "artist": a, "cover": pic.and_then(|p| media_edit::as_jpeg(&p, 320, 320, 88).ok()).map_or(String::new(), |p| storage::data_uri(&p, "image/jpeg"))}),
            Err(e) => { logs::error!("Lecture des infos : {e}"); self.refused("edit_fail") }
        }
    }
    /// L'image choisie est gardée jusqu'à l'enregistrement.
    pub fn tags_cover(&self) -> Value {
        let picked = self.host.pick_files(&self.t("edit_cover"), &[(self.t("edit_pics"), PICTURES.to_vec())], false); let Some(f) = picked.first() else { return json!({"ok": false, "code": "none"}) };
        let r = std::fs::read(f).map_err(|e| e.to_string()).and_then(|b| media_edit::as_jpeg(&b, 1280, 1280, 88)).and_then(|j| Ok((media_edit::as_jpeg(&j, 320, 320, 88)?, j)));
        match r { Ok((small, j)) => { self.dl.lock().unwrap().cover = Some(j); json!({"ok": true, "cover": storage::data_uri(&small, "image/jpeg")}) } Err(e) => { logs::error!("Image choisie : {e}"); self.refused("edit_fail") } }
    }
    pub fn tags_save(&self, i: usize, title: &str, artist: &str) -> Value {
        let d = self.dl.lock().unwrap(); let (song, cover) = (d.songs.get(i).cloned(), d.cover.clone()); drop(d);
        match song.ok_or("chanson inconnue".to_string()).and_then(|f| media_edit::write_tags(&f, utils::cut(title.trim(), 300), utils::cut(artist.trim(), 300), cover.as_deref())) {
            Ok(_) => { self.dl.lock().unwrap().cover = None; json!({"ok": true, "text": self.t("edit_ok")}) } Err(e) => { logs::error!("Écriture des infos : {e}"); self.refused("edit_fail") }
        }
    }

    // ── Partage vers le téléphone, presse-papier ────────────────────────────

    pub fn share_start(&self) -> Value {
        let files: Vec<String> = self.dl.lock().unwrap().last_files.iter().filter(|f| Path::new(f).is_file()).cloned().collect(); if files.is_empty() { return self.refused("qr_none"); }
        self.share_stop(); match share::Share::start(files) { Ok(x) => { let i = x.info.clone(); *self.share.lock().unwrap() = Some(x); i } Err(e) => json!({"ok": false, "code": "share", "text": e}) }
    }
    pub fn share_stop(&self) -> bool { self.share.lock().unwrap().take(); true }
    pub fn paste(&self) -> String { self.host.clipboard_text().trim().into() }

    /// Un nouveau lien copié, ou envoyé par le navigateur ? Ce qui était copié avant le lancement est ignoré.
    pub fn clip_watch(self: &E) {
        let mut seq = self.host.clipboard_seq(); if self.on("clipboard_watch") { self.dl.lock().unwrap().clip_last = self.paste(); }
        while !self.closing.wait(400) {
            for (url, start) in browser::pick_up() {
                if !start { self.dl.lock().unwrap().clip_last = url.clone(); self.emit("browser", json!(url)); continue; }
                let r = self.add(&url, "", "", true, &Value::Null, &Value::Null, &Value::Null); self.emit("browser_added", if b(&r, "ok") { json!({"ok": true, "text": self.t("browser_got")}) } else { r });
            }
            let new = self.host.clipboard_seq(); if new == seq { continue; } seq = new; if !self.on("clipboard_watch") { continue; }
            let t = self.paste(); let mut d = self.dl.lock().unwrap(); if t == d.clip_last { continue; } d.clip_last = t.clone(); let here = d.queue.iter().any(|q| q.url == t && WAITING.contains(&q.status)); drop(d);
            if utils::is_media_url(&t) && !here { self.emit("clip", json!({"url": t, "site": utils::domain(&t), "had": self.already(&t)})); }
        }
    }
    /// Nouveau morceau de l'élément en cours : à effacer s'il est retiré sans avoir abouti.
    pub fn note_files(&self, id: i64, files: &[String]) { if !files.is_empty() { self.item(id, |q| q.temp.extend(files.iter().cloned())); } }
}
fn links_in(path: &str) -> std::io::Result<Vec<String>> { Ok(String::from_utf8_lossy(&std::fs::read(path)?).lines().map(|l| l.trim().trim_start_matches('\u{feff}').to_string()).filter(|l| utils::is_http(l)).collect()) }
