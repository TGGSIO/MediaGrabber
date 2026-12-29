//! Liens Deezer : chaque piste est retrouvée et téléchargée depuis YouTube Music, plusieurs à la fois.

use crate::deezer::{self as dz, Track};
use crate::downloads::Item;
use crate::engine::{Engine, E};
use crate::history::EVERYWHERE;
use crate::i18n::Format;
use crate::js::*;
use crate::utils::{self, norm, split_ext};
use crate::ytdlp::{Ask, Fail};
use crate::{info, logs, lyrics, media_edit, video};
use std::collections::{BTreeSet, HashMap};
use std::path::Path;
use std::sync::atomic::{AtomicUsize, Ordering::SeqCst};
use std::sync::Mutex;
use std::time::Instant;

struct State { ok: usize, already: usize, done: usize, skipped: Vec<String>, produced: Vec<String>, started: BTreeSet<String>, speeds: HashMap<usize, f64>, error: String, no_room: String, saved: Instant, shown: Instant }
struct Job<'a> { q: &'a Item, f: &'static Format, folder: String, everywhere: bool, total: usize, st: Mutex<State> }

impl Engine {
    pub fn deezer_run(self: &E, q: &Item) {
        let f = q.format(); let mut url = q.url.clone();
        if dz::is_short(&url) {
            self.say("dz_resolve", &[]); let Some(u) = dz::resolve(&url) else { return self.fail(&self.t("dz_resolve_fail"), "") };
            url = u; self.say("dz_resolved", &[("url", &url)]);
        }
        self.status(&self.t("w_deezer"), "work");
        let (tracks, name) = dz::fetch(&url, |done, total| self.say("dz_page", &[("done", &done.to_string()), ("total", &total.to_string())])).unwrap_or_else(|e| { logs::warning!("{e} : {url}"); Default::default() });
        if self.cancel.is_set() { return self.say_stopped(); }
        if tracks.is_empty() { return self.fail(&self.t("dz_none"), ""); }
        let total = tracks.len(); self.say("dz_tracks", &[("n", &total.to_string())]);
        let mut folder = self.out_folder().trim_end_matches('\\').to_string(); let name = utils::safe_name(&name, 80);
        if total > 1 && !name.is_empty() {
            folder = format!("{folder}\\{name}"); if let Err(e) = std::fs::create_dir_all(&folder) { return self.fail(&e.to_string(), ""); } self.say("log_folder", &[("name", &name)]);
        }
        let past = Instant::now();
        let j = Job { q, f, folder, everywhere: q.everywhere && !f.audio, total, st: Mutex::new(State { ok: 0, already: 0, done: 0, skipped: vec![], produced: vec![], started: BTreeSet::new(), speeds: HashMap::new(), error: String::new(), no_room: String::new(), saved: past, shown: past }) };
        let many = self.parallel(); self.say("dz_parallel", &[("n", &many.to_string())]); let next = AtomicUsize::new(0);
        std::thread::scope(|sc| for _ in 0..many.min(total) { sc.spawn(|| while !self.cancel.is_set() { let i = next.fetch_add(1, SeqCst); let Some(t) = tracks.get(i) else { break }; self.track(&j, i, t); }); });

        let st = j.st.into_inner().unwrap(); if self.cancel.is_set() { self.say_stopped(); return self.history_save(); }
        self.progress(json!({"value": 1.0, "speed": 0})); if st.already > 0 { self.say("log_already", &[("n", &st.already.to_string())]); }
        if st.already > 0 && st.ok == 0 && st.skipped.is_empty() { return self.up_to_date(&j.folder); }         // tout était déjà là : ce n'est pas un échec
        let (ok, total) = (st.ok.to_string(), total.to_string()); self.say("dz_final", &[("ok", &ok), ("total", &total)]);
        if !st.skipped.is_empty() {
            let (file, n) = (self.t("missing_file"), st.skipped.len().to_string());
            let text = format!("{}\n\n{}", self.tf("missing_header", &[("n", &n), ("total", &total)]), st.skipped.iter().map(|x| format!("- {x}\n")).collect::<String>());
            if std::fs::write(format!("{}\\{file}", j.folder), text).is_ok() { self.say("dz_missing", &[("n", &n), ("file", &file)]); }
        }
        if st.ok == 0 { if st.no_room.is_empty() { self.fail(&self.t("log_no_file"), &self.hint(&st.error)); } else { self.fail(&st.no_room, ""); } return self.history_save(); }
        self.status(&self.t("st_done"), "ok"); self.finish_ok(&j.folder, st.produced); self.history_save(); self.host.notify(crate::NAME, &format!("{} ({ok}/{total})", self.t("notif_done")));
    }

