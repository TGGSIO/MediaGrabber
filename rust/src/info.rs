//! Ce que yt-dlp dit d'une vidéo : qualités disponibles, tailles, langues, chapitres, sous-titres, et le choix du format.

use crate::i18n::{self, Format, FORMATS};
use crate::js::*;
use crate::utils::re;
use regex::Regex;

const IMAGE: &str = "(?i)^(avc|h264)"; const SOUND: &str = "(?i)^(mp4a|aac|mp3)";      // ce que lisent les iPhone, les télés et les appareils anciens

fn has(f: &Value, codec: &str) -> bool { !matches!(s(f, codec), "" | "none") }
fn bytes(f: &Value) -> f64 { let x = n(f, "filesize"); if x > 0.0 { x } else { n(f, "filesize_approx") } }

fn family(v: &str) -> String {
    let v = v.to_lowercase();
    if v.starts_with("av01") { "av01".into() } else if v.starts_with("vp9") || v.starts_with("vp09") { "vp9".into() }
    else if v.starts_with("avc") || v.starts_with("h264") { "avc".into() } else { v.chars().take(4).collect() }
}

/// Taille d'un flux. YouTube n'en donne pas pour ses flux de lecture (m3u8) : on prend celle du même format en version classique.
fn size(f: &Value, duration: f64, formats: &[Value]) -> f64 {
    let own = bytes(f); if own > 0.0 { return own.trunc(); }
    let h = n(f, "height");
    if h > 0.0 {
        let same: Vec<&Value> = formats.iter().filter(|g| n(g, "height") == h && has(g, "vcodec") && bytes(g) > 0.0).collect();
        let twin: Vec<&&Value> = same.iter().filter(|g| family(s(g, "vcodec")) == family(s(f, "vcodec"))).collect();
        let least = |it: &mut dyn Iterator<Item = f64>| it.fold(f64::INFINITY, f64::min);
        if !twin.is_empty() { return least(&mut twin.iter().map(|g| bytes(g))).trunc(); }
        if !same.is_empty() { return least(&mut same.iter().map(|g| bytes(g))).trunc(); }
    }
    if duration > 0.0 && n(f, "tbr") > 0.0 && !s(f, "protocol").starts_with("m3u8") { return (n(f, "tbr") * 1000.0 / 8.0 * duration).trunc(); }
    0.0
}

// ── Demande faite à yt-dlp ──────────────────────────────────────────────────

/// Seulement ce qui se lit partout : image et son, puis au moins l'image. À faire suivre du choix habituel.
pub fn easy_first(selector: &str) -> String {
    let all: Vec<&str> = selector.split('/').collect(); let limited: Vec<&str> = all.iter().copied().filter(|w| w.contains("[height")).collect();
    let ways = if limited.is_empty() { all } else { limited };          // le dernier recours donnerait plus grand que demandé
    let only = |way: &str, sound: bool| way.split('+').map(|p| {
        let alone = p.starts_with("ba"); let mut t = p.to_string();
        if !alone { t += &format!("[vcodec~='{IMAGE}']"); }
        if sound && (alone || p == "b" || p.starts_with("b[")) { t += &format!("[acodec~='{SOUND}']"); }
        t
    }).collect::<Vec<_>>().join("+");
    [true, false].iter().flat_map(|x| ways.iter().map(|w| only(w, *x)).collect::<Vec<_>>()).collect::<Vec<_>>().join("/")
}

pub fn format_for(f: &Format, everywhere: bool) -> String {
    if f.audio || !everywhere { f.select.into() } else { format!("{}/{}", easy_first(f.select), f.select) }
}

/// Même qualité, avec le son dans cette langue. Si elle manque, le choix habituel.
pub fn in_language(f: &Format, lang: &str, everywhere: bool) -> String {
    let own = format!("[language={lang}]"); let limit = f.limit.map_or(String::new(), |h| format!("[height<={h}]"));
    if f.audio { return format!("{}ba{own}/b{own}/{}", if f.select.contains("m4a") { format!("ba[ext=m4a]{own}/") } else { String::new() }, f.select); }
    // « bv » (image seule) : une image qui a déjà un son empêcherait d'ajouter celui qu'on veut
    let mut mine = format!("bv{limit}+ba{own}/b{limit}{own}/bv+ba{own}");
    if everywhere { mine = format!("{}/{mine}", easy_first(&mine)); }
    format!("{mine}/{}", format_for(f, everywhere))
}

