//! L'extension pour navigateur. Le navigateur lance ce programme et lui parle par son entrée standard (« native messaging ») :
//! le lien est déposé dans un dossier que l'application surveille, et elle s'ouvre si elle est fermée. Aucun port n'est ouvert.

use crate::js::*;
use crate::utils::re;
use crate::{logs, paths, storage, win};
use std::io::{Read, Write};
use std::os::windows::process::CommandExt;
use std::path::{Path, PathBuf};
use std::process::Stdio;

const HOST: &str = "com.tggsio.mediagrabber"; const FIREFOX: &str = "mediagrabber@tggsio.github.io";
const CHROME: &str = "chrome-extension://mchiifoadaijbpabjdpohboimmgkkpno/";          // découle de la clé « key » de extension/manifest.json
fn inbox() -> PathBuf { paths::config("liens") }

pub fn is_host_call() -> bool { std::env::args().skip(1).any(|a| a == CHROME || a == FIREFOX) }
fn clean(url: &str) -> bool { url.len() <= 2000 && re!(r#"^https?://[^\s"<>\\^`{|}\x00-\x1f]+$"#).is_match(url) }
fn drop_link(dir: &Path, url: &str, start: bool) { storage::save(&dir.join(format!("{:020}.json", (crate::utils::unix() * 1e6) as u64)), &json!({"url": url, "start": start, "at": crate::utils::unix()})); }

/// Un message reçu, une réponse, puis fin.
pub fn host_main() {
    let read = || -> Option<Value> { let mut i = std::io::stdin().lock(); let mut n = [0; 4]; i.read_exact(&mut n).ok()?; let n = u32::from_ne_bytes(n); if n == 0 || n > 10000 { return None; } let mut b = vec![0; n as usize]; i.read_exact(&mut b).ok()?; serde_json::from_slice(&b).ok() };
    let m = read().unwrap_or_default(); let ok = clean(s(&m, "url"));
    if ok {
        let (open, start) = (win::running(), b(&m, "start")); drop_link(&inbox(), s(&m, "url"), start);
        if !open { open_app() } else if !start { win::bring_front(); }        // déjà ouverte : elle passe devant, pour choisir le format
    }
    let a = json!({"ok": ok}).to_string(); let mut o = std::io::stdout().lock(); let _ = o.write_all(&(a.len() as u32).to_ne_bytes()).and_then(|_| o.write_all(a.as_bytes())).and_then(|_| o.flush());
}
/// Le navigateur arrête tout ce que ce programme a lancé, sauf si on le détache.
fn open_app() { for flags in [0x0100_0008, 0x0000_0008] { if std::process::Command::new(&*paths::EXE).creation_flags(flags).stdin(Stdio::null()).stdout(Stdio::null()).stderr(Stdio::null()).spawn().is_ok() { return; } } }

/// Liens déposés depuis la dernière fois, du plus ancien au plus récent : (lien, tout de suite ?).
pub fn pick_up() -> Vec<(String, bool)> { pick_from(&inbox()) }
fn pick_from(dir: &Path) -> Vec<(String, bool)> {
    let mut l: Vec<PathBuf> = std::fs::read_dir(dir).into_iter().flatten().flatten().map(|e| e.path()).filter(|p| p.extension().is_some_and(|e| e == "json")).collect(); l.sort();
    l.iter().filter_map(|p| { let d = storage::load(p); let _ = std::fs::remove_file(p); (clean(s(&d, "url")) && crate::utils::unix() - n(&d, "at") < 300.0).then(|| (s(&d, "url").to_string(), b(&d, "start"))) }).collect()       // un vieux lien oublié ne revient pas
}

fn copy(from: &Path, to: &Path) -> std::io::Result<()> {
    std::fs::create_dir_all(to)?; for e in std::fs::read_dir(from)? { let e = e?; let t = to.join(e.file_name()); if e.path().is_dir() { copy(&e.path(), &t)?; } else { std::fs::copy(e.path(), t)?; } } Ok(())
}
/// Copie l'extension à un endroit stable et présente MediaGrabber aux navigateurs. Rend le dossier à montrer.
pub fn install() -> Result<String, String> {
    let shared = paths::config("navigateur"); copy(&paths::extension(), &shared.join("Extension MediaGrabber")).map_err(|e| e.to_string())?;
    let about = |key: &str, id: &str| json!({"name": HOST, "description": "MediaGrabber", "path": paths::EXE.to_string_lossy(), "type": "stdio", key: [id]});
    for (file, data, keys) in [("chrome.json", about("allowed_origins", CHROME), &["Google\\Chrome", "Microsoft\\Edge", "BraveSoftware\\Brave-Browser", "Chromium", "Vivaldi"][..]), ("firefox.json", about("allowed_extensions", FIREFOX), &["Mozilla"][..])] {
        let p = shared.join(file); std::fs::write(&p, serde_json::to_vec_pretty(&data).unwrap_or_default()).map_err(|e| e.to_string())?;
        for k in keys { win::set_registry(&format!("Software\\{k}\\NativeMessagingHosts\\{HOST}"), &p.to_string_lossy())?; }
    }
    logs::info!("Extension installée"); Ok(shared.to_string_lossy().into_owned())
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn liens_deposes() {
        let d = std::env::temp_dir().join("mg_liens_essai"); let _ = std::fs::remove_dir_all(&d); std::fs::create_dir_all(&d).unwrap();
        drop_link(&d, "https://a.fr/1", false); std::thread::sleep(std::time::Duration::from_millis(2)); drop_link(&d, "https://a.fr/2", true); storage::save(&d.join("0.json"), &json!({"url": "https://vieux.fr", "at": 5})); std::fs::write(d.join("1.json"), "cassé").unwrap();
        assert_eq!(pick_from(&d), [("https://a.fr/1".to_string(), false), ("https://a.fr/2".to_string(), true)]); assert!(pick_from(&d).is_empty()); std::fs::remove_dir_all(&d).unwrap();
        for bad in ["javascript:x", "https://a b", "https://a\"b", ""] { assert!(!clean(bad)); }
    }
}
