//! Deezer : seules les informations publiques des pistes sont lues (titres, artistes, pochettes), le son vient de YouTube Music.

use crate::engine::E;
use crate::js::*;
use crate::utils::{self, re};
use crate::{http, logs};
use std::time::Duration;
use unicode_normalization::{char::is_combining_mark, UnicodeNormalization};

const UA: (&str, &str) = ("User-Agent", "MediaGrabber/2.0");

#[derive(Clone, Default)]
pub struct Track { pub artist: String, pub title: String, pub cover: String, pub duration: f64, pub isrc: String }

/// None si Deezer ne répond pas. Une coupure d'un instant au milieu d'une longue playlist en ferait perdre la fin : on insiste un peu.
fn api(path: &str) -> Option<Value> {
    for wait in [1, 3, 0] {
        if let Ok(d) = http::json(&format!("https://api.deezer.com/{path}"), &[UA], 10) { if d["error"]["code"] != 4 { return Some(d); } }       // 4 : trop de demandes à la fois
        std::thread::sleep(Duration::from_secs(wait));
    }
    None
}
fn id(url: &str, kind: &str) -> Option<String> { regex::Regex::new(&format!(r"deezer\.com/(?:[a-z]{{2}}(?:-[a-z]{{2}})?/)?{kind}/(\d+)")).unwrap().captures(url).map(|m| m[1].into()) }
fn cover(album: &Value) -> String { first(album, &["cover_xl", "cover_big"]).into() }
fn track(t: &Value, cover: String) -> Track { Track { artist: s(&t["artist"], "name").into(), title: s(t, "title").into(), cover, duration: n(t, "duration"), isrc: s(t, "isrc").into() } }

/// Toutes les pages d'une liste. Err : Deezer s'est arrêté en route, il en manquerait.
fn pages(path: &str, mut on: impl FnMut(usize, usize)) -> Result<Vec<Value>, String> {
    let (mut items, mut total): (Vec<Value>, _) = (vec![], None);
    loop {
        let Some(d) = api(&format!("{path}?limit=100&index={}", items.len().div_ceil(100) * 100)) else { return if items.is_empty() { Ok(items) } else { Err("Deezer ne répond plus".into()) } };
        if list(&d, "data").is_empty() { return Ok(items); }
        let t = *total.get_or_insert(n(&d, "total") as usize);
        items.extend(list(&d, "data").to_vec()); on(items.len(), t);
        if s(&d, "next").is_empty() || t > 0 && items.len() >= t { return Ok(items); }
    }
}
/// (pistes, nom de la playlist ou de l'album).
pub fn fetch(url: &str, on: impl FnMut(usize, usize)) -> Result<(Vec<Track>, String), String> {
    if url.contains("/track/") {
        let d = id(url, "track").and_then(|i| api(&format!("track/{i}"))).filter(|d| d.get("title").is_some());
        return Ok((d.iter().map(|d| track(d, cover(&d["album"]))).collect(), String::new()));
    }
    if url.contains("/album/") {
        let Some(i) = id(url, "album") else { return Ok(Default::default()) }; let a = api(&format!("album/{i}")).unwrap_or_default();
        return Ok((pages(&format!("album/{i}/tracks"), |_, _| {})?.iter().map(|t| track(t, cover(&a))).collect(), s(&a, "title").into()));
    }
    if url.contains("/playlist/") {
        let Some(i) = id(url, "playlist") else { return Ok(Default::default()) }; let p = api(&format!("playlist/{i}")).unwrap_or_default();
        return Ok((pages(&format!("playlist/{i}/tracks"), on)?.iter().map(|t| track(t, cover(&t["album"]))).collect(), s(&p, "title").into()));
    }
    Ok(Default::default())
}

pub fn is_short(url: &str) -> bool { url.contains("link.deezer.com") || url.contains("deezer.page.link") }
pub fn resolve(url: &str) -> Option<String> {
    ["Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
     "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"].iter().find_map(|ua|
        http::resolve(url, &[("User-Agent", ua), ("Accept", "text/html,application/xhtml+xml"), ("Accept-Language", "fr-FR,fr;q=0.9,en;q=0.8"), ("Referer", "https://www.deezer.com/")])
            .filter(|u| u.contains("deezer.com/") && !is_short(u)))
}

// ── Recherche sur YouTube Music ─────────────────────────────────────────────

