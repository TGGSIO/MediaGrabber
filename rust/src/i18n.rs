//! Textes de l'interface (les mêmes 25 langues que la version Python, dans langues/) et tables de formats.

use crate::js::*;
use regex::Regex;
use std::collections::HashMap;
use std::sync::{LazyLock, OnceLock};

macro_rules! languages { ($($code:literal $name:literal),+ $(,)?) => {
    pub const LANGUAGES: &[(&str, &str)] = &[$(($code, $name)),+];
    const FILES: &[&str] = &[$(include_str!(concat!("../langues/", $code, ".json"))),+];
} }
languages! {
    "FR" "Français", "EN" "English", "ES" "Español", "DE" "Deutsch", "IT" "Italiano", "PT" "Português", "NL" "Nederlands", "PL" "Polski",
    "TR" "Türkçe", "RU" "Русский", "UK" "Українська", "AR" "العربية", "FA" "فارسی", "UR" "اردو", "HI" "हिन्दी", "BN" "বাংলা", "TA" "தமிழ்",
    "ZH" "简体中文", "JA" "日本語", "KO" "한국어", "VI" "Tiếng Việt", "TH" "ไทย", "ID" "Bahasa Indonesia", "TL" "Filipino", "SW" "Kiswahili",
}
static LOADED: [OnceLock<Value>; LANGUAGES.len()] = [const { OnceLock::new() }; LANGUAGES.len()];

pub fn known(lang: &str) -> bool { LANGUAGES.iter().any(|l| l.0 == lang) }

/// Tous les textes d'une langue, lus la première fois qu'on en a besoin.
pub fn strings(lang: &str) -> &'static Value {
    let i = LANGUAGES.iter().position(|l| l.0 == lang).unwrap_or(0);
    LOADED[i].get_or_init(|| serde_json::from_str(FILES[i]).expect("fichier de langue"))
}
pub fn text(lang: &str, key: &str) -> String {
    strings(lang).get(key).and_then(Value::as_str).unwrap_or(key).to_string()
}

pub struct Format { pub key: &'static str, pub select: &'static str, pub ext: &'static str, pub audio: bool, pub quality: &'static str, pub limit: Option<i64>, pub bps: f64 }
const fn video(key: &'static str, select: &'static str, limit: Option<i64>) -> Format { Format { key, select, ext: "mp4", audio: false, quality: "", limit, bps: 0.0 } }
const fn audio(key: &'static str, select: &'static str, ext: &'static str, quality: &'static str, bps: f64) -> Format { Format { key, select, ext, audio: true, quality, limit: None, bps } }

/// Les réglages gardent la clé, jamais le texte traduit.
pub static FORMATS: &[Format] = &[
    video("fmt_mp4_best", "bv*+ba/b", None),
    video("fmt_mp4_1440", "bv*[height<=1440]+ba/b[height<=1440]/b", Some(1440)),
    video("fmt_mp4_1080", "bv*[height<=1080]+ba/b[height<=1080]/b", Some(1080)),
    video("fmt_mp4_720", "bv*[height<=720]+ba/b[height<=720]/b", Some(720)),
    video("fmt_mp4_480", "bv*[height<=480]+ba/b[height<=480]/b", Some(480)),
    audio("fmt_mp3_320", "bestaudio/best", "mp3", "320", 320_000.0),
    audio("fmt_mp3_192", "bestaudio/best", "mp3", "192", 192_000.0),
    audio("fmt_wav", "bestaudio/best", "wav", "", 1_411_200.0),
    audio("fmt_m4a", "bestaudio[ext=m4a]/bestaudio/best", "m4a", "", 0.0),
];
pub const DEFAULT_FORMAT: &str = "fmt_mp4_720";
pub const CONV_FORMATS: &[&str] = &["MP3", "MP4", "WAV", "M4A", "AVI", "MKV", "WEBM", "OGG", "FLAC"];
pub const THEMES: &[&str] = &["blue", "green", "dark-blue"];

pub fn format(key: &str) -> Option<&'static Format> { FORMATS.iter().find(|f| f.key == key) }

/// Libellés des versions 2.x, encore présents dans les anciens historiques.
const OLD: &[(&str, &str)] = &[
    ("MP4 — Meilleure qualité", "fmt_mp4_best"), ("MP4 — Best quality", "fmt_mp4_best"), ("MP4 — 2K (1440p)", "fmt_mp4_1440"), ("MP4 — 1080p", "fmt_mp4_1080"),
    ("MP4 — 720p", "fmt_mp4_720"), ("MP4 — 480p", "fmt_mp4_480"), ("MP3 — 320 kbps", "fmt_mp3_320"), ("MP3 — 192 kbps", "fmt_mp3_192"),
    ("WAV — Sans perte", "fmt_wav"), ("WAV — Lossless", "fmt_wav"), ("M4A — AAC", "fmt_m4a")];

fn strip_icon(label: &str) -> &str {
    static R: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^\W+").unwrap());
    &label[R.find(label).map_or(0, |m| m.end())..]
}

/// Retrouve la clé d'un libellé, ancien ou nouveau, quelle que soit la langue.
pub fn format_key(label: &str) -> Option<&'static str> {
    static ALL: LazyLock<HashMap<String, &'static str>> = LazyLock::new(|| {
        let mut all: HashMap<String, &'static str> = HashMap::new();
        for (l, k) in OLD { all.insert(l.to_string(), k); }
        for (lang, _) in LANGUAGES { for f in FORMATS { all.entry(text(lang, f.key)).or_insert(f.key); } }
        all
    });
    ALL.get(strip_icon(label)).copied()
}

/// Libellé d'une ligne d'historique, traduit s'il est connu et toujours sans emoji.
pub fn format_display(label: &str, lang: &str) -> String {
    match format_key(label) { Some(k) => text(lang, k), None => strip_icon(label).replace(" — ", ", ") }
}

/// Codes de chaque langue de sous-titres, le meilleur en premier : chaque site a les siens (fr, fr-FR, fra…).
pub fn sub_codes(lang: &str) -> &'static str {
    match lang {
        "EN" => "en eng", "ES" => "es spa", "DE" => "de deu ger", "IT" => "it ita", "PT" => "pt-br pt por", "NL" => "nl nld dut",
        "PL" => "pl pol", "TR" => "tr tur", "RU" => "ru rus", "UK" => "uk ukr", "AR" => "ar ara arb", "FA" => "fa fas per", "UR" => "ur urd",
        "HI" => "hi hin", "BN" => "bn ben", "TA" => "ta tam", "ZH" => "zh-hans zh-cn zh-sg zh zho chi cmn", "JA" => "ja jpn", "KO" => "ko kor",
        "VI" => "vi vie", "TH" => "th tha", "ID" => "id ind in", "TL" => "fil tl tgl", "SW" => "sw swa swh", _ => "fr fra fre",
    }
}
/// « FR » → « fra » : le code attendu dans un fichier vidéo.
pub fn lang3(lang: &str) -> &'static str { sub_codes(lang).split(' ').find(|c| c.len() == 3).unwrap_or("und") }
