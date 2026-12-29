//! Petites fonctions sans lien avec l'interface.

use std::path::{Path, PathBuf};

macro_rules! re { ($r:expr) => {{ static R: std::sync::LazyLock<regex::Regex> = std::sync::LazyLock::new(|| regex::Regex::new($r).unwrap()); &*R }} }
pub(crate) use re;

pub fn now_str() -> String { chrono::Local::now().format("%d/%m/%Y %H:%M").to_string() }
pub fn unix() -> f64 { std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map_or(0.0, |d| d.as_secs_f64()) }

// ── Adresses ────────────────────────────────────────────────────────────────

#[derive(Default)]
struct Url { scheme: String, host: String, path: String, params: String, query: String }

/// Découpe une adresse comme le fait Python. None : illisible.
fn split(url: &str) -> Option<Url> {
    let url: String = url.trim_matches(|c: char| c <= ' ').chars().filter(|c| !matches!(c, '\t' | '\r' | '\n')).collect();
    let mut u = Url::default(); let mut rest = url.as_str();
    if let Some(m) = re!(r"^([A-Za-z][A-Za-z0-9+.-]*):").captures(rest) { u.scheme = m[1].to_lowercase(); rest = &rest[m[0].len()..]; }
    if let Some(r) = rest.strip_prefix("//") {
        let end = r.find(['/', '?', '#']).unwrap_or(r.len());
        u.host = r[..end].to_string(); rest = &r[end..];
        if u.host.contains('[') != u.host.contains(']') { return None; }
    }
    rest = rest.split('#').next().unwrap_or("");
    if let Some((p, q)) = rest.split_once('?') { rest = p; u.query = q.to_string(); }
    let last = rest.rfind('/').unwrap_or(0);
    match rest[last..].find(';').filter(|_| matches!(u.scheme.as_str(), "" | "http" | "https" | "ftp")) {
        Some(i) => { u.path = rest[..last + i].to_string(); u.params = rest[last + i + 1..].to_string(); }
        None => u.path = rest.to_string(),
    }
    Some(u)
}

pub fn unquote(s: &str, plus: bool) -> String {
    let (b, mut out, mut i) = (s.as_bytes(), Vec::with_capacity(s.len()), 0);
    while i < b.len() {
        match b[i] {
            b'%' if i + 2 < b.len() => {
                match u8::from_str_radix(s.get(i + 1..i + 3).unwrap_or("x"), 16) { Ok(v) => { out.push(v); i += 3; } Err(_) => { out.push(b'%'); i += 1; } }
            }
            b'+' if plus => { out.push(b' '); i += 1; }
            c => { out.push(c); i += 1; }
        }
    }
    String::from_utf8_lossy(&out).into_owned()
}
/// `safe` : caractères laissés tels quels en plus des lettres et des chiffres. Espace → « + » si `plus`.
pub fn quote(s: &str, safe: &str, plus: bool) -> String {
    let mut out = String::with_capacity(s.len());
    for c in s.bytes() {
        if c.is_ascii_alphanumeric() || b"_.-~".contains(&c) || safe.as_bytes().contains(&c) { out.push(c as char) }
        else if c == b' ' && plus { out.push('+') } else { out.push_str(&format!("%{c:02X}")) }
    }
    out
}
fn pairs(q: &str) -> Vec<(String, String)> {
    q.split('&').filter_map(|p| p.split_once('=')).filter(|(_, v)| !v.is_empty()).map(|(k, v)| (unquote(k, true), unquote(v, true))).collect()
}
pub fn query(params: &[(&str, &str)]) -> String {
    params.iter().filter(|p| !p.1.is_empty()).map(|(k, v)| format!("{}={}", quote(k, "", true), quote(v, "", true))).collect::<Vec<_>>().join("&")
}

const DOMAINS: &[(&str, &str)] = &[("youtube", "YouTube"), ("youtu", "YouTube"), ("spotify", "Spotify"), ("soundcloud", "SoundCloud"), ("deezer", "Deezer"), ("tiktok", "TikTok"),
    ("twitch", "Twitch"), ("vimeo", "Vimeo"), ("dailymotion", "Dailymotion"), ("twitter", "Twitter"), ("instagram", "Instagram"), ("facebook", "Facebook"),
    ("bilibili", "Bilibili"), ("nico", "NicoNico")];

