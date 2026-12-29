//! Avant de télécharger : aperçu d'un lien, recherche par nom, écoute, titres d'une playlist, images le long d'une vidéo.

use crate::engine::{Engine, E};
use crate::i18n::FORMATS;
use crate::js::*;
use crate::storage::data_uri;
use crate::utils::{self, cache_key};
use crate::{http, info, logs, media_edit, paths, proc, storage};
use image::imageops::FilterType;
use md5::{Digest, Md5};
use std::collections::{HashMap, VecDeque};
use std::sync::Arc;
use std::time::{Duration, Instant};

#[derive(Default)]
pub struct Infos {
    pub cache: Map<String, Value>, pub small: HashMap<String, String>,
    /// Réponses entières de yt-dlp, gardées un moment : le téléchargement qui suit l'aperçu n'a pas à relire la page.
    raw: VecDeque<(String, Instant, Arc<Value>)>,
    lists: VecDeque<(String, Value)>, pics: Vec<(String, String)>, heard: VecDeque<(String, String)>,
}
impl Infos { pub fn load() -> Self { Infos { cache: storage::load(&paths::cache("info.json")).as_object().cloned().unwrap_or_default(), ..Default::default() } } }

pub fn from_spotify(url: &str) -> bool { url.contains("spotify.com") }
pub fn from_deezer(url: &str) -> bool { url.contains("deezer.com") || url.contains("deezer.page.link") }
pub fn source(url: &str) -> &'static str { if from_spotify(url) { "spotify" } else if from_deezer(url) { "deezer" } else { "" } }

impl Engine {
    pub fn cached(&self, url: &str) -> Value { self.infos.lock().unwrap().cache.get(&cache_key(url)).cloned().unwrap_or_default() }

    /// Titre, miniature, durée, qualités d'un lien. `found` est faux si le site ne répond pas.
    pub fn preview(self: &E, url: &str) -> Value {
        let url = url.trim(); let list = utils::is_playlist(url); let src = source(url);
        let mut out = json!({"url": url, "site": utils::domain(url), "source": src, "found": false, "playlist": list, "clip": !list && src.is_empty(), "had": self.already(url)});
        if !src.is_empty() { return out; }           // yt-dlp ne sait pas lire Spotify ni Deezer
        let everywhere = self.on("plays_everywhere"); let mut i = self.cached(url);
        if i.is_null() || i.get("langs").is_none() || b(&i, "live") { i = self.fetch_info(url).unwrap_or(i); }        // un direct s'est peut-être terminé depuis
        if i.is_null() { return out; }
        let live = b(&i, "live"); let q = &i["q"]; let known = !live && !crate::js::list(q, "h").is_empty(); let sheets = crate::js::list(&i["film"], "sheets").len();
        let mut formats = Map::new();
        if known { for f in FORMATS { let (res, size, want) = info::estimate(q, f.key, everywhere); formats.insert(f.key.into(), json!({"res": res, "size": size, "wanted": want})); } }
        let best = if !known { json!("") } else if everywhere { formats["fmt_mp4_best"]["res"].clone() } else { json!(format!("{}p", q["h"][0][0])) };
        let mut film = i["film"].clone(); if sheets > 0 { film["sheets"] = json!(sheets); } else { film = Value::Null; }
        let clip = b(&out, "clip") && n(&i, "count") == 0.0 && !live;
        for (k, v) in [("found", json!(true)), ("title", i["title"].clone()), ("author", json!(s(&i, "author"))), ("duration", json!(n(&i, "duration") as i64)), ("count", i.get("count").cloned().unwrap_or_default()), ("live", json!(live)),
            ("langs", i["langs"].clone()), ("clip", json!(clip)), ("chapters", json!(crate::js::list(&i, "chapters"))), ("film", film), ("best", best), ("formats", json!(formats)), ("everywhere", json!(everywhere)), ("thumb", json!(self.thumb_big(url)))] { out[k] = v; }
        out
    }

    /// Ce que yt-dlp sait de ce lien, déjà lu il y a peu ou relu.
    pub fn read(&self, url: &str, dl: bool) -> Result<Arc<Value>, String> {
        let k = cache_key(url);
        if let Some(r) = self.infos.lock().unwrap().raw.iter().find(|r| r.0 == k && r.1.elapsed() < Duration::from_secs(1800)).map(|r| r.2.clone()) { return Ok(r); }
        let v = Arc::new(self.json_from(&["--flat-playlist", if utils::is_playlist(url) { "--yes-playlist" } else { "--no-playlist" }, url], dl)?);
        if !b(&v, "is_live") { let mut i = self.infos.lock().unwrap(); i.raw.retain(|r| r.0 != k); i.raw.push_front((k, Instant::now(), v.clone())); i.raw.truncate(4); }
        Ok(v)
    }
    pub fn forget(&self, url: &str) { let k = cache_key(url); self.infos.lock().unwrap().raw.retain(|r| r.0 != k); }

