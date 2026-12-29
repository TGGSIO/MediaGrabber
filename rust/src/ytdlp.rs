//! yt-dlp, lancé comme programme à part : lecture d'un lien et réception d'un fichier. Et sa mise à jour, sans refaire l'application.

use crate::engine::{Engine, E};
use crate::js::*;
use crate::utils::{self, cache_key, re};
use crate::{http, logs, paths, proc, storage};
use std::collections::HashMap;
use std::path::PathBuf;
use std::process::{Command, Stdio};

/// Pourquoi un téléchargement s'arrête.
#[derive(Debug, Clone, PartialEq)]
pub enum Fail { Cancel, Room(String), Msg(String) }
impl From<String> for Fail { fn from(m: String) -> Self { Fail::Msg(m) } }

/// Où en est la réception d'un fichier.
#[derive(Default, Debug)]
pub struct Step { pub done: f64, pub total: f64, pub speed: f64, pub finished: bool, pub files: Vec<String>, pub post: String }

pub struct Ask<'a> { pub url: &'a str, pub info: Option<&'a Value>, pub select: &'a str, pub base: &'a str, pub video: bool }

/// La dernière erreur écrite par yt-dlp.
pub fn last_error(err: &str) -> String {
    err.lines().rev().find(|l| l.starts_with("ERROR:")).or_else(|| err.lines().rev().find(|l| !l.trim().is_empty())).unwrap_or("yt-dlp").trim().to_string()
}
/// En-têtes et cookies qu'un site attend de ffmpeg.
pub fn net_args(f: &Value) -> Vec<String> {
    let mut out = vec![];
    if let Some(h) = f.get("http_headers").and_then(Value::as_object).filter(|h| !h.is_empty()) { out.extend(["-headers".into(), h.iter().map(|(k, v)| format!("{k}: {}\r\n", v.as_str().unwrap_or(""))).collect()]); }
    let (mut all, mut cur): (Vec<String>, String) = (vec![], String::new());        // « a=1; Domain=.x; Path=/; b=2; Domain=.x »
    for p in s(f, "cookies").split("; ").filter(|p| !p.is_empty()) {
        let k = p.split('=').next().unwrap_or("").to_lowercase();
        if ["domain", "path", "secure", "expires", "version", "httponly", "max-age", "samesite", "comment"].contains(&k.as_str()) { if ["domain", "path"].contains(&k.as_str()) { cur += &format!("; {}", p.to_lowercase()); } }
        else { if !cur.is_empty() { all.push(std::mem::take(&mut cur)); } cur = p.into(); }
    }
    if !cur.is_empty() { all.push(cur); out.extend(["-cookies".into(), all.iter().map(|c| format!("{c};\r\n")).collect()]); }
    out
}

impl Engine {
    fn cookie_args(&self) -> Vec<String> {
        match self.word("cookies_source").as_str() {
            "file" => { let f = self.word("cookies_file"); if std::path::Path::new(&f).is_file() { vec!["--cookies".into(), f] } else { vec![] } }
            b @ ("firefox" | "chrome" | "edge" | "brave" | "opera" | "vivaldi") => vec!["--cookies-from-browser".into(), b.into()],
            _ => vec![],
        }
    }
    pub fn ytdlp_cmd(&self) -> Command {
        let mut c = proc::command(self.engine().0); let tools = paths::TOOLS.to_string_lossy().into_owned();
        c.args(["--ignore-config", "--no-plugin-dirs", "--no-warnings", "--color", "never", "--encoding", "utf-8", "--js-runtimes"]).arg(format!("deno:{tools}\\deno.exe")).args(["--ffmpeg-location", &tools]).args(self.cookie_args()).stdin(Stdio::null());
        c
    }
    /// Lit un lien. `dl` : pour le téléchargement en cours, donc arrêté par « Annuler ».
    pub fn json_from(&self, args: &[&str], dl: bool) -> Result<Value, String> {
        let mut c = self.ytdlp_cmd(); c.args(["-J"]).args(args);
        let p = if dl { self.launch(&mut c)? } else { proc::Proc::spawn(&mut c).map_err(|e| e.to_string())? };
        let (_, out, err) = p.output();
        serde_json::from_slice::<Value>(&out).ok().filter(|v| v.is_object()).ok_or_else(|| last_error(&err))
    }
    pub fn ytdlp_json(&self, args: &[&str]) -> Result<Value, String> { self.json_from(args, true) }