/// Extrait YouTube : (format, réglages ffmpeg). Le flux de lecture (m3u8) passe toujours, les fichiers directs sont refusés au hasard.
/// S'il manque à la hauteur demandée, on prend celle du dessus, réduite.
pub fn clip_stream(f: &Format, lang: Option<&str>, everywhere: bool) -> (String, Vec<String>) {
    let hls = "[protocol*=m3u8]"; let own = lang.map_or(String::new(), |l| format!("[language={l}]"));
    let (rest, bv, wv) = match lang { Some(l) => (in_language(f, l, everywhere), "bv", "wv"), None => (format_for(f, everywhere), "bv*", "wv*") };
    if f.audio { return (format!("ba{hls}{own}/{rest}"), vec![]); }
    let plain: Vec<String> = if everywhere { vec!["-pix_fmt".into(), "yuv420p".into()] } else { vec![] };
    match f.limit.filter(|h| !(everywhere && *h > 1080)) {
        None => {
            let first = format!("{bv}{hls}{}+ba{hls}{own}", f.limit.map_or(String::new(), |h| format!("[height<={h}]")));
            (if everywhere { format!("{}/{first}/{rest}", easy_first(&first)) } else { format!("{first}/{rest}") }, plain)
        }
        Some(h) => {
            let v = [format!("{bv}{hls}[height={h}]"), format!("{wv}{hls}[height>{h}]"), format!("{bv}{hls}[height<{h}]")];
            let sel = v.iter().map(|v| format!("{v}+ba{hls}{own}")).collect::<Vec<_>>().join("/");
            (format!("{sel}/{rest}"), [vec!["-vf".into(), format!("scale=-2:'min({h},ih)'")], plain].concat())
        }
    }
}

// ── Le format que yt-dlp choisira ───────────────────────────────────────────

fn passes(f: &Value, filter: &str) -> bool {
    let Some(m) = re!(r"^(\w+)(<=|>=|~=|\*=|=|<|>)(.*)$").captures(filter) else { return false };
    let (key, op, want) = (&m[1], &m[2], m[3].trim_matches('\''));
    if let Some(x) = f.get(key).and_then(Value::as_f64) {
        let Ok(w) = want.parse::<f64>() else { return false };
        return match op { "<=" => x <= w, ">=" => x >= w, "=" => x == w, "<" => x < w, ">" => x > w, _ => false };
    }
    let Some(x) = f.get(key).and_then(Value::as_str) else { return false };
    match op { "=" => x == want, "*=" => x.contains(want), "~=" => Regex::new(want).is_ok_and(|r| r.is_match(x)), _ => false }
}

fn single<'a>(formats: &'a [Value], spec: &str, incomplete: bool) -> Option<&'a Value> {
    let (name, filters) = spec.split_at(spec.find('[').unwrap_or(spec.len()));
    let filters: Vec<&str> = if filters.is_empty() { vec![] } else { filters[1..filters.len() - 1].split("][").collect() };
    let none = |f: &Value, c: &str| s(f, c) == "none";
    let (worst, kind) = match name { "bestaudio" => (false, "ba"), "best" => (false, "b"), "wv" => (true, "bv"), "wv*" => (true, "bv*"), k => (false, k) };
    let pool: Vec<&Value> = formats.iter().filter(|f| filters.iter().all(|x| passes(f, x))).filter(|f| !(none(f, "vcodec") && none(f, "acodec"))).collect();
    let mut found: Vec<&Value> = pool.iter().copied().filter(|f| match kind {
        "bv*" => !none(f, "vcodec"), "bv" => none(f, "acodec"), "ba" => none(f, "vcodec"), _ => !none(f, "vcodec") && !none(f, "acodec") }).collect();
    if kind == "b" && incomplete && found.is_empty() { found = pool; }
    if worst { found.first().copied() } else { found.last().copied() }
}

/// Les flux que ce choix donne : un seul, ou l'image et le son. Vide si rien ne convient. La liste de yt-dlp va du moins bon au meilleur.
pub fn pick<'a>(info: &'a Value, selector: &str) -> Vec<&'a Value> {
    let formats = list(info, "formats");
    if formats.is_empty() { return if s(info, "url").is_empty() { vec![] } else { vec![info] }; }
    let incomplete = formats.iter().all(|f| s(f, "vcodec") == "none") || formats.iter().all(|f| s(f, "acodec") == "none");
    for way in selector.split('/') {
        let Some(parts) = way.split('+').map(|p| single(formats, p, incomplete)).collect::<Option<Vec<_>>>() else { continue };
        let (mut out, mut video, mut audio) = (vec![], false, false);
        for p in parts {
            let (v, a) = (s(p, "vcodec") != "none", s(p, "acodec") != "none");
            if a && audio || v && video { continue; }        // une image qui a déjà son son n'en reçoit pas un deuxième
            audio |= a; video |= v; out.push(p);
        }
        return out;
    }
    vec![]
}