    pub fn fetch_info(&self, url: &str) -> Option<Value> {
        let v = self.read(url, false).map_err(|e| logs::info!("Aperçu impossible pour {url} : {e}")).ok()?; let v = &*v;
        let author = first(v, &["uploader", "channel"]);
        if v.get("entries").is_some() {
            let all = list(v, "entries"); self.remember_list(url, all); let one = all.iter().find(|e| !e.is_null()).cloned().unwrap_or_default();
            let pic = if s(&one, "thumbnail").is_empty() { list(&one, "thumbnails").last().map_or("", |t| s(t, "url")) } else { s(&one, "thumbnail") };
            let title = if s(v, "title").is_empty() { "Playlist" } else { s(v, "title") };
            return Some(self.remember(url, json!({"title": title, "count": all.iter().filter(|e| !e.is_null()).count(), "film": null, "langs": [], "author": author, "q": null}), pic));
        }
        let title = if s(v, "title").is_empty() { "?" } else { s(v, "title") };
        Some(self.remember(url, json!({"title": title, "duration": n(v, "duration") as i64, "chapters": info::chapters(v), "live": b(v, "is_live"), "film": info::film(v), "langs": info::langs(v), "author": author, "q": info::quality(v)}), s(v, "thumbnail")))
    }
    /// Garde un aperçu (200 au plus) et sa miniature sur le disque.
    fn remember(&self, url: &str, mut data: Value, pic: &str) -> Value {
        let k = cache_key(url); data["thumb_path"] = Value::Null;
        if let Ok(im) = http::get(pic, &[], 6).and_then(|r| image::load_from_memory(&r).map_err(|e| e.to_string())) {
            let name: String = Md5::digest(k.as_bytes()).iter().map(|b| format!("{b:02x}")).collect(); let path = paths::thumbs().join(name + ".jpg"); let _ = std::fs::create_dir_all(paths::thumbs());
            if let Ok(j) = media_edit::jpeg(&im.resize_to_fill(640, 360, FilterType::Lanczos3), 86) { if std::fs::write(&path, j).is_ok() { data["thumb_path"] = json!(path.to_string_lossy()); } }
        }
        let mut i = self.infos.lock().unwrap(); i.cache.shift_remove(&k); i.cache.insert(k, data.clone());
        while i.cache.len() > 200 { let old = i.cache.keys().next().cloned().unwrap(); i.cache.shift_remove(&old); }
        storage::save(&paths::cache("info.json"), &Value::Object(i.cache.clone())); data
    }
    fn thumb_big(&self, url: &str) -> String { std::fs::read(s(&self.cached(url), "thumb_path")).map_or(String::new(), |r| data_uri(&r, "image/jpeg")) }

    /// Miniatures pour les listes : {adresse: image} (vide si inconnue).
    pub fn thumbs(&self, urls: &[String], big: bool) -> Value {
        if big { return urls.iter().take(3).map(|u| (u.clone(), json!(self.thumb_big(u)))).collect::<Map<_, _>>().into(); }
        let mut out = Map::new();
        for u in urls.iter().take(300) {
            let path = s(&self.cached(u), "thumb_path").to_string(); let known = self.infos.lock().unwrap().small.get(&path).cloned();
            let pic = known.unwrap_or_else(|| {
                let p = image::open(&path).ok().and_then(|im| media_edit::jpeg(&im.resize_to_fill(144, 81, FilterType::Triangle), 82).ok()).map_or(String::new(), |j| data_uri(&j, "image/jpeg"));
                self.infos.lock().unwrap().small.insert(path, p.clone()); p
            });
            out.insert(u.clone(), json!(pic));
        }
        out.into()
    }

    // ── Recherche par nom ───────────────────────────────────────────────────

    /// Vidéos YouTube qui correspondent à un nom. Les directs sont écartés : ils n'ont pas de fin.
    pub fn search(&self, text: &str) -> Value {
        let text = text.split_whitespace().collect::<Vec<_>>().join(" "); let text = utils::cut(&text, 200);
        if text.is_empty() { return json!({"ok": true, "items": []}); }
        let r = match self.json_from(&["--flat-playlist", &format!("ytsearch12:{text}")], false) { Ok(r) => r, Err(e) => { logs::info!("Recherche impossible : {e}"); return json!({"ok": false, "text": self.t("search_fail")}); } };
        let (mut items, mut pics) = (vec![], vec![]);
        for v in list(&r, "entries").iter().filter(|v| !s(v, "url").is_empty() && !["is_live", "is_upcoming"].contains(&s(v, "live_status"))) {
            if let Some(p) = list(v, "thumbnails").iter().filter(|p| !s(p, "url").is_empty()).min_by_key(|p| n(p, "width") as i64) { pics.push((s(v, "url").to_string(), s(p, "url").to_string())); }
            items.push(json!({"url": s(v, "url"), "title": if s(v, "title").is_empty() { "?" } else { s(v, "title") }, "duration": n(v, "duration") as i64, "author": first(v, &["channel", "uploader"])}));
        }
        self.infos.lock().unwrap().pics = pics; json!({"ok": true, "items": items})
    }
    pub fn search_pics(&self) -> Value {
        let pics = self.infos.lock().unwrap().pics.clone();
        std::thread::scope(|sc| pics.iter().map(|(u, p)| (u, sc.spawn(|| http::get(p, &[], 6).and_then(|r| media_edit::as_jpeg(&r, 256, 144, 84)).map_or(String::new(), |j| data_uri(&j, "image/jpeg")))))
            .collect::<Vec<_>>().into_iter().map(|(u, h)| (u.clone(), json!(h.join().unwrap_or_default()))).collect::<Map<_, _>>()).into()
    }