    /// Reçoit une vidéo ou un son sous le nom `base`. Rend le fichier et ses infos. YouTube refuse au hasard certaines visites (erreur 403) :
    /// une visite neuve passe, et ce qui est déjà reçu est gardé.
    pub fn fetch(&self, a: &Ask, on: &mut dyn FnMut(&Step) -> Result<(), Fail>) -> Result<(String, Value), Fail> {
        let saved = a.info.map(|i| { let f = paths::cache(&format!("lien_{}_{:?}.json", std::process::id(), std::thread::current().id()).replace(['(', ')'], "")); storage::save(&f, i); f });
        let mut r = Err(Fail::Cancel);
        for n in 0..=5 {
            if self.cancel.is_set() { r = Err(Fail::Cancel); break; }
            r = self.fetch_once(a, saved.as_ref().filter(|_| n == 0), on);
            match &r {
                Err(Fail::Msg(m)) if n < 5 && (n == 0 && saved.is_some() || m.contains("403") && a.url.contains("youtu")) => logs::info!("Refus sur {}, nouvel essai {}/5 : {m}", a.url, n + 1),
                _ => break,
            }
            if self.cancel.wait(if n == 0 && saved.is_some() { 0 } else { 1000 }) { r = Err(Fail::Cancel); break; }
        }
        if let Some(f) = saved { let _ = std::fs::remove_file(f); }
        r
    }
    fn fetch_once(&self, a: &Ask, saved: Option<&PathBuf>, on: &mut dyn FnMut(&Step) -> Result<(), Fail>) -> Result<(String, Value), Fail> {
        let mut c = self.ytdlp_cmd();
        c.args(["-f", a.select, "-o", &format!("{}.%(ext)s", a.base.replace('%', "%%")), "--no-playlist", "--newline", "--progress", "--progress-delta", "0.25", "--print", "after_move:MGINF %(.{id,extractor_key,webpage_url,title,track,track_number,artist,artists,creator,uploader,album,album_artist,genre,categories,upload_date,description,duration,chapters,thumbnail})j",
            "--print", "after_move:MGFIN %(filepath)s", "--progress-template",
            "download:MGDL %(progress.status)s|%(progress.downloaded_bytes)s|%(progress.total_bytes)s|%(progress.total_bytes_estimate)s|%(progress.speed)s|%(info.format_id)s|%(info.filesize,info.filesize_approx)s|%(progress.tmpfilename)s|%(progress.filename)s",
            "--progress-template", "postprocess:MGPP %(progress.status)s|%(progress.postprocessor)s"]);
        if a.video { c.args(["--merge-output-format", "mp4"]); }
        let limit = self.speed_limit(); if limit > 0 { c.args(["-r", &limit.to_string()]); } else { c.args(["-N", "4"]); }
        match saved { Some(f) => c.arg("--load-info-json").arg(f), None => c.args(["--", a.url]) };
        let p = self.launch(&mut c)?; let (mut file, mut inf, mut stopped) = (String::new(), Value::Null, None); let mut parts: HashMap<String, f64> = HashMap::new();
        let (_, err) = p.follow(|l| {
            if stopped.is_some() { return; }
            let mut st = Step::default();
            if let Some(f) = l.strip_prefix("MGFIN ") { file = f.into(); return; }
            else if let Some(x) = l.strip_prefix("MGINF ") { inf = serde_json::from_str(x).unwrap_or_default(); return; }
            else if let Some(x) = l.strip_prefix("MGPP ") { let (a, b) = x.split_once('|').unwrap_or((x, "")); if a != "started" { return; } st.post = b.into(); }
            else if let Some(x) = l.strip_prefix("MGDL ") {
                let v: Vec<&str> = x.splitn(9, '|').collect(); if v.len() < 9 { return; } let num = |i: usize| v[i].parse::<f64>().unwrap_or(0.0);
                parts.insert(v[5].into(), num(1).max(if v[0] == "finished" { num(2) } else { 0.0 })); st.done = parts.values().sum();
                let own = [num(2), num(3), num(6)].into_iter().find(|x| *x > 0.0).unwrap_or(0.0); st.total = if own > 0.0 { st.done - parts[v[5]] + own } else { 0.0 };
                st.speed = num(4); st.finished = v[0] == "finished"; st.files = v[7..].iter().filter(|f| !["NA", "None", "", "-"].contains(f)).map(|f| f.to_string()).collect();
            } else { return; }
            if let Err(f) = if self.cancel.is_set() { Err(Fail::Cancel) } else { on(&st) } { stopped = Some(f); p.kill(); }
        });
        if let Some(f) = stopped { return Err(f); }
        if self.cancel.is_set() { return Err(Fail::Cancel); }
        if !file.is_empty() && std::path::Path::new(&file).is_file() { return Ok((file, inf)); }
        Err(Fail::Msg(last_error(&err)))
    }

