//! Paroles via LRCLIB (gratuit, sans clé) : un fichier .lrc à côté de la chanson, et dans le MP3 lui-même.

use crate::js::*;
use crate::{http, logs, media_edit, utils};
use std::io::Write;

fn get(path: &str, params: &[(&str, &str)]) -> Value { http::json(&format!("https://lrclib.net/api/{path}?{}", utils::query(params)), &[("User-Agent", "MediaGrabber (https://github.com)")], 10).unwrap_or_default() }

/// (paroles synchronisées, paroles simples), vides si rien n'est trouvé.
fn fetch(artist: &str, title: &str, album: &str, duration: f64) -> (String, String) {
    let d = if duration >= 1.0 { (duration as i64).to_string() } else { String::new() };
    let got = |h: &Value| !first(h, &["syncedLyrics", "plainLyrics"]).is_empty();
    let mut hit = get("get", &[("artist_name", artist), ("track_name", title), ("album_name", album), ("duration", &d)]);
    if !got(&hit) {            // recherche plus souple : album et durée diffèrent d'une plateforme à l'autre
        let all = get("search", &[("artist_name", artist), ("track_name", title)]); let all = all.as_array().cloned().unwrap_or_default();
        let near: Vec<Value> = all.iter().filter(|r| duration == 0.0 || n(r, "duration") == 0.0 || (n(r, "duration") - duration).abs() <= 5.0).cloned().collect();
        let pool = if near.is_empty() { all } else { near };
        hit = ["syncedLyrics", "plainLyrics"].iter().find_map(|k| pool.iter().find(|r| !s(r, k).is_empty())).cloned().unwrap_or_default();
    }
    (s(&hit, "syncedLyrics").into(), s(&hit, "plainLyrics").into())
}

/// Vrai si des paroles ont été trouvées.
pub fn add(path: &str, artist: &str, title: &str, album: &str, duration: f64) -> bool {
    if artist.is_empty() || title.is_empty() { return false; }
    let (synced, plain) = fetch(artist, title, album, duration);
    if synced.is_empty() && plain.is_empty() { return false; }
    if !synced.is_empty() {        // jamais par-dessus un fichier de l'utilisateur
        if let Ok(mut f) = std::fs::OpenOptions::new().write(true).create_new(true).open(format!("{}.lrc", utils::split_ext(path).0)) { let _ = f.write_all(synced.as_bytes()); }
    }
    if path.to_lowercase().ends_with(".mp3") {
        let text = if plain.is_empty() { synced.lines().map(|l| l.split_once(']').map_or(l, |x| x.1).trim()).collect::<Vec<_>>().join("\n") } else { plain };
        if let Err(e) = media_edit::put_lyrics(path, &text) { logs::warning!("Paroles non intégrées dans {path} : {e}"); }
    }
    true
}
