//! Liens Spotify : c'est spotdl.exe qui télécharge.

use crate::downloads::Item;
use crate::engine::{Engine, E};
use crate::js::*;
use crate::utils::{self, list_media, re};
use crate::{http, logs, media_edit, paths, proc, storage};
use std::collections::BTreeSet;
use std::path::{Path, PathBuf};
use std::process::Stdio;
use std::time::{Duration, Instant, SystemTime};

const TRIES: usize = 5;

fn remove(p: &Path) { for wait in [100, 400, 0] { if std::fs::remove_file(p).is_ok() || !p.exists() { return; } std::thread::sleep(Duration::from_millis(wait)); } }       // Windows met un instant à lâcher le fichier d'un programme arrêté
fn bytes(m: &regex::Captures) -> f64 { m[1].parse::<f64>().unwrap_or(0.0) * match &m[2] { "k" | "K" => 1024.0, "M" => 1_048_576.0, _ => 1_073_741_824.0 } }

impl Engine {
    /// Nom d'une playlist ou d'un album, pour le sous-dossier.
    fn spotify_name(&self, url: &str, id: &str, secret: &str) -> Option<String> {
        let m = re!(r"spotify\.com/(?:intl-[a-z]+/)?(playlist|album)/([A-Za-z0-9]+)").captures(url)?; if id.is_empty() || secret.is_empty() { return None; }
        let t = http::post_form("https://accounts.spotify.com/api/token", &[("Authorization", &format!("Basic {}", storage::b64(format!("{id}:{secret}").as_bytes())))], "grant_type=client_credentials").ok()?;
        let v = http::json(&format!("https://api.spotify.com/v1/{}s/{}", &m[1], &m[2]), &[("Authorization", &format!("Bearer {}", s(&t, "access_token")))], 8).ok()?; Some(s(&v, "name").into())
    }
    /// Après un arrêt : les titres coupés en route partent, sinon la reprise les croirait déjà téléchargés.
    fn spotify_tidy(folder: &Path, before: &BTreeSet<PathBuf>, start: SystemTime) {
        for f in list_media(folder).difference(before) { let n = f.to_string_lossy(); if n.to_lowercase().ends_with(".mp3") && utils::file_name(&n).contains(" - ") && media_edit::unfinished(&n) { remove(f); } }
        let home = PathBuf::from(std::env::var("USERPROFILE").unwrap_or_default());          // là où spotDL reçoit le son avant de le convertir
        for d in [home.join(".spotdl\\temp"), home.join(".config\\spotdl\\temp")] { for f in std::fs::read_dir(d).into_iter().flatten().flatten() {
            let p = f.path(); let n = p.to_string_lossy().into_owned(); if (utils::is_media_file(&n) || n.ends_with(".part")) && f.metadata().and_then(|m| m.modified()).is_ok_and(|t| t >= start) { remove(&p); }
        } }
    }

