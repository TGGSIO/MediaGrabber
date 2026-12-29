//! Journal d'erreurs : %APPDATA%\MediaGrabber Rust\logs\mediagrabber.log. L'utilisateur peut le copier depuis les Réglages.

use crate::paths;
use std::io::Write;
use std::path::PathBuf;
use std::sync::Mutex;

static LOCK: Mutex<()> = Mutex::new(());
pub fn dir() -> PathBuf { paths::config("logs") }
pub fn file() -> PathBuf { dir().join("mediagrabber.log") }

pub fn write(level: &str, text: &str) {
    if cfg!(test) { return; }
    let _l = LOCK.lock(); let f = file();
    if std::fs::metadata(&f).is_ok_and(|m| m.len() > 1_000_000) {
        for i in (1..3).rev() { let _ = std::fs::rename(f.with_extension(format!("log.{i}")), f.with_extension(format!("log.{}", i + 1))); }
        let _ = std::fs::rename(&f, f.with_extension("log.1"));
    }
    let _ = std::fs::create_dir_all(dir());
    if let Ok(mut o) = std::fs::OpenOptions::new().create(true).append(true).open(&f) {
        let _ = writeln!(o, "{} {level:<7} [{}] {text}", chrono::Local::now().format("%Y-%m-%d %H:%M:%S"), std::thread::current().name().unwrap_or("-"));
    }
}
macro_rules! info { ($($a:tt)*) => { $crate::logs::write("INFO", &format!($($a)*)) } }
macro_rules! warning { ($($a:tt)*) => { $crate::logs::write("WARNING", &format!($($a)*)) } }
macro_rules! error { ($($a:tt)*) => { $crate::logs::write("ERROR", &format!($($a)*)) } }
pub(crate) use {error, info, warning};

pub fn setup() {
    let usual = std::panic::take_hook();
    std::panic::set_hook(Box::new(move |p| { write("CRITICAL", &format!("Erreur non prévue : {p}")); usual(p) }));
    info!("──── Démarrage MediaGrabber {} | Rust | exe={} ────", crate::VERSION, paths::EXE.display());
}

/// Le nom du compte Windows n'a rien à faire dans un rapport partagé.
fn redact(text: &str) -> String {
    let home = std::env::var("USERPROFILE").unwrap_or_default();
    if home.len() <= 3 { return text.into(); }
    let r = home.split(['\\', '/']).filter(|p| !p.is_empty()).map(regex::escape).collect::<Vec<_>>().join(r"[\\/]+");
    regex::Regex::new(&format!("(?i){r}")).map_or(text.into(), |r| r.replace_all(text, "~").into_owned())
}
pub fn report(head: &[String]) -> String {
    let log = std::fs::read(file()).map(|b| String::from_utf8_lossy(&b).into_owned()).unwrap_or("(log vide)".into());
    let lines: Vec<&str> = log.lines().collect();
    redact(&format!("{}\n\n--- 200 dernières lignes du log ---\n{}", head.join("\n"), lines[lines.len().saturating_sub(200)..].join("\n")))
}
