//! Réglages et aide.

use crate::engine::{Engine, E};
use crate::i18n::{known, THEMES};
use crate::js::*;
use crate::{browser, logs, paths, storage, utils, win};

const COOKIES: &[&str] = &["none", "firefox", "chrome", "edge", "brave", "opera", "vivaldi", "file"];
const SWITCHES: &[(&str, bool)] = &[("clipboard_watch", true), ("playlist_sync", true), ("lyrics", true), ("auto_update", true), ("skip_sponsors", false), ("clip_view", false),
    ("keep_awake", false), ("same_volume", false), ("edit_tags", false), ("keep_chapters", false), ("plays_everywhere", false)];
const MB: i64 = 1_048_576;

impl Engine {
    pub fn on(&self, key: &str) -> bool { self.flag(key, SWITCHES.iter().any(|s| s.0 == key && s.1)) }
    pub fn speed_limit(&self) -> i64 { self.get("speed_limit").as_i64().unwrap_or(0) }
    pub fn parallel(&self) -> usize { self.get("deezer_parallel").as_i64().unwrap_or(3).clamp(1, 10) as usize }
    pub fn sub_mode(&self) -> String { let m = self.word("subtitle_mode"); if ["auto", "all"].contains(&m.as_str()) { m } else { "none".into() } }
    /// Langue des sous-titres : celle de l'app tant qu'aucune autre n'est choisie.
    pub fn sub_lang(&self) -> String { let l = self.word("subtitle_lang"); if known(&l) { l } else { self.lang() } }
    pub fn folder_name(path: &str) -> Value { let p = utils::tidy(path); let n = utils::file_name(&p); json!({"path": p, "name": if n.is_empty() { path } else { &n }}) }

    pub fn settings(&self) -> Value {
        let look = match self.word("appearance").as_str() { "light" => "light", "auto" => "auto", _ => "dark" }; let theme = self.word("theme"); let src = self.word("cookies_source");
        let mut v = json!({
            "lang": self.lang(), "appearance": look, "dark": if look == "auto" { self.host.system_dark() } else { look == "dark" }, "theme": if THEMES.contains(&theme.as_str()) { &theme } else { "blue" },
            "format_key": self.format_key(), "out_folder": Self::folder_name(&self.out_folder()), "subtitle_mode": self.sub_mode(), "subtitle_lang": self.sub_lang(),
            "speed_limit": (self.speed_limit() + MB / 2) / MB, "cookies_source": if src.is_empty() { "none" } else { &src }, "cookies_file": utils::file_name(&self.word("cookies_file")),
            "deezer_parallel": self.parallel(), "cache_kb": storage::cache_kb(), "spotify_id": self.word("spotify_client_id"),
            "spotify_secret_set": !storage::unprotect(&self.word("spotify_client_secret")).is_empty(), "os": "win32",
            "versions": self.versions(), "update": self.update.lock().unwrap().clone()});
        for (k, _) in SWITCHES { v[*k] = json!(self.on(k)); }
        v
    }
    /// Change un réglage simple. Une valeur hors liste est refusée.
    pub fn set_option(&self, key: &str, value: &Value) -> Value {
        let (w, n) = (value.as_str().unwrap_or(""), value.as_i64().unwrap_or(0));
        let v = match key {
            k if SWITCHES.iter().any(|s| s.0 == k) => json!(value.as_bool().unwrap_or(false)),
            "appearance" if ["light", "dark", "auto"].contains(&w) => value.clone(),
            "theme" if THEMES.contains(&w) => value.clone(),
            "lang" if known(w) => { *self.lang.write().unwrap() = w.into(); value.clone() }
            "subtitle_mode" if ["none", "auto", "all"].contains(&w) => value.clone(),
            "subtitle_lang" if known(w) => value.clone(),
            "speed_limit" => json!(n.clamp(0, 20) * MB), "deezer_parallel" => json!(n.clamp(1, 10)),
            "cookies_source" if COOKIES.contains(&w) => value.clone(),
            _ => { logs::warning!("Réglage refusé : {key}={value}"); return self.settings(); }
        };
        self.save(&[(key, v)]); self.settings()
    }
    pub fn all_files(&self) -> (String, Vec<&'static str>) { (self.t("all_files"), vec!["*"]) }
    pub fn cookies_choose(&self) -> Value {
        if let Some(f) = self.host.pick_files(&self.t("ck_choose"), &[("cookies.txt".into(), vec!["txt"]), self.all_files()], false).first() { self.save(&[("cookies_file", json!(f)), ("cookies_source", json!("file"))]); }
        self.settings()
    }
    /// Prépare l'extension et ouvre le dossier à faire glisser dans le navigateur.
    pub fn extension_install(&self) -> Value {
        match browser::install() {
            Ok(f) => { self.save(&[("extension", json!(true))]); win::open(&f); json!({"ok": true}) }
            Err(e) => { logs::error!("Extension pour navigateur : {e}"); json!({"ok": false, "code": "extension", "text": e}) }
        }
    }
    /// Sans secret : garde celui déjà enregistré.
    pub fn spotify_save(&self, id: &str, secret: Option<&str>) -> Value {
        self.save(&[("spotify_client_id", json!(id.trim()))]);
        if let Some(x) = secret { self.save(&[("spotify_client_secret", json!(storage::protect(x.trim())))]); }
        self.settings()
    }
    pub fn cache_clear(&self) -> Value {
        let _ = std::fs::remove_dir_all(paths::thumbs()); let _ = std::fs::remove_file(paths::cache("info.json"));
        let mut i = self.infos.lock().unwrap(); i.cache.clear(); i.small.clear(); drop(i); self.settings()
    }
    pub fn shortcut(&self) -> Value { let ok = win::shortcut(); json!({"ok": ok, "text": self.t(if ok { "h_shortcut_ok" } else { "h_shortcut_no" })}) }
    pub fn report_copy(self: &E) -> Value {
        let v = self.versions();
        self.host.set_clipboard(&logs::report(&[format!("{} {} (Rust)", crate::NAME, crate::VERSION), format!("yt-dlp : {} ({})", s(&v, "engine"), if b(&v, "engine_updated") { "mis à jour" } else { "intégré" }),
            format!("Système : {}", win::system()), format!("ffmpeg : {}", self.has_ffmpeg()), format!("cookies : {}", self.word("cookies_source"))]));
        json!({"ok": true, "text": self.t("h_copied")})
    }
}
