//! Convertir des fichiers avec ffmpeg.

use crate::engine::{Engine, E};
use crate::i18n::CONV_FORMATS;
use crate::js::*;
use crate::proc::{self, Proc};
use crate::utils::{self, norm, re, split_ext};
use crate::{logs, media_edit, paths};
use std::collections::BTreeSet;
use std::path::Path;
use std::sync::atomic::{AtomicUsize, Ordering::SeqCst};
use std::sync::Arc;

#[derive(Clone)]
struct File { id: i64, path: String, size: u64, status: &'static str, value: f64, error: String }
#[derive(Default)]
pub struct Conv { files: Vec<File>, next: i64, pub running: bool, result: Value, log: Vec<String>, procs: Vec<Arc<Proc>> }

/// Réglages ffmpeg selon le fichier. Une pochette n'est pas une vidéo, et un son extrait d'une vidéo ne doit pas garder l'image.
fn options(about: &str, ext: &str) -> Vec<&'static str> {
    let pics: Vec<&str> = re!(r"Stream #\S+: Video: (.*)").captures_iter(about).map(|m| m.get(1).unwrap().as_str()).collect(); let film = pics.iter().any(|p| !p.contains("(attached pic)"));
    match ext {
        "m4a" if pics.len() == 1 && !film && (pics[0].starts_with("mjpeg") || pics[0].starts_with("png")) => vec!["-map", "0:a:0", "-map", "0:v:0", "-c:v", "copy", "-disposition:v:0", "attached_pic"],
        "m4a" | "ogg" => vec!["-vn"], "mp3" | "flac" | "wav" => vec![], _ if !film => vec!["-vn"], "avi" => vec![],
        // H.264 refuse une largeur ou une hauteur impaire, et beaucoup de lecteurs refusent les couleurs non réduites
        "mp4" => vec!["-vf", "crop=trunc(iw/2)*2:trunc(ih/2)*2", "-pix_fmt", "yuv420p"], _ => vec!["-vf", "crop=trunc(iw/2)*2:trunc(ih/2)*2"],
    }
}
fn seconds(t: &str) -> f64 { t.split(':').fold(0.0, |a, p| a * 60.0 + p.parse::<f64>().unwrap_or(0.0)) }
/// La dernière ligne de ffmpeg qui apprend quelque chose.
fn reason(err: &str) -> String {
    err.lines().map(str::trim).rfind(|l| !l.is_empty() && !re!(r"^[\w.]+=\S*").is_match(l) && !l.starts_with("Conversion failed!") && !l.starts_with("Error opening output file")).map_or(String::new(), |l| re!(r"^\[[^\]]*@ [^\]]*\] ").replace(l, "").into())
}

impl Engine {
    pub fn conv_folder(&self) -> String { let f = self.word("conv_folder"); if f.is_empty() { paths::downloads() } else { f } }
    fn conv_format(&self) -> String { let f = self.word("conv_format"); if CONV_FORMATS.contains(&f.as_str()) { f } else { "MP3".into() } }
    pub fn convert_state(&self) -> Value {
        let c = self.conv.lock().unwrap(); let files: Vec<Value> = c.files.iter().map(|f| json!({"id": f.id, "path": f.path, "name": utils::file_name(&f.path), "size": f.size, "status": f.status, "value": f.value, "error": f.error})).collect();
        json!({"files": files, "running": c.running, "result": c.result, "log": c.log, "format": self.conv_format(), "formats": CONV_FORMATS, "folder": Self::folder_name(&self.conv_folder())})
    }
    fn conv_emit(&self) { let v = self.convert_state(); self.emit("convert", v); }

