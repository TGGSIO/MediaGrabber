//! Historique : recherche, filtres, résumé, export, suppression.

use crate::engine::Engine;
use crate::js::*;
use crate::utils::{self, norm, re};
use crate::{i18n, paths, storage, win};
use chrono::{Duration, Local, NaiveDate, NaiveDateTime};
use std::collections::HashMap;

const MAX: usize = 5000;
pub const EVERYWHERE: &str = "|partout";        // fichier pris avec « Compatible partout »

pub fn parse_date(t: &str) -> Option<NaiveDateTime> {
    NaiveDateTime::parse_from_str(t, "%d/%m/%Y %H:%M").or_else(|_| NaiveDateTime::parse_from_str(t, "%Y-%m-%dT%H:%M:%S")).ok()
        .or_else(|| NaiveDate::parse_from_str(t, "%Y-%m-%d").ok()?.and_hms_opt(0, 0, 0))
}
pub fn kind(e: &Value) -> &'static str {
    let f = s(e, "format").to_lowercase(); let has = |l: &[&str]| l.iter().any(|x| f.contains(x));
    if has(&["mp4", "mkv", "avi", "webm"]) { "video" } else if has(&["mp3", "wav", "m4a", "ogg", "flac", "spot"]) { "audio" } else { "" }
}
pub fn source(e: &Value) -> &'static str {
    let t = format!("{} {}", s(e, "url"), s(e, "format")).to_lowercase();
    if t.contains("spotify") || t.contains("spotdl") { "spotify" } else if t.contains("deezer") { "deezer" } else if t.contains("youtu") { "youtube" } else { "other" }
}
fn real_url(u: &str) -> String { u.strip_prefix("deezer/").map_or(u.into(), |i| format!("https://www.deezer.com/track/{i}")) }
fn key(e: &Value) -> Value { json!([e.get("date"), e.get("url"), e.get("title"), e.get("format")]) }

impl Engine {
    /// files : {nom du fichier: vidéo}, pour reconnaître plus tard ce qui est déjà là.
    pub fn history_add(&self, title: &str, url: &str, format: &str, folder: &str, files: Value) {
        let mut e = json!({"title": title, "url": url, "format": format, "folder": folder, "date": utils::now_str()});
        if files.is_object() { e["files"] = files; }
        let mut h = self.history.lock().unwrap(); h.insert(0, e); h.truncate(MAX);
    }
    pub fn history_save(&self) { let h = self.history.lock().unwrap(); storage::save(&paths::config("history.json"), &json!(*h)); drop(h); self.emit("history", Value::Null); }

    /// Ce fichier est-il déjà cette vidéo, dans ce format ? Sinon il est à une autre, ou à l'utilisateur : ne pas y toucher.
    pub fn same_file(&self, path: &str, vid: &str, format: &str) -> bool {
        let (folder, name) = path.rsplit_once('\\').unwrap_or(("", path)); let folder = norm(folder); let k = i18n::format_key(format);
        self.history.lock().unwrap().iter().filter(|e| norm(s(e, "folder")) == folder).find_map(|e| {
            let v = e["files"].get(name)?; Some(v == vid && (s(e, "format") == format || k.is_some() && i18n::format_key(s(e, "format")) == k))
        }).unwrap_or(false)
    }
    /// Dernier téléchargement de ce lien, ou rien. Une playlist a déjà sa synchro.
    pub fn already(&self, url: &str) -> Value {
        if url.is_empty() || utils::is_playlist(url) { return Value::Null; }
        let k = utils::cache_key(url); let h = self.history.lock().unwrap();
        let Some(e) = h.iter().find(|e| s(e, "url") == url || utils::cache_key(s(e, "url")) == k) else { return Value::Null }; let f = s(e, "folder");
        json!({"date": utils::cut(s(e, "date"), 10), "format": i18n::format_display(s(e, "format"), &self.lang()), "folder": if std::path::Path::new(f).is_dir() { f } else { "" }})
    }