    fn track(self: &E, j: &Job, i: usize, t: &Track) {
        let name = if t.artist.is_empty() { t.title.clone() } else { format!("{} - {}", t.artist, t.title) }; let file = utils::safe_name(&name, 150); let base = format!("{}\\{file}", j.folder);
        {
            let mut st = j.st.lock().unwrap(); if !st.no_room.is_empty() { st.skipped.push(name); return; } st.done += 1; let d = st.done; drop(st);
            self.status(&name, "work"); self.progress(json!({"index": d, "count": j.total}));
        }
        let there = |e: &&str| Path::new(&format!("{base}.{e}")).is_file(); let exts: &[&str] = if j.f.audio { &[j.f.ext] } else { &["mp4", "mkv", "webm"] };
        let synced = (self.on("playlist_sync") || j.q.resumed) && exts.iter().any(|e| there(&e));
        let twice = !synced && !j.st.lock().unwrap().started.insert(norm(&file));          // deux fois dans la liste : deux téléchargements écriraient le même fichier
        if synced || twice { j.st.lock().unwrap().already += 1; }
        else {
            match self.from_youtube(j, i, t, &name, &base) {
                Ok(true) => {}
                Ok(false) => j.st.lock().unwrap().skipped.push(name),
                Err(_) if self.cancel.is_set() => return, Err(Fail::Cancel) => return,
                Err(Fail::Room(x)) => { let mut st = j.st.lock().unwrap(); st.skipped.push(name); if st.no_room.is_empty() { st.no_room = x.clone(); drop(st); self.log(&x); } }
                Err(Fail::Msg(m)) => { { let mut st = j.st.lock().unwrap(); st.skipped.push(name.clone()); st.error = m.clone(); } self.say("log_skip", &[("msg", &format!("{name}, {}", utils::cut(m.lines().last().unwrap_or("?"), 80)))]); }
            }
        }
        let done = { let mut st = j.st.lock().unwrap(); st.speeds.remove(&i); st.ok + st.already + st.skipped.len() }; self.progress(json!({"value": (done as f64 / j.total as f64).min(1.0)}));
    }

    /// Recherche la piste sur YouTube Music, puis la télécharge. Faux si elle est introuvable.
    fn from_youtube(self: &E, j: &Job, i: usize, t: &Track, name: &str, base: &str) -> Result<bool, Fail> {
        self.say("dz_search", &[("name", name)]);
        let Some((url, how)) = dz::find(self, t)? else { self.say("dz_notfound", &[("name", name)]); return Ok(false) };
        logs::info!("Deezer : {name} -> [{how}] {url}");
        self.room(&j.folder, if j.f.audio { (t.duration * 60_000.0) as i64 } else { 0 }, &BTreeSet::new())?;
        let id = url.rsplit(['=', '/']).next().unwrap_or("x"); let mut checked = false;
        // Nom provisoire : ce qui est effacé après la conversion ne doit jamais être un fichier déjà là
        let (file, mut v) = self.fetch(&Ask { url: &url, info: None, select: &info::format_for(j.f, j.everywhere), base: &format!("{base} [{}]", utils::cut(id, 20)), video: !j.f.audio }, &mut |x| {
            self.note_files(j.q.id, &x.files); if x.total > 0.0 && !checked { checked = true; self.room(&j.folder, x.total as i64 * 2, &BTreeSet::new())?; }
            let mut st = j.st.lock().unwrap(); st.speeds.insert(i, if x.finished { 0.0 } else { x.speed }); if st.shown.elapsed().as_millis() < 250 { return Ok(()); }
            st.shown = Instant::now(); let sum: f64 = st.speeds.values().sum(); drop(st); self.progress(json!({"speed": sum})); Ok(())
        })?;
        let mark = format!("{url}{}", if j.everywhere { EVERYWHERE } else { "" }); let ext = if j.f.audio { j.f.ext.to_string() } else { split_ext(&file).1.trim_start_matches('.').to_string() };
        let mut path = format!("{base}.{ext}"); let mut n = 2;        // jamais par-dessus un fichier qui n'est pas ce morceau
        while Path::new(&path).exists() && !self.same_file(&path, &mark, &j.q.label) { path = format!("{base} ({n}).{ext}"); n += 1; }
        if j.f.audio {
            if v.is_object() { v["track"] = json!(t.title); v["artist"] = json!(t.artist); }
            self.to_audio(&file, &path, j.f, &v, &[], &[])?; let _ = std::fs::remove_file(&file);
            if j.f.ext == "mp3" { if let Some(Err(e)) = video::cover(&t.cover).map(|c| media_edit::put_cover(&path, &c)) { self.say("dz_cover_no", &[("msg", &e)]); } }
            if self.on("lyrics") { self.say(if lyrics::add(&path, &t.artist, &t.title, "", t.duration) { "log_lyrics_ok" } else { "log_lyrics_none" }, &[]); }
        } else {
            if ext == "mp4" { if let Some(Err(e)) = video::cover(s(&v, "thumbnail")).map(|c| media_edit::put_cover(&file, &c)) { logs::info!("Miniature non ajoutée : {e}"); } }
            std::fs::rename(&file, &path).map_err(|e| e.to_string())?;
        }
        self.history_add(name, &url, &j.q.label, &j.folder, json!({utils::file_name(&path): mark}));
        let mut st = j.st.lock().unwrap(); st.ok += 1; st.produced.push(path); let save = st.saved.elapsed().as_secs() >= 10; if save { st.saved = Instant::now(); } drop(st);
        if save { self.history_save(); } self.say("dz_ok", &[("name", name)]); Ok(true)
    }
}