    /// Ajoute des fichiers ou le contenu d'un dossier. Rend le nombre ajouté.
    pub fn conv_add(&self, paths: &[String]) -> usize {
        let files: Vec<String> = paths.iter().flat_map(|p| if Path::new(p).is_dir() { utils::list_media(Path::new(p)).iter().map(|f| f.to_string_lossy().into_owned()).collect() } else { vec![p.clone()] }).collect();
        let mut c = self.conv.lock().unwrap(); if c.running { return 0; } if !c.result.is_null() { c.files.clear(); c.result = Value::Null; }       // liste précédente déjà convertie : on repart à neuf
        let mut known: BTreeSet<String> = c.files.iter().map(|f| norm(&f.path)).collect(); let mut added = 0;
        for p in files.iter().map(|p| utils::tidy(p)) {
            let Ok(m) = std::fs::metadata(&p) else { continue }; if !m.is_file() || !utils::is_media_file(&p) || !known.insert(norm(&p)) { continue; }
            c.next += 1; added += 1; let id = c.next; c.files.push(File { id, path: p, size: m.len(), status: "pending", value: 0.0, error: String::new() });
        }
        drop(c); self.conv_emit(); added
    }
    fn conv_picked(&self, paths: Vec<String>) -> Value { if paths.is_empty() { return json!({"ok": true, "added": 0}); } match self.conv_add(&paths) { 0 => self.refused("conv_none"), n => json!({"ok": true, "added": n}) } }
    pub fn conv_pick(&self) -> Value { self.conv_picked(self.host.pick_files(&self.t("conv_files"), &[(self.t("conv_types"), utils::MEDIA_EXTS.iter().map(|e| &e[1..]).collect()), self.all_files()], true)) }
    pub fn conv_pick_folder(&self) -> Value { let d = self.host.pick_folder(""); self.conv_picked(if d.is_empty() { vec![] } else { vec![d] }) }
    pub fn conv_remove(&self, id: i64) -> Value { let mut c = self.conv.lock().unwrap(); if !c.running { c.files.retain(|f| f.id != id); } drop(c); self.conv_emit(); json!(true) }
    pub fn conv_clear(&self) -> Value { let mut c = self.conv.lock().unwrap(); if !c.running { c.files.clear(); c.result = Value::Null; } drop(c); self.conv_emit(); json!(true) }
    pub fn conv_set_format(&self, f: &str) -> Value { if CONV_FORMATS.contains(&f) { self.save(&[("conv_format", json!(f))]); } json!(self.conv_format()) }

    /// Chemin d'arrivée : jamais le fichier de départ, jamais deux fois le même, jamais un fichier déjà là.
    fn conv_dest(folder: &str, src: &str, ext: &str, taken: &mut BTreeSet<String>) -> String {
        let name = utils::file_name(split_ext(src).0); let folder = folder.trim_end_matches('\\'); let mut dst = format!("{folder}\\{name}.{ext}");
        if norm(&dst) == norm(src) { dst = format!("{folder}\\{name}_converted.{ext}"); }            // ffmpeg écraserait le fichier pendant qu'il le lit
        let mut n = 2; while taken.contains(&norm(&dst)) || Path::new(&dst).exists() { dst = format!("{folder}\\{name} ({n}).{ext}"); n += 1; }
        taken.insert(norm(&dst)); dst
    }
    pub fn conv_start(self: &E) -> Value {
        let folder = self.conv_folder(); if let Err(e) = std::fs::create_dir_all(&folder) { return json!({"ok": false, "code": "folder", "text": e.to_string()}); }
        let mut c = self.conv.lock().unwrap(); if c.running { return json!({"ok": true}); } if c.files.is_empty() { return self.refused("conv_none"); } if !self.has_ffmpeg() { return self.refused("no_ffmpeg"); }
        c.running = true; c.result = Value::Null; self.conv_cancel.clear(); for f in &mut c.files { f.status = "pending"; f.value = 0.0; f.error.clear(); }
        let ext = self.conv_format().to_lowercase(); let mut taken: BTreeSet<String> = c.files.iter().map(|f| norm(&f.path)).collect();       // un fichier de la liste n'est jamais écrasé par la conversion d'un autre
        let jobs: Vec<(i64, String, String)> = c.files.iter().map(|f| (f.id, f.path.clone(), Self::conv_dest(&folder, &f.path, &ext, &mut taken))).collect(); drop(c);
        self.spawn("convert", move |e| {
            // Le son n'occupe qu'un cœur par fichier : on en fait plusieurs à la fois. Une vidéo les prend déjà tous.
            let cores = std::thread::available_parallelism().map_or(1, |n| n.get()); let many = if ["mp3", "wav", "m4a", "ogg", "flac"].contains(&ext.as_str()) { (cores / 2).clamp(1, 4) } else { 1 }; let next = AtomicUsize::new(0);
            std::thread::scope(|sc| for _ in 0..many { sc.spawn(|| while let Some((id, src, dst)) = jobs.get(next.fetch_add(1, SeqCst)) { e.conv_job(*id, src, dst, &ext); }); });
            let mut c = e.conv.lock().unwrap(); c.result = json!({"ok": c.files.iter().filter(|f| f.status == "done").count(), "n": jobs.len(), "cancelled": e.conv_cancel.is_set()}); c.running = false; c.procs.clear(); drop(c); e.conv_emit();
        });
        self.conv_emit(); json!({"ok": true})
    }
    pub fn conv_stop(&self) -> bool { self.conv_cancel.set(); for p in &self.conv.lock().unwrap().procs { p.kill(); } true }