    /// Une page d'historique, la plus récente d'abord.
    pub fn history_page(&self, search: &str, want: &str, from: &str, offset: usize, limit: usize) -> Value {
        let search = search.to_lowercase(); let words: Vec<&str> = search.split_whitespace().collect(); let lang = self.lang(); let h = self.history.lock().unwrap();
        let found: Vec<&Value> = h.iter().filter(|e| e.is_object() && (want.is_empty() || kind(e) == want) && (from.is_empty() || source(e) == from) && (words.is_empty() || {
            let t = format!("{} {} {}", s(e, "title"), s(e, "format"), s(e, "url")).to_lowercase(); words.iter().all(|w| t.contains(w)) })).collect();
        let mut there: HashMap<&str, bool> = HashMap::new();
        let page: Vec<Value> = found.iter().skip(offset).take(limit).map(|e| {
            let d = parse_date(s(e, "date")); let f = s(e, "folder"); let ok = *there.entry(f).or_insert_with(|| std::path::Path::new(f).is_dir()); let url = real_url(s(e, "url"));
            let at = |f: &str| d.map_or(String::new(), |d| d.format(f).to_string());
            json!({"key": key(e), "title": if s(e, "title").is_empty() { "?" } else { s(e, "title") }, "site": utils::domain(&url), "url": url, "format": i18n::format_display(s(e, "format"), &lang), "kind": kind(e),
                "day": at("%Y-%m-%d"), "time": at("%H:%M"), "folder": if ok { f } else { "" }, "folder_name": utils::file_name(f)})
        }).collect();
        let since = Local::now().naive_local() - Duration::days(7); let week = h.iter().filter(|e| parse_date(s(e, "date")).is_some_and(|d| d >= since)).count();
        let mut sites: Vec<(String, usize)> = vec![];
        for e in h.iter() { let d = utils::domain(s(e, "url")); if d != "?" { match sites.iter_mut().find(|x| x.0 == d) { Some(x) => x.1 += 1, None => sites.push((d, 1)) } } }
        let top = sites.iter().rev().max_by_key(|x| x.1).map_or("", |x| &x.0);
        json!({"entries": page, "found": found.len(), "total": h.len(), "week": week, "top": top})
    }
    pub fn history_delete(&self, k: &Value) -> Value {
        let mut h = self.history.lock().unwrap(); if let Some(i) = h.iter().position(|e| key(e) == *k) { h.remove(i); }
        storage::save(&paths::config("history.json"), &json!(*h)); json!(true)
    }
    pub fn history_clear(&self) -> Value { self.history.lock().unwrap().clear(); self.history_save(); json!(true) }
    /// Seulement un dossier présent dans l'historique : la page ne peut pas ouvrir n'importe quoi.
    pub fn history_open(&self, folder: &str) -> bool {
        let ok = self.history.lock().unwrap().iter().any(|e| s(e, "folder") == folder) && std::path::Path::new(folder).is_dir(); if ok { win::open(folder); } ok
    }
    pub fn history_export(&self) -> Value {
        let mut path = self.host.save_file("mediagrabber_history.csv", &[("CSV".into(), vec!["csv"]), (self.t("text_file"), vec!["txt"])]);
        if path.is_empty() { return json!({"ok": false, "code": "none"}); }
        if !re!(r"\.\w{2,4}$").is_match(&path) { path += ".csv"; }
        let esc = |t: &str| format!("\"{}{}\"", if t.starts_with(['=', '+', '-', '@']) { "'" } else { "" }, t.replace('"', "\"\""));       // Excel exécuterait un titre commençant par =
        let mut out = format!("\u{feff}{}\n", self.t("csv_header"));
        for e in self.history.lock().unwrap().iter() { out += &["date", "title", "format", "folder", "url"].map(|k| esc(s(e, k))).join(";"); out.push('\n'); }
        match std::fs::write(&path, out) { Ok(_) => json!({"ok": true, "text": self.t("hist_exported")}), Err(e) => json!({"ok": false, "code": "file", "text": e.to_string()}) }
    }
}
