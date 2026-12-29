//! Lecture et écriture des réglages, et chiffrement des identifiants (Windows DPAPI : seul ce compte Windows peut les relire).

use crate::js::*;
use base64::{engine::general_purpose::STANDARD, Engine as _};
use std::path::Path;
use std::sync::atomic::{AtomicU64, Ordering};
use std::time::Duration;
use windows::Win32::Foundation::{LocalFree, HLOCAL};
use windows::Win32::Security::Cryptography::{CryptProtectData, CryptUnprotectData, CRYPTPROTECT_UI_FORBIDDEN, CRYPT_INTEGER_BLOB};

pub fn load(path: &Path) -> Value { std::fs::read(path).ok().and_then(|b| serde_json::from_slice(&b).ok()).unwrap_or(Value::Null) }

/// Écrit à côté puis remplace : un plantage en pleine écriture n'abîme pas le fichier.
pub fn save(path: &Path, data: &Value) {
    static N: AtomicU64 = AtomicU64::new(0);
    let tmp = path.with_extension(format!("{}-{}.tmp", std::process::id(), N.fetch_add(1, Ordering::Relaxed)));
    let _ = path.parent().map(std::fs::create_dir_all);
    if std::fs::write(&tmp, data.to_string()).is_ok() {
        for wait in [50, 200, 0] {         // un antivirus peut tenir le fichier un court instant
            if std::fs::rename(&tmp, path).is_ok() { return; }
            std::thread::sleep(Duration::from_millis(wait));
        }
    }
    let _ = std::fs::remove_file(&tmp);
}

pub fn cache_kb() -> f64 {
    let files = std::fs::read_dir(crate::paths::thumbs()).into_iter().flatten().flatten().filter_map(|e| e.metadata().ok()).map(|m| m.len()).sum::<u64>();
    (files + std::fs::metadata(crate::paths::cache("info.json")).map_or(0, |m| m.len())) as f64 / 1024.0
}

pub fn data_uri(raw: &[u8], mime: &str) -> String { format!("data:{mime};base64,{}", STANDARD.encode(raw)) }
pub fn b64(raw: &[u8]) -> String { STANDARD.encode(raw) }

fn dpapi(data: &[u8], hide: bool) -> Option<Vec<u8>> {
    let from = CRYPT_INTEGER_BLOB { cbData: data.len() as u32, pbData: data.as_ptr() as *mut u8 }; let mut to = CRYPT_INTEGER_BLOB::default();
    unsafe {
        if hide { CryptProtectData(&from, None, None, None, None, CRYPTPROTECT_UI_FORBIDDEN, &mut to) }
        else { CryptUnprotectData(&from, None, None, None, None, CRYPTPROTECT_UI_FORBIDDEN, &mut to) }.ok()?;
        let out = std::slice::from_raw_parts(to.pbData, to.cbData as usize).to_vec();
        LocalFree(Some(HLOCAL(to.pbData as _))); Some(out)
    }
}
pub fn protect(text: &str) -> String {
    if text.is_empty() { return String::new(); }
    dpapi(text.as_bytes(), true).map_or(String::new(), |b| format!("dpapi:{}", STANDARD.encode(b)))
}
pub fn unprotect(value: &str) -> String {
    value.strip_prefix("dpapi:").and_then(|v| STANDARD.decode(v).ok()).and_then(|b| dpapi(&b, false)).and_then(|b| String::from_utf8(b).ok()).unwrap_or_default()
}
