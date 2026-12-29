//! Partage par QR code : seuls les fichiers du dernier téléchargement, derrière un jeton au hasard dans l'adresse.

use crate::js::*;
use crate::storage::data_uri;
use crate::utils::{file_name, quote, split_ext, unquote};
use std::io::{BufRead, BufReader, Write};
use std::net::{TcpListener, TcpStream, UdpSocket};
use std::sync::atomic::{AtomicBool, Ordering::SeqCst};
use std::sync::Arc;
use std::time::Duration;

pub struct Share { pub info: Value, stop: Arc<AtomicBool> }
impl Drop for Share { fn drop(&mut self) { self.stop.store(true, SeqCst); } }

fn local_ip() -> String { UdpSocket::bind("0.0.0.0:0").and_then(|s| { s.connect("8.8.8.8:80")?; s.local_addr() }).map_or("127.0.0.1".into(), |a| a.ip().to_string()) }
fn mime(name: &str) -> &'static str { match split_ext(name).1.to_lowercase().as_str() { ".mp4" => "video/mp4", ".webm" => "video/webm", ".mkv" => "video/x-matroska", ".mp3" => "audio/mpeg", ".m4a" => "audio/mp4", ".wav" => "audio/wav", _ => "application/octet-stream" } }
fn escape(t: &str) -> String { t.replace('&', "&amp;").replace('<', "&lt;").replace('>', "&gt;").replace('"', "&quot;").replace('\'', "&#x27;") }

fn answer(mut c: TcpStream, files: &[String], token: &str) -> std::io::Result<()> {
    c.set_nonblocking(false)?; c.set_read_timeout(Some(Duration::from_secs(15)))?; c.set_write_timeout(Some(Duration::from_secs(60)))?;
    let mut r = BufReader::new(std::io::Read::take(c.try_clone()?, 16384)); let mut first = String::new(); r.read_line(&mut first)?;
    loop { let mut l = String::new(); if r.read_line(&mut l)? == 0 || l.trim().is_empty() { break; } }
    let mut w = first.split(' '); let get = w.next() == Some("GET"); let path = unquote(w.next().unwrap_or("").split('?').next().unwrap_or(""), false); let parts: Vec<&str> = path.trim_matches('/').split('/').collect();
    let head = |c: &mut TcpStream, kind: &str, size: u64, more: &str| write!(c, "HTTP/1.1 200 OK\r\nContent-Type: {kind}\r\nContent-Length: {size}\r\n{more}Connection: close\r\n\r\n");
    if get && parts == [token] {
        let l: String = files.iter().enumerate().map(|(i, p)| { let n = file_name(p); format!("<li><a href=\"/{token}/{i}/{}\">{}</a></li>", quote(&n, "", false), escape(&n)) }).collect();
        let body = format!("<!doctype html><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>MediaGrabber</title><style>body{{font-family:sans-serif;padding:16px}}li{{margin:12px 0;font-size:18px}}</style><h2>MediaGrabber</h2><ul>{l}</ul>");
        head(&mut c, "text/html; charset=utf-8", body.len() as u64, "")?; return c.write_all(body.as_bytes());
    }
    let file = if get && parts[0] == token { parts.get(1).and_then(|i| i.parse::<usize>().ok()).and_then(|i| files.get(i)) } else { None };
    let Some((p, mut f)) = file.and_then(|p| Some((p, std::fs::File::open(p).ok()?))) else { return c.write_all(b"HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\nConnection: close\r\n\r\n") };
    let name = file_name(p); head(&mut c, mime(&name), f.metadata()?.len(), &format!("Content-Disposition: attachment; filename*=UTF-8''{}\r\n", quote(&name, "", false)))?; std::io::copy(&mut f, &mut c).map(|_| ())
}

impl Share {
    pub fn start(files: Vec<String>) -> Result<Share, String> { Self::on(files, &local_ip()) }
    fn on(files: Vec<String>, ip: &str) -> Result<Share, String> {
        let e = |x: &dyn std::fmt::Display| x.to_string(); let mut raw = [0u8; 9]; getrandom::fill(&mut raw).map_err(|x| e(&x))?; let token: String = raw.iter().map(|b| format!("{b:02x}")).collect();
        let l = TcpListener::bind((ip, 0)).map_err(|x| e(&x))?; l.set_nonblocking(true).map_err(|x| e(&x))?; let port = l.local_addr().map_err(|x| e(&x))?.port();
        let url = format!("http://{ip}:{port}/{token}/{}", if let [f] = files.as_slice() { format!("0/{}", quote(&file_name(f), "", false)) } else { String::new() });
        let qr = qrcode::QrCode::with_error_correction_level(&url, qrcode::EcLevel::M).map_err(|x| e(&x))?; let (w, px) = (qr.width() as u32, 8); let dots = qr.to_colors();
        let im = image::RgbImage::from_fn((w + 2) * px, (w + 2) * px, |x, y| { let (x, y) = (x / px, y / px); let dark = (1..=w).contains(&x) && (1..=w).contains(&y) && dots[((y - 1) * w + x - 1) as usize] == qrcode::Color::Dark; image::Rgb([if dark { 0 } else { 255 }; 3]) });
        let mut png = vec![]; im.write_to(&mut std::io::Cursor::new(&mut png), image::ImageFormat::Png).map_err(|x| e(&x))?;
        let info = json!({"ok": true, "url": url, "image": data_uri(&png, "image/png"), "files": files.len()}); let stop = Arc::new(AtomicBool::new(false)); let (off, files) = (stop.clone(), Arc::new(files));
        std::thread::spawn(move || while !off.load(SeqCst) {
            match l.accept() { Ok((c, _)) => { let (f, t) = (files.clone(), token.clone()); std::thread::spawn(move || { let _ = answer(c, &f, &t); }); } Err(_) => std::thread::sleep(Duration::from_millis(50)) }
        });
        Ok(Share { info, stop })
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::Read;
    #[test] fn seulement_les_fichiers_partages() {
        let f = std::env::temp_dir().join("mg partage é.mp3"); std::fs::write(&f, b"abc").unwrap(); let sh = Share::on(vec![f.to_string_lossy().into(), "x".into()], "127.0.0.1").unwrap();
        let url = s(&sh.info, "url").to_string(); let (host, path) = url[7..].split_once('/').unwrap(); let (host, token) = (host.to_string(), path.trim_end_matches('/').to_string());
        let ask = |p: String| { let mut c = TcpStream::connect(&host).unwrap(); write!(c, "GET /{p} HTTP/1.1\r\nHost: x\r\n\r\n").unwrap(); let mut o = String::new(); c.read_to_string(&mut o).unwrap(); o };
        assert!(ask(token.clone()).contains("partage é.mp3</a>")); let r = ask(format!("{token}/0/x")); assert!(r.starts_with("HTTP/1.1 200") && r.ends_with("\r\n\r\nabc") && r.contains("audio/mpeg"));
        for bad in ["", "faux/0", "faux", &format!("{token}/9"), &format!("{token}/../x")] { assert!(ask(bad.into()).starts_with("HTTP/1.1 404"), "{bad}"); } std::fs::remove_file(&f).unwrap();
    }
}