pub fn domain(url: &str) -> String {
    let Some(u) = split(url) else { return "?".into() };
    let host = u.host.to_lowercase(); let host = host.strip_prefix("www.").unwrap_or(&host);
    if host.is_empty() { return "?".into(); }
    let mut parts: Vec<&str> = host.split('.').collect();
    if let Some(d) = parts.iter().find_map(|p| DOMAINS.iter().find(|d| d.0 == *p)) { return d.1.into(); }
    let n = parts.len();
    if n > 2 && parts[n - 1].chars().count() == 2 && ["co", "com", "org", "net", "gov", "ac", "or", "ne"].contains(&parts[n - 2]) { parts.pop(); }     // bbc.co.uk : « Bbc », pas « Co »
    if parts.len() < 2 { return host.into(); }
    let p = parts[parts.len() - 2]; let mut c = p.chars();
    c.next().map_or(String::new(), |f| f.to_uppercase().collect::<String>() + c.as_str())
}

const MEDIA_HOSTS: &[&str] = &["youtube.com", "youtu.be", "music.youtube.com", "spotify.com", "deezer.com", "deezer.page.link", "tiktok.com", "twitch.tv", "soundcloud.com",
    "vimeo.com", "dailymotion.com", "instagram.com", "twitter.com", "x.com", "facebook.com", "fb.watch", "bilibili.com", "reddit.com"];

/// Vrai pour un lien unique vers un site média connu (surveillance du presse-papier).
pub fn is_media_url(text: &str) -> bool {
    let t = text.trim();
    if !is_http(t) || t.contains(char::is_whitespace) || t.chars().count() > 500 { return false; }
    let Some(u) = split(t) else { return false };
    let host = u.host.to_lowercase(); let host = host.split(':').next().unwrap_or("");
    MEDIA_HOSTS.iter().any(|h| host == *h || host.ends_with(&format!(".{h}")))
}
pub fn is_http(t: &str) -> bool { t.starts_with("http://") || t.starts_with("https://") }
/// Un lien entier, sans espace.
pub fn is_link(t: &str) -> bool { re!(r"^https?://\S+$").is_match(t) }
pub fn is_playlist(url: &str) -> bool { let u = url.to_lowercase(); u.contains("/playlist") || u.contains("/browse/") }
#[cfg(test)]
pub fn clean_url(url: &str) -> &str {
    if url.chars().count() <= 2000 && re!("^https?://[^\\s\"<>\\\\^`{|}\\x00-\\x1f]+$").is_match(url) { url } else { "" }
}

/// Clé stable d'un lien : les liens de partage YouTube ont un « ?si=… » différent à chaque fois pour le même contenu.
pub fn cache_key(url: &str) -> String {
    let u = url.trim();
    let Some(p) = split(u) else { return format!("v3|{u}") };
    let host = p.host.to_lowercase(); let q = pairs(&p.query);
    if host.contains("youtu") {
        if let Some((_, l)) = q.iter().find(|(k, _)| k == "list").filter(|_| p.path.contains("/playlist")) { return format!("v3|ytpl:{l}"); }
        if let Some(m) = re!(r"(?:v=|youtu\.be/|/shorts/|/live/|/embed/)([A-Za-z0-9_-]{11})").captures(u) { return format!("v3|yt:{}", &m[1]); }
    }
    // « t » est un moment de la vidéo sur ces sites, mais le numéro de la page sur d'autres
    let moment = re!(r"(^|\.)(youtube|youtu|twitch|vimeo|dailymotion)\.").is_match(&host);
    let kept: Vec<String> = q.iter().filter(|(k, _)| !["si", "feature", "pp", "fbclid", "igshid"].contains(&k.as_str()) && !(moment && k == "t") && !k.starts_with("utm_"))
        .map(|(k, v)| format!("{}={}", quote(k, "", true), quote(v, "", true))).collect();
    let mut out = String::from("v3|");
    if !p.scheme.is_empty() { out += &p.scheme; out += ":"; }
    if !p.host.is_empty() { out += "//"; out += &p.host; }
    out += &p.path;
    if !p.params.is_empty() { out += ";"; out += &p.params; }
    if !kept.is_empty() { out += "?"; out += &kept.join("&"); }
    out
}

// ── Noms de fichiers ────────────────────────────────────────────────────────

pub fn cut(s: &str, n: usize) -> &str { s.char_indices().nth(n).map_or(s, |(i, _)| &s[..i]) }