pub fn reads_everywhere(parts: &[&Value]) -> bool {
    let ok = |f: &Value, c: &str, want: &str| { let x = s(f, c); matches!(x, "" | "none" | "unknown") || Regex::new(want).unwrap().is_match(x) };
    parts.iter().all(|p| ok(p, "vcodec", IMAGE) && ok(p, "acodec", SOUND))
}

// ── Résumé gardé avec l'aperçu ──────────────────────────────────────────────

fn whole(x: f64) -> Value { if x.fract() == 0.0 { json!(x as i64) } else { json!(x) } }

pub fn quality(info: &Value) -> Value {
    let (formats, dur) = (list(info, "formats"), n(info, "duration"));
    let best_audio = formats.iter().filter(|f| !has(f, "vcodec") && has(f, "acodec")).map(|f| size(f, dur, formats)).fold(0.0, f64::max);
    let mut by: std::collections::BTreeMap<i64, f64> = Default::default();
    for f in formats.iter().filter(|f| n(f, "height") > 0.0 && has(f, "vcodec")) {
        let x = size(f, dur, formats) + if has(f, "acodec") { 0.0 } else { best_audio };
        let e = by.entry(n(f, "height") as i64).or_default(); *e = e.max(x);
    }
    let selected = |everywhere: bool| -> Map<String, Value> {
        FORMATS.iter().filter(|f| !f.audio && !formats.is_empty()).filter_map(|f| {
            let parts = pick(info, &format_for(f, everywhere)); if parts.is_empty() { return None; }
            let h = parts.iter().map(|p| n(p, "height")).fold(0.0, f64::max);
            Some((f.key.to_string(), json!([h as i64, whole(parts.iter().map(|p| size(p, dur, formats)).sum())])))
        }).collect()
    };
    json!({"h": by.iter().rev().map(|(h, x)| json!([h, whole(*x)])).collect::<Vec<_>>(), "a": whole(best_audio), "d": whole(dur), "sel": selected(false), "easy": selected(true)})
}

/// (résolution obtenue, taille, résolution demandée si elle n'est PAS disponible).
pub fn estimate(q: &Value, key: &str, everywhere: bool) -> (Option<String>, i64, Option<String>) {
    let Some(f) = i18n::format(key) else { return (None, 0, None) };
    if f.audio { return (None, if f.bps > 0.0 { (n(q, "d") * f.bps / 8.0) as i64 } else { n(q, "a") as i64 }, None); }
    let filled = |k: &str| q.get(k).filter(|v| v.as_object().is_some_and(|o| !o.is_empty()));
    let sel = if everywhere { filled("easy").or(filled("sel")) } else { filled("sel") };
    let pair = |v: &Value| (v[0].as_i64().unwrap_or(0), v[1].as_f64().unwrap_or(0.0) as i64);
    let got = sel.and_then(|x| x.get(key)).map(pair).or_else(|| list(q, "h").iter().map(pair).find(|(h, _)| f.limit.is_none_or(|l| *h <= l)));
    match got { None => (None, 0, None), Some((h, x)) => (Some(format!("{h}p")), x, f.limit.filter(|l| h < *l).map(|l| format!("{l}p"))) }
}

/// Place à prévoir, en octets. L'image et le son arrivent dans deux fichiers, réunis dans un troisième : un instant, tout est là deux fois.
pub fn space_needed(parts: &[&Value], dur: f64, f: &Format, clip: Option<(f64, Option<f64>)>) -> i64 {
    let total: f64 = parts.iter().map(|p| { let b = bytes(p); if b > 0.0 { b } else { n(p, "tbr") * 125.0 * dur } }).sum();
    if total == 0.0 { return 0; }
    let mut need = if f.audio { total + dur * if f.ext == "wav" { 176_400.0 } else { 40_000.0 } } else { total * if parts.len() > 1 { 2.0 } else { 1.0 } };
    if let Some((a, z)) = clip.filter(|_| dur > 0.0) { need *= (z.unwrap_or(dur).min(dur) - a).max(0.0) / dur; }
    need as i64
}

/// Planches de petites images le long d'une vidéo YouTube : la plus nette, 320 px de large au plus.
pub fn film(info: &Value) -> Value {
    let dur = n(info, "duration"); let mut best: Option<&Value> = None;
    for f in list(info, "formats").iter().filter(|f| s(f, "format_note") == "storyboard" && n(f, "fps") > 0.0 && !list(f, "fragments").is_empty()
        && n(f, "rows") > 0.0 && n(f, "columns") > 0.0 && (60.0..=320.0).contains(&n(f, "width"))) {
        if best.is_none_or(|b| n(f, "width") > n(b, "width")) { best = Some(f); }
    }
    let Some(b) = best.filter(|_| dur > 0.0) else { return Value::Null };
    json!({"w": b["width"], "h": b["height"], "rows": b["rows"], "cols": b["columns"], "fps": b["fps"], "n": ((n(b, "fps") * dur).round_ties_even() as i64).max(1),
        "sheets": list(b, "fragments").iter().map(|x| x["url"].clone()).collect::<Vec<_>>()})
}

