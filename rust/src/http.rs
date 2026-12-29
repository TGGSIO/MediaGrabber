//! Demandes aux sites (pages d'information, images). Certificats et chiffrement : ceux de Windows.

use crate::js::Value;
use std::io::Read;
use std::sync::LazyLock;
use std::time::Duration;
use ureq::tls::{RootCerts, TlsConfig, TlsProvider};
use ureq::{Agent, ResponseExt};

pub fn agent() -> Agent {
    Agent::config_builder().tls_config(TlsConfig::builder().provider(TlsProvider::NativeTls).root_certs(RootCerts::PlatformVerifier).build())
        .timeout_connect(Some(Duration::from_secs(10))).build().into()
}
static AGENT: LazyLock<Agent> = LazyLock::new(agent);
const MAX: u64 = 60 * 1024 * 1024;

pub fn get(url: &str, headers: &[(&str, &str)], secs: u64) -> Result<Vec<u8>, String> {
    let mut r = AGENT.get(url); for (k, v) in headers { r = r.header(*k, *v); }
    let mut r = r.config().timeout_global(Some(Duration::from_secs(secs))).build().call().map_err(|e| e.to_string())?;
    r.body_mut().with_config().limit(MAX).read_to_vec().map_err(|e| e.to_string())
}
pub fn json(url: &str, headers: &[(&str, &str)], secs: u64) -> Result<Value, String> { serde_json::from_slice(&get(url, headers, secs)?).map_err(|e| e.to_string()) }

pub fn post_form(url: &str, headers: &[(&str, &str)], body: &str) -> Result<Value, String> {
    let mut r = AGENT.post(url).header("Content-Type", "application/x-www-form-urlencoded"); for (k, v) in headers { r = r.header(*k, *v); }
    let mut r = r.config().timeout_global(Some(Duration::from_secs(8))).build().send(body).map_err(|e| e.to_string())?;
    serde_json::from_slice(&r.body_mut().read_to_vec().map_err(|e| e.to_string())?).map_err(|e| e.to_string())
}
/// Adresse finale d'un lien court.
pub fn resolve(url: &str, headers: &[(&str, &str)]) -> Option<String> {
    let mut r = agent().get(url); for (k, v) in headers { r = r.header(*k, *v); }
    Some(r.config().timeout_global(Some(Duration::from_secs(10))).build().call().ok()?.get_uri().to_string())
}
/// Télécharge un gros fichier ; rend son empreinte SHA-256.
pub fn save(url: &str, to: &std::path::Path) -> Result<String, String> {
    use sha2::{Digest, Sha256};
    let mut r = AGENT.get(url).call().map_err(|e| e.to_string())?; let mut from = r.body_mut().as_reader();
    let mut out = std::fs::File::create(to).map_err(|e| e.to_string())?; let (mut h, mut buf) = (Sha256::new(), vec![0; 262144]);
    loop {
        let n = from.read(&mut buf).map_err(|e| e.to_string())?; if n == 0 { break; }
        h.update(&buf[..n]); std::io::Write::write_all(&mut out, &buf[..n]).map_err(|e| e.to_string())?;
    }
    Ok(h.finalize().iter().map(|b| format!("{b:02x}")).collect())
}