    pub fn spotify_run(self: &E, q: &Item) {
        self.status(&self.t("w_spotify"), "work"); let (id, secret) = (self.word("spotify_client_id"), storage::unprotect(&self.word("spotify_client_secret")));
        let mut folder = self.out_folder().trim_end_matches('\\').to_string(); let name = utils::safe_name(&self.spotify_name(&q.url, &id, &secret).unwrap_or_default(), 80);
        if !name.is_empty() { folder = format!("{folder}\\{name}"); if let Err(e) = std::fs::create_dir_all(&folder) { return self.fail(&e.to_string(), ""); } self.say("log_folder", &[("name", &name)]); }
        let dir = Path::new(&folder); let (before, start) = (list_media(dir), SystemTime::now());
        let (mut titles, mut refused, mut present, mut code): (Vec<String>, usize, bool, i32) = (vec![], 0, false, 1); let mut found = 0;
        // YouTube refuse au hasard certaines visites (erreur 403) : relancé, spotDL en fait une neuve et saute les titres déjà là
        for attempt in 1..=TRIES {
            let mut c = proc::command(paths::tool("spotdl.exe"));
            c.args(["download", &q.url, "--output", &format!("{folder}\\{{artist}} - {{title}}.{{output-ext}}"), "--format", "mp3", "--ffmpeg"]).arg(paths::ffmpeg()).env("COLUMNS", "1000").env("PYTHONIOENCODING", "utf-8").stdin(Stdio::null());       // sinon spotDL coupe ses lignes à 80 lettres
            if !id.is_empty() && !secret.is_empty() { c.args(["--client-id", &id, "--client-secret", &secret]); }
            let Ok(p) = self.launch(&mut c) else { return self.fail(&self.t("sp_missing_tool"), "") };
            refused = 0; let (mut last, mut at) = (0.0, Instant::now());
            let mut line = |l: &str| {
                let l = l.trim(); if l.is_empty() { return; } if l.starts_with("AudioProviderError") { refused += 1; } present |= l.starts_with("Skipping");
                if !re!(r"^\s*\d+%\|").is_match(l) {
                    self.log(l); if let Some(m) = re!(r"^Found (\d+) songs?").captures(l) { found = m[1].parse().unwrap_or(0); }
                    if let Some(m) = re!(r#"Downloaded "(.+?)""#).captures(l) {
                        titles.push(m[1].into()); self.status(&m[1], "work"); let got = titles.len();
                        self.progress(json!({"value": if found > 1 { json!((got as f64 / found as f64).min(1.0)) } else { Value::Null }, "index": got, "count": if found > 1 { found } else { 0 }}));
                    }
                }
                if let Some(m) = re!(r"(\d+(?:\.\d+)?)([kKMG])B/s").captures(l) { self.progress(json!({"speed": bytes(&m)})); }
                else if let Some(m) = re!(r"(\d+(?:\.\d+)?)([kKMG])B/").captures(l) { let (b, dt) = (bytes(&m), at.elapsed().as_secs_f64()); if dt > 0.5 { if b > last { self.progress(json!({"speed": (b - last) / dt})); } last = b; at = Instant::now(); } }
            };
            let (x, err) = p.follow(&mut line); if !self.cancel.is_set() { err.lines().for_each(&mut line); } code = x;
            if self.cancel.is_set() || refused == 0 || attempt == TRIES { break; }
            logs::info!("spotDL : {refused} titre(s) refusé(s), nouvel essai {}/{TRIES}", attempt + 1); if self.cancel.wait(1000) { break; }
        }
        if self.cancel.is_set() { Self::spotify_tidy(dir, &before, start); return self.say_stopped(); }
        let files: Vec<String> = list_media(dir).difference(&before).map(|p| p.to_string_lossy().into_owned()).collect();
        if code != 0 { return self.fail(&self.t("sp_failed"), ""); }
        if files.is_empty() && titles.is_empty() { return if refused == 0 && present { self.up_to_date(&folder) } else { self.fail(&self.t("sp_failed"), "") }; }        // spotDL se dit content même quand rien n'est arrivé
        if self.on("same_volume") { self.status(&self.t("w_level"), "work"); for f in &files { if self.cancel.is_set() { break; } if let Err(e) = media_edit::level_mp3(f) { logs::error!("Réglage du volume : {e}"); } } }
        self.say("log_saved", &[("folder", &folder)]); self.status(&self.t("st_done"), "ok"); self.progress(json!({"value": 1.0})); self.finish_ok(&folder, files); self.host.notify(crate::NAME, &self.t("notif_done"));
        if titles.is_empty() { titles.push(if name.is_empty() { utils::cut(q.url.trim_end_matches('/').rsplit('/').next().unwrap_or("?"), 60).into() } else { name }); }
        for t in &titles { self.history_add(t, &q.url, "MP3 (Spotify)", &folder, Value::Null); } self.history_save();
    }
}