pub fn chapters(info: &Value) -> Vec<Value> {
    let out: Vec<Value> = list(info, "chapters").iter().filter_map(|c| {
        let (a, z) = (c.get("start_time")?.as_f64()?, c.get("end_time")?.as_f64()?);
        (z - a >= 1.0).then(|| json!([a as i64, z.round_ties_even() as i64, s(c, "title").trim()]))
    }).collect();
    if out.len() > 1 { out } else { vec![] }
}

/// Langues du son, la version originale en premier. Vide s'il n'y en a qu'une.
pub fn langs(info: &Value) -> Vec<String> {
    let mut best: Vec<(String, i64)> = vec![];
    for f in list(info, "formats").iter().filter(|f| !s(f, "language").is_empty() && has(f, "acodec")) {
        let p = match n(f, "language_preference") as i64 { 0 => -1, x => x };
        match best.iter_mut().find(|b| b.0 == s(f, "language")) { Some(b) => b.1 = b.1.max(p), None => best.push((s(f, "language").into(), p)) }
    }
    best.sort_by_key(|b| -b.1);
    if best.len() > 1 { best.into_iter().map(|b| b.0).collect() } else { vec![] }
}

pub struct Subs { pub code: String, pub auto: bool, pub format: Value }
/// Les sous-titres à prendre : officiels d'abord, un seul par vidéo.
pub fn subtitles(info: &Value, lang: &str, auto: bool) -> Option<Subs> {
    let codes: Vec<&str> = i18n::sub_codes(lang).split(' ').collect();
    for (key, is_auto) in [("subtitles", false), ("automatic_captions", true)] {
        if is_auto && !auto { continue; }
        let Some(tracks) = info.get(key).and_then(Value::as_object) else { continue };
        let known: Vec<(String, &String, &Value)> = tracks.iter().filter_map(|(c, f)| Some((c.to_lowercase().replace('_', "-"), c, f.as_array()?.last()?))).collect();
        for exact in [true, false] { for code in &codes {
            if let Some((_, c, f)) = known.iter().find(|(c, _, _)| if exact { c == code } else { c.starts_with(&format!("{code}-")) }) {
                return Some(Subs { code: c.to_string(), auto: is_auto, format: (*f).clone() });
            }
        } }
    }
    None
}

// ── Temps et tailles écrits ─────────────────────────────────────────────────

pub fn fmt_size(x: f64, lang: &str) -> String {
    if x <= 0.0 { return "?".into(); }
    let (mb, gb) = if lang == "FR" { ("Mo", "Go") } else { ("MB", "GB") };
    if x >= 1073741824.0 { format!("{:.1} {gb}", x / 1073741824.0) } else { format!("{:.0} {mb}", x / 1048576.0) }
}

/// « 80 », « 1:20 », « 1:02:03 », « 1m20 » → secondes. Vide → None. Illisible → Err.
pub fn parse_time(text: &str) -> Result<Option<f64>, ()> {
    let t = text.trim().to_lowercase().replace(',', ".");
    if t.is_empty() { return Ok(None); }
    let simple = re!(r"^\d+(?:\.\d+)?$");
    if !simple.is_match(&t) {
        if let Some(m) = re!(r"^(?:(\d+)h)?\s*(?:(\d+)m(?:in)?)?\s*(?:(\d+(?:\.\d+)?)s?)?$").captures(&t) {
            let g = |i: usize| m.get(i).map_or(0.0, |x| x.as_str().parse().unwrap_or(0.0));
            if (1..4).any(|i| m.get(i).is_some()) { return Ok(Some(g(1) * 3600.0 + g(2) * 60.0 + g(3))); }
        }
    }
    let parts: Vec<&str> = t.split(':').collect();
    if parts.len() > 3 || !parts.iter().all(|p| simple.is_match(p)) { return Err(()); }
    Ok(Some(parts.iter().fold(0.0, |a, p| a * 60.0 + p.parse::<f64>().unwrap_or(0.0))))
}

/// 83 → « 1:23 ». sep « . » pour un nom de fichier.
pub fn fmt_time(secs: f64, sep: &str) -> String {
    let t = secs.round_ties_even() as i64; let (h, m, x) = (t / 3600, t % 3600 / 60, t % 60);
    if h > 0 { format!("{h}{sep}{m:02}{sep}{x:02}") } else { format!("{m}{sep}{x:02}") }
}