    /// Dix secondes de son, prises un peu après le début : une introduction ne permet pas de reconnaître une chanson.
    pub fn listen(&self, url: &str) -> Value {
        if let Some(x) = self.infos.lock().unwrap().heard.iter().find(|h| h.0 == url) { return json!({"ok": true, "sound": x.1}); }
        let get = || -> Result<String, String> {
            let v = self.read(url, false)?;
            // Le flux de lecture (m3u8) : YouTube refuse souvent les fichiers directs à ffmpeg
            let f = *info::pick(&v, "ba[protocol*=m3u8]/ba/b[protocol*=m3u8]/b").first().ok_or("aucun son")?;
            let mut c = proc::command(paths::ffmpeg()); c.args(["-v", "error", "-nostdin"]).args(crate::ytdlp::net_args(f)).args(["-ss", &((n(&v, "duration") * 0.3).min(60.0) as i64).to_string(), "-i", s(f, "url")]);
            let p = proc::Proc::spawn(c.args(["-t", "10", "-vn", "-ac", "2", "-b:a", "128k", "-f", "mp3", "pipe:1"]).stdin(std::process::Stdio::null())).map_err(|e| e.to_string())?;
            let q = p.clone(); std::thread::spawn(move || for i in 0..=300 { if !q.running() { break; } if i == 300 { q.kill(); } std::thread::sleep(Duration::from_millis(100)); });
            let (_, out, err) = p.output(); if out.len() < 4000 { return Err(err.trim().lines().last().unwrap_or("aucun son").into()); }
            Ok(data_uri(&out, "audio/mpeg"))
        };
        match get() {
            Ok(x) => { let mut i = self.infos.lock().unwrap(); i.heard.push_front((url.into(), x.clone())); i.heard.truncate(12); json!({"ok": true, "sound": x}) }
            Err(e) => { logs::info!("Écoute impossible : {e}"); self.forget(url); json!({"ok": false, "text": self.t("listen_fail")}) }
        }
    }

    // ── Playlists et images de la vidéo ─────────────────────────────────────

    /// Le numéro d'un titre est sa place dans la playlist (1 = premier).
    fn remember_list(&self, url: &str, all: &[Value]) {
        let l = all.iter().enumerate().filter(|(_, e)| !e.is_null()).map(|(i, e)| json!({"i": i + 1, "title": match first(e, &["title", "url"]) { "" => "?", t => t }, "duration": n(e, "duration") as i64})).collect::<Vec<_>>();
        let mut i = self.infos.lock().unwrap(); let k = cache_key(url); i.lists.retain(|x| x.0 != k); i.lists.push_front((k, json!(l))); i.lists.truncate(10);
    }
    pub fn playlist_items(&self, url: &str) -> Value {
        let k = cache_key(url); let find = || self.infos.lock().unwrap().lists.iter().find(|l| l.0 == k).map(|l| l.1.clone());
        find().or_else(|| { self.fetch_info(url); find() }).unwrap_or(json!([]))
    }
    /// Une planche d'images, toujours à sa taille complète (la dernière est souvent coupée par YouTube).
    pub fn film_sheet(&self, url: &str, number: i64) -> Value {
        let f = self.cached(url)["film"].clone(); let Some(u) = usize::try_from(number).ok().and_then(|i| list(&f, "sheets").get(i)).and_then(Value::as_str) else { return json!("") };
        let get = || -> Result<String, String> {
            let raw = http::get(u, &[], 8)?; let im = image::load_from_memory(&raw).map_err(|e| e.to_string())?;
            let full = ((n(&f, "w") * n(&f, "cols")) as u32, (n(&f, "h") * n(&f, "rows")) as u32); if (im.width(), im.height()) == full { return Ok(data_uri(&raw, "image/jpeg")); }
            let mut page = image::RgbImage::new(full.0, full.1); image::imageops::replace(&mut page, &im.to_rgb8(), 0, 0); Ok(data_uri(&media_edit::jpeg(&page.into(), 85)?, "image/jpeg"))
        };
        json!(get().unwrap_or_else(|e| { logs::info!("Images de la vidéo indisponibles : {e}"); String::new() }))
    }
}