    fn conv_file(&self, id: i64, f: impl FnOnce(&mut File)) { if let Some(x) = self.conv.lock().unwrap().files.iter_mut().find(|x| x.id == id) { f(x); } self.conv_emit(); }
    fn conv_job(&self, id: i64, src: &str, dst: &str, ext: &str) {
        if self.conv_cancel.is_set() { return self.conv_file(id, |f| f.status = "cancelled"); }
        self.conv_file(id, |f| f.status = "running"); let r = self.conv_one(id, src, dst, ext); let name = utils::file_name(src);
        let line = match &r { _ if self.conv_cancel.is_set() => String::new(), Ok(_) => format!("{name} → {}", utils::file_name(dst)), Err(e) => format!("{name} : {}", self.tf("log_error", &[("msg", e)])) };
        if !line.is_empty() { logs::info!("conversion | {line}"); let mut c = self.conv.lock().unwrap(); c.log.push(line); let n = c.log.len().saturating_sub(200); c.log.drain(..n); }
        if r.is_err() { let _ = std::fs::remove_file(dst); }           // fichier incomplet
        let stopped = self.conv_cancel.is_set(); self.conv_file(id, |f| match r { _ if stopped => f.status = "cancelled", Ok(_) => { f.status = "done"; f.value = 1.0; } Err(e) => { f.status = "error"; f.error = e; } });
    }
    fn conv_one(&self, id: i64, src: &str, dst: &str, ext: &str) -> Result<(), String> {
        let about = media_edit::probe(src); let length = re!(r"Duration: (\d+:\d+:[\d.]+)").captures(&about).map_or(0.0, |m| seconds(&m[1]));
        let p = Proc::spawn(proc::command(paths::ffmpeg()).args(["-nostdin", "-hide_banner", "-nostats", "-progress", "pipe:1", "-i", src]).args(options(&about, ext)).args(["-y", dst]).stdin(std::process::Stdio::null())).map_err(|e| e.to_string())?;
        self.conv.lock().unwrap().procs.push(p.clone()); if self.conv_cancel.is_set() { p.kill(); }
        let (code, err) = p.follow(|l| if let Some(t) = l.trim().strip_prefix("out_time=") { if length > 0.0 && !t.starts_with(['N', '-']) { self.conv_file(id, |f| f.value = (seconds(t) / length).min(1.0)); } });
        self.conv.lock().unwrap().procs.retain(|x| !Arc::ptr_eq(x, &p)); if code == 0 { return Ok(()); }
        Err(match reason(&err) { r if r.is_empty() => self.t("error"), r => r })
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn reglages_selon_le_fichier() {
        let song = "Stream #0:0: Audio: mp3\nStream #0:1: Video: mjpeg, 10x10 (attached pic)"; let film = "Stream #0:0(und): Video: h264, 11x11\nStream #0:1: Audio: aac";
        assert_eq!(options(song, "m4a")[1], "0:a:0"); assert_eq!(options(song, "mp4"), ["-vn"]); assert_eq!(options(film, "m4a"), ["-vn"]); assert_eq!(options(film, "mp4").len(), 4); assert!(options(film, "mp3").is_empty());
    }
    #[test] fn raison_d_un_echec() { assert_eq!(reason("Input #0\n[out#0/mp3 @ 00018] Aucun son\nError opening output file x\nConversion failed!\n"), "Aucun son"); }
    #[test] fn arrivee_sans_ecraser() {
        let mut t: BTreeSet<String> = ["c:\\x\\a.mp3".to_string()].into();
        assert_eq!(Engine::conv_dest("C:\\x", "C:\\x\\a.mp3", "mp3", &mut t), "C:\\x\\a_converted.mp3"); assert_eq!(Engine::conv_dest("C:\\x", "C:\\y\\a.mkv", "mp3", &mut t), "C:\\x\\a (2).mp3"); assert_eq!(Engine::conv_dest("C:\\x", "C:\\y\\a.avi", "mp3", &mut t), "C:\\x\\a (3).mp3");
    }
}