    // ── Version et mise à jour ──────────────────────────────────────────────

    /// (programme, version) : celui téléchargé s'il est plus récent que celui fourni.
    pub fn engine(&self) -> (PathBuf, String) {
        if let Some(e) = self.ytdlp.read().unwrap().clone() { return e; }
        let own = paths::tool("yt-dlp"); let mine = std::fs::read_to_string(own.join("version.txt")).unwrap_or_default().trim().to_string();
        let st = storage::load(&paths::config("ytdlp/state.json")); let exe = paths::config("ytdlp").join(s(&st, "version")).join("yt-dlp.exe");
        let e = if numbers(s(&st, "version")) > numbers(&mine) && exe.is_file() { (exe, s(&st, "version").to_string()) } else { (own.join("yt-dlp.exe"), mine) };
        *self.ytdlp.write().unwrap() = Some(e.clone()); e
    }
    pub fn versions(&self) -> Value { let e = self.engine(); json!({"app": crate::VERSION, "engine": if e.1.is_empty() { "?" } else { &e.1 }, "engine_updated": e.0.starts_with(&*paths::CONFIG_DIR)}) }

    fn set_update(&self, text: String, kind: &str) { let v = json!({"text": text, "kind": kind, "offer": null}); *self.update.lock().unwrap() = v.clone(); self.emit("update", v); }
    pub fn check_updates(self: &E, manual: bool) -> bool {
        if self.checking.is_set() { return false; }
        self.checking.set(); if manual { self.set_update(self.t("u_checking"), "work"); }
        self.spawn("update-check", move |e| {
            let last = e.get("last_update_check").as_f64().unwrap_or(0.0);          // deux fois par jour suffisent
            let r = if manual || (utils::unix() - last).abs() > 43200.0 { let r = e.update_ytdlp(); if r.is_ok() { e.save(&[("last_update_check", json!(utils::unix()))]); } r } else { Ok(None) };
            e.checking.clear();
            match r {
                Ok(Some(v)) => { let t = e.tf("u_engine_ready", &[("v", &v)]); e.log(&t); e.set_update(t, "ok"); }
                Ok(None) => e.set_update(e.t("u_ok"), "ok"),
                Err(x) => { logs::warning!("Mise à jour yt-dlp impossible : {x}"); e.set_update(utils::cut(&e.tf("u_failed", &[("msg", &format!("yt-dlp : {x}"))]), 200).into(), "error"); }
            }
        });
        true
    }
    /// Prend la dernière version si elle est plus récente, vérifie son empreinte, et ne s'en sert que si elle démarre.
    fn update_ytdlp(&self) -> Result<Option<String>, String> {
        let ua = [("User-Agent", "MediaGrabber-Updater")]; let e = |x: std::io::Error| x.to_string();
        let rel = http::json("https://api.github.com/repos/yt-dlp/yt-dlp/releases/latest", &ua, 15)?; let tag = s(&rel, "tag_name");
        let st = storage::load(&paths::config("ytdlp/state.json"));
        if numbers(tag) <= numbers(&self.engine().1) || s(&st, "bad") == tag || !re!(r"^[\d.]+$").is_match(tag) { return Ok(None); }
        let link = |name: &str| list(&rel, "assets").iter().find(|a| s(a, "name") == name).map(|a| s(a, "browser_download_url").to_string()).ok_or("version de yt-dlp incomplète");
        let sums = String::from_utf8_lossy(&http::get(&link("SHA2-256SUMS")?, &ua, 15)?).into_owned();
        let want = re!(r"(?m)^([0-9a-f]{64})\s+\*?yt-dlp_win\.zip\s*$").captures(&sums).ok_or("empreinte SHA-256 introuvable")?[1].to_string();
        let dir = paths::config("ytdlp"); std::fs::create_dir_all(&dir).map_err(e)?; let (zip, new) = (dir.join("yt-dlp.zip.part"), dir.join(tag));
        let got = http::save(&link("yt-dlp_win.zip")?, &zip);
        if got.as_ref().ok() != Some(&want) { let _ = std::fs::remove_file(&zip); return Err(got.err().unwrap_or("fichier yt-dlp abîmé (empreinte différente)".into())); }
        let _ = std::fs::remove_dir_all(&new);
        let r = std::fs::File::open(&zip).map_err(e).and_then(|f| zip::ZipArchive::new(f).and_then(|mut z| z.extract(&new)).map_err(|x| x.to_string())); let _ = std::fs::remove_file(&zip); r?;
        let exe = new.join("yt-dlp.exe");
        if !proc::run(proc::command(&exe).arg("--version")).is_ok_and(|r| r.0 == 0 && String::from_utf8_lossy(&r.1).trim() == tag) {
            let _ = std::fs::remove_dir_all(&new); storage::save(&dir.join("state.json"), &json!({"version": s(&st, "version"), "bad": tag})); return Err(format!("yt-dlp {tag} ne démarre pas"));
        }
        storage::save(&dir.join("state.json"), &json!({"version": tag})); *self.ytdlp.write().unwrap() = Some((exe, tag.into())); logs::info!("yt-dlp {tag} installé");
        for d in std::fs::read_dir(&dir).into_iter().flatten().flatten() { if d.path().is_dir() && d.path() != new { let _ = std::fs::remove_dir_all(d.path()); } }       // un dossier encore utilisé refuse : il partira la prochaine fois
        Ok(Some(tag.into()))
    }
}
pub fn numbers(v: &str) -> Vec<u64> { v.split(|c: char| !c.is_ascii_digit()).filter_map(|x| x.parse().ok()).collect() }

/// Même lien, même contenu ?
pub fn video_id(info: &Value, everywhere: bool) -> String { format!("{}|{}{}", cache_key(s(info, "webpage_url")), s(info, "id"), if everywhere { crate::history::EVERYWHERE } else { "" }) }

#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn versions_comparees() { assert!(numbers("2026.12.12") > numbers("2026.9.30")); assert!(numbers("") < numbers("1")); }
    #[test] fn derniere_erreur() { assert_eq!(last_error("bla\nERROR: [x] un\nTraceback\n"), "ERROR: [x] un"); assert_eq!(last_error("a\nb\n\n"), "b"); }
    #[test] fn cookies_pour_ffmpeg() {
        let a = net_args(&json!({"http_headers": {"User-Agent": "X"}, "cookies": "a=1; Domain=.site.fr; Path=/; Secure; Expires=1; b=2; Domain=.site.fr; Path=/"}));
        assert_eq!(a, ["-headers", "User-Agent: X\r\n", "-cookies", "a=1; domain=.site.fr; path=/;\r\nb=2; domain=.site.fr; path=/;\r\n"]);
        assert!(net_args(&json!({})).is_empty());
    }
}