/// Sans accents, ponctuation ni majuscules, pour comparer deux noms.
pub fn plain(t: &str) -> String {
    let t: String = t.nfkd().filter(|c| !is_combining_mark(*c)).collect::<String>().to_lowercase().replace('ß', "ss");
    re!(r"[\W_]+").replace_all(&t, " ").trim().to_string()
}
pub fn same_title(a: &str, b: &str) -> bool {
    let short = |x: &str| { let p = plain(&re!(r"\(.*?\)|\[.*?\]").replace_all(x, " ")); if p.is_empty() { plain(x) } else { p } };      // sans « (feat. …) »
    !plain(a).is_empty() && (plain(a) == plain(b) || short(a) == short(b))
}
/// Dans le titre trouvé mais pas dans celui demandé : ce n'est pas le même enregistrement.
fn altered(t: &str) -> std::collections::HashSet<String> {
    re!(r"\b(remix|x|instrumental|karaoke|cover|live|acoustic|slowed|sped|reverb|nightcore|8d|mashup|bootleg|reaction|tutorial|english version)\b").find_iter(&plain(t)).map(|m| m.as_str().into()).collect()
}
fn is_clip(t: &str) -> bool { re!(r"(?i)\b(official\s*video|music\s*video|clip\s*officiel|vevo|live\s+at|concert|visualizer|lyric\s*video|short\s*film)\b").is_match(t) }

/// Parmi les résultats de YouTube : sans les clips, à 30 s près, la chaîne de l'artiste avant les copies et les remix.
fn best<'a>(found: &'a [Value], t: &Track) -> Option<(&'a Value, &'static str)> {
    let found: Vec<&Value> = found.iter().filter(|x| !first(x, &["url", "webpage_url"]).is_empty() && !is_clip(s(x, "title"))).collect();
    let gap = |x: &Value| (n(x, "duration") - t.duration).abs(); let who = plain(&t.artist).replace(' ', ""); let asked = altered(&format!("{} {}", t.artist, t.title));
    let near = found.iter().filter(|x| t.duration > 0.0 && n(x, "duration") > 0.0 && gap(x) <= 30.0).min_by_key(|x| {
        let own = !who.is_empty() && plain(first(x, &["channel", "uploader"])).replace(' ', "").contains(&who);
        (altered(s(x, "title")).difference(&asked).next().is_some(), !own, gap(x) > 5.0)          // à égalité, l'ordre de YouTube
    });
    near.map(|x| (*x, "YT-audio")).or_else(|| found.first().map(|x| (*x, "YT-fallback")))
}

/// Le code international du morceau (ISRC) d'abord : la version officielle. Quand YouTube Music ne connaît pas le code, il répond
/// n'importe quoi : on vérifie donc le titre. Sinon, une recherche. Err : YouTube ne répond pas.
pub fn find(e: &E, t: &Track) -> Result<Option<(String, &'static str)>, String> {
    if !t.isrc.is_empty() {
        match e.ytdlp_json(&["--flat-playlist", "--playlist-items", "1-3", &format!("https://music.youtube.com/search?q={}#songs", utils::quote(&t.isrc, "", false))]) {
            Ok(r) => if let Some(x) = list(&r, "entries").iter().find(|x| !s(x, "id").is_empty() && same_title(s(x, "title"), &t.title)) { return Ok(Some((format!("https://www.youtube.com/watch?v={}", s(x, "id")), "ISRC"))); },
            Err(x) => logs::info!("Recherche par code impossible ({}) : {x}", t.isrc),
        }
    }
    let term = if t.artist.is_empty() { t.title.clone() } else { format!("{} {}", t.artist, t.title) };
    let r = e.ytdlp_json(&["--flat-playlist", &format!("ytsearch10:{term} official audio")])?;
    Ok(best(list(&r, "entries"), t).map(|(x, how)| (first(x, &["url", "webpage_url"]).to_string(), how)))
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn bon_enregistrement() {
        let t = Track { artist: "Daft Punk".into(), title: "One More Time".into(), duration: 320.0, ..Default::default() };
        let v = |u: &str, title: &str, ch: &str, d: i64| json!({"url": u, "title": title, "channel": ch, "duration": d});
        let l = [v("clip", "One More Time (Official Video)", "Daft Punk", 320), v("remix", "One More Time (Remix)", "Daft Punk", 320), v("copie", "One More Time", "Musique", 320), v("bon", "One More Time", "Daft Punk - Topic", 321), v("long", "One More Time", "Daft Punk", 600)];
        assert_eq!(s(best(&l, &t).unwrap().0, "url"), "bon");
        let r = best(&l[4..], &t).unwrap(); assert_eq!((s(r.0, "url"), r.1), ("long", "YT-fallback")); assert!(best(&l[..1], &t).is_none());
    }
}