/// Nom de dossier ou de chanson accepté par Windows.
pub fn safe_name(s: &str, max: usize) -> String {
    let s: String = s.chars().map(|c| if r#"/:*?"<>|\"#.contains(c) { '_' } else if c < ' ' || c == '\x7f' { ' ' } else { c }).collect();
    let s = cut(s.trim(), max).trim_end_matches(['.', ' ']).to_string();      // après la coupe : elle peut laisser un point ou une espace à la fin
    if re!(r"(?i)^(con|prn|aux|nul|com\d|lpt\d)(\..*)?$").is_match(&s) { format!("_{s}") } else { s }
}

/// Le titre d'une vidéo en nom de fichier : exactement la règle de yt-dlp, pour reconnaître les fichiers des deux versions.
pub fn title_name(title: &str) -> String {
    let t = re!(r"[0-9]+(?::[0-9]+)+").replace_all(title, |m: &regex::Captures| m[0].replace(':', "_"));
    let mut r = String::new();
    for c in t.chars() {
        match c {
            '\n' => if !r.ends_with("\0 ") { r.push_str("\0 ") },
            '/' => r.push('\u{29F8}'), '\\' => r.push('\u{29F9}'),
            '"' | '*' | ':' | '<' | '>' | '?' | '|' => r.push(char::from_u32(c as u32 + 0xfee0).unwrap()),
            c if (c as u32) < 32 || c as u32 == 127 => {}
            c => r.push(c),
        }
    }
    let r = re!(r"^\x00.(?:\x00.|[ _-])*").replace(&r, "").into_owned(); let r = re!(r"(?:\x00.|[ _-])*\x00.$").replace(&r, "").replace('\0', "");
    cut(if r.is_empty() { "_" } else { &r }, 110).to_string()
}

pub const MEDIA_EXTS: &[&str] = &[".mp4", ".mkv", ".webm", ".avi", ".mov", ".mp3", ".m4a", ".wav", ".flac", ".ogg", ".opus"];
pub fn is_media_file(p: &str) -> bool { let p = p.to_lowercase(); MEDIA_EXTS.iter().any(|e| p.ends_with(e)) }

pub fn list_media(folder: &Path) -> std::collections::BTreeSet<PathBuf> {
    std::fs::read_dir(folder).into_iter().flatten().flatten().map(|e| e.path()).filter(|p| is_media_file(&p.to_string_lossy())).collect()
}
/// Pour comparer deux chemins Windows : ni majuscules, ni sens des barres.
pub fn norm(p: &str) -> String { p.replace('/', "\\").trim_end_matches('\\').to_lowercase() }
/// Chemin écrit à la façon de Windows.
pub fn tidy(p: &str) -> String { let t = p.replace('/', "\\"); if t.len() > 3 { t.trim_end_matches('\\').to_string() } else { t } }
pub fn file_name(p: &str) -> String { p.rsplit(['\\', '/']).next().unwrap_or(p).to_string() }
/// (« C:\a\titre », « .mp4 »)
pub fn split_ext(p: &str) -> (&str, &str) {
    let start = p.rfind(['\\', '/']).map_or(0, |i| i + 1); let name = &p[start..];
    match name.rfind('.').filter(|i| !name[..*i].chars().all(|c| c == '.')) { Some(i) => p.split_at(start + i), None => (p, "") }
}
/// « titre », que le morceau s'appelle titre.mp4.part ou titre.f140.m4a.part.
pub fn stem(path: &str) -> String {
    let p = path.strip_suffix(".part").unwrap_or(path); let r = re!(r"\.f[\w-]+\.\w+$");
    norm(&if r.is_match(p) { r.replace(p, "").into_owned() } else { split_ext(p).0.to_string() })
}

/// [1, 2, 3, 7] → « 1-3,7 ».
#[cfg(test)]
pub fn ranges(numbers: &[i64]) -> String {
    let mut n = numbers.to_vec(); n.sort(); n.dedup(); let mut out: Vec<(i64, i64)> = vec![];
    for x in n { match out.last_mut() { Some(l) if l.1 == x - 1 => l.1 = x, _ => out.push((x, x)) } }
    out.iter().map(|(a, b)| if b > a { format!("{a}-{b}") } else { a.to_string() }).collect::<Vec<_>>().join(",")
}
