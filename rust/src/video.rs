//! Télécharger une vidéo, une playlist, un extrait ou un direct avec yt-dlp, puis finir le fichier.

use crate::downloads::{Clip, Item};
use crate::engine::{Engine, E};
use crate::i18n::{self, Format};
use crate::js::*;
use crate::proc::Proc;
use crate::utils::{self, norm, split_ext};
use crate::ytdlp::{self, Ask, Fail};
use crate::{http, info, logs, lyrics, media_edit, paths, proc, win};
use sha2::{Digest, Sha256};
use std::collections::{BTreeSet, HashMap, VecDeque};
use std::io::Write;
use std::path::Path;
use std::process::{ChildStdin, Stdio};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Arc, Mutex};
use std::thread::JoinHandle;
use std::time::{Duration, Instant};

const KEPT: &[&str] = &["id", "extractor_key", "webpage_url", "artist", "artists", "creator", "track", "album", "duration"];       // de quoi trouver ses paroles et la reconnaître
const EMPTY: u64 = 1024;       // un extrait pris après la fin de la vidéo ne contient qu'un en-tête

/// Le ffmpeg qui reçoit un extrait ou un direct.
pub struct Live { proc: Arc<Proc>, stdin: Mutex<Option<ChildStdin>>, path: String, since: Instant, kept: AtomicBool, live: bool }
impl Live {
    /// Fin demandée : ffmpeg termine proprement son fichier. S'il attend le réseau, on le coupe : le fichier reste lisible.
    fn keep(&self) {
        if self.kept.swap(true, Ordering::SeqCst) || !self.proc.running() { return; }
        if let Some(i) = self.stdin.lock().unwrap().as_mut() { let _ = i.write_all(b"q").and_then(|_| i.flush()); }
        let p = self.proc.clone(); std::thread::spawn(move || { for _ in 0..120 { if !p.running() { return; } std::thread::sleep(Duration::from_millis(100)); } p.kill(); });
    }
}

/// Un téléchargement en cours.
struct Run<'a> { q: &'a Item, f: &'static Format, everywhere: bool, list: bool, multi: bool, folder: String, select: String, extra: Vec<String>, archive: Option<String>, names: HashMap<String, String>, total: usize, saved: Instant }

/// Travail à côté : si le téléchargement s'arrête, on ne l'attend pas.
fn aside<T: Send + 'static>(f: impl FnOnce() -> T + Send + 'static) -> JoinHandle<T> { std::thread::spawn(f) }
fn archive_id(v: &Value) -> String { format!("{} {}", first(v, &["extractor_key", "ie_key"]).to_lowercase(), s(v, "id")) }
fn last_line(m: &str) -> &str { m.lines().last().unwrap_or("?") }

/// Pochette ou miniature, en JPEG.
pub fn cover(url: &str) -> Option<Vec<u8>> {
    if url.is_empty() { return None; }
    http::get(url, &[], 8).and_then(|r| media_edit::as_jpeg(&r, 1280, 1280, 88)).map_err(|e| logs::info!("Miniature non ajoutée : {e}")).ok()
}

/// Passages sponsorisés signalés par SponsorBlock : (nombre signalé, passages sans chevauchement).
fn sponsors(id: &str, dur: f64) -> Result<(usize, Vec<(f64, f64)>), String> {
    let hash: String = Sha256::digest(id.as_bytes()).iter().map(|b| format!("{b:02x}")).collect();
    let url = format!("https://sponsor.ajay.app/api/skipSegments/{}?{}", &hash[..4], utils::query(&[("service", "YouTube"), ("categories", "[\"sponsor\"]"), ("actionTypes", "[\"skip\"]")]));
    let all = match http::json(&url, &[], 10) { Ok(v) => v, Err(e) if e.contains("404") => return Ok((0, vec![])), Err(e) => return Err(e) };
    Ok(cuts_from(&all, id, dur))
}
fn cuts_from(all: &Value, id: &str, dur: f64) -> (usize, Vec<(f64, f64)>) {
    let mut cuts: Vec<(f64, f64)> = all.as_array().into_iter().flatten().filter(|v| s(v, "videoID") == id).flat_map(|v| list(v, "segments")).filter_map(|x| {
        let (mut a, mut z) = (x["segment"][0].as_f64()?, x["segment"][1].as_f64()?); if (a, z) == (0.0, 0.0) { return None; }
        if a <= 1.0 { a = 0.0; } if dur > 0.0 && dur - z <= 1.0 { z = dur; }
        let theirs = n(x, "videoDuration"); let diff = if theirs > 0.0 { (dur - theirs).abs() } else { 0.0 };       // ancienne version de la vidéo : ses temps seraient faux
        (z > a && (diff < 1.0 || diff < 5.0 && diff / (z - a) < 0.05)).then_some((a, z))
    }).collect();
    let n = cuts.len(); cuts.sort_by(|a, b| a.0.total_cmp(&b.0)); let mut out: Vec<(f64, f64)> = vec![];
    for (a, z) in cuts { match out.last_mut() { Some(l) if a <= l.1 => l.1 = l.1.max(z), _ => out.push((a, z)) } }
    if out.iter().map(|(a, z)| z - a).sum::<f64>() >= dur - 1.0 { return (0, vec![]); }
    (n, out)
}

/// Infos écrites dans une chanson, comme yt-dlp le fait.
fn song_tags(v: &Value) -> Vec<String> {
    let get = |keys: &[&str]| keys.iter().find_map(|k| match v.get(*k)? { Value::Null => None, Value::Array(l) => Some(l.iter().filter_map(Value::as_str).collect::<Vec<_>>().join(", ")), Value::String(t) => Some(t.clone()), x => Some(x.to_string()) }).unwrap_or_default();
    let all: &[(&[&str], &[&str])] = &[(&["title"], &["track", "title"]), (&["date"], &["upload_date"]), (&["description", "synopsis"], &["description"]), (&["purl", "comment"], &["webpage_url"]), (&["track"], &["track_number"]),
        (&["artist"], &["artist", "artists", "creator", "creators", "uploader", "uploader_id"]), (&["composer"], &["composer", "composers"]), (&["genre"], &["genre", "genres", "categories", "tags"]), (&["album"], &["album", "series"]),
        (&["album_artist"], &["album_artist", "album_artists"]), (&["disc"], &["disc_number"])];
    all.iter().flat_map(|(names, keys)| { let t = get(keys).replace('\0', ""); let t = utils::cut(&t, 6000).to_string(); names.iter().filter(|_| !t.is_empty()).flat_map(|k| ["-metadata".to_string(), format!("{k}={t}")]).collect::<Vec<_>>() }).collect()
}

impl Engine {
    pub fn video_run(self: &E, q: &Item) {
        if let Err(f) = self.video(q) { self.ended(f); if self.item(q.id, |q| !q.tracks.is_empty()) == Some(true) { self.history_save(); } }
    }

    fn video(self: &E, q: &Item) -> Result<(), Fail> {
        let f = q.format(); let everywhere = q.everywhere && !f.audio; let list = utils::is_playlist(&q.url) || q.items.is_some();
        let v = self.read(&q.url, true)?; if self.cancel.is_set() { return Err(Fail::Cancel); }
        let several = v.get("entries").is_some(); let mut folder = self.out_folder(); let mut archive = None;
        let name = utils::safe_name(s(&v, "title").trim(), 80);
        if list && !name.is_empty() {
            folder = format!("{}\\{name}", folder.trim_end_matches('\\')); std::fs::create_dir_all(&folder).map_err(|e| e.to_string())?; self.say("log_folder", &[("name", &name)]);
            // Retient ce qui a déjà été reçu : seuls les nouveaux titres sont pris. Supprimer le dossier remet tout à zéro.
            if self.on("playlist_sync") { archive = Some(format!("{folder}\\.mediagrabber_archive.txt")); }
        }
        if let Some(i) = &q.items { self.say("log_picked", &[("n", &i.len().to_string())]); }
        let lang = q.lang.as_deref(); let usual = lang.map_or_else(|| info::format_for(f, everywhere), |l| info::in_language(f, l, everywhere));
        let clip = q.clip.filter(|_| !list); let youtube = utils::re!(r"(?i)^https?://([\w-]+\.)*(youtube\.com|youtu\.be)/").is_match(&q.url);
        let (select, extra) = if clip.is_some() && youtube { info::clip_stream(f, lang, everywhere) } else { (usual, vec![]) };
        if let Some((a, z)) = clip { self.say("log_clip", &[("start", &info::fmt_time(a, ":")), ("end", &z.map_or_else(|| self.t("log_clip_end"), |z| info::fmt_time(z, ":")))]); }

        let got: BTreeSet<String> = q.tracks.iter().map(|t| s(&t.0, "id").to_string()).collect();
        let known: BTreeSet<String> = archive.as_ref().filter(|_| q.items.is_none()).and_then(|a| std::fs::read_to_string(a).ok()).map(|t| t.lines().map(String::from).collect()).unwrap_or_default();
        let mut todo: VecDeque<Value> = if !several { [(*v).clone()].into() } else {
            crate::js::list(&v, "entries").iter().enumerate().filter(|(i, e)| !e.is_null() && q.items.as_ref().is_none_or(|l| l.contains(&(*i as i64 + 1))) && !got.contains(s(e, "id")) && !known.contains(&archive_id(e))).map(|(_, e)| e.clone()).collect() };
        let mut r = Run { q, f, everywhere, list, multi: list || several && todo.len() > 1, folder, select, extra, archive, names: HashMap::new(), total: todo.len() + got.len(), saved: Instant::now() - Duration::from_secs(60) };
        let (mut skipped, mut error) = (0, String::new()); let mut ahead: Option<(String, JoinHandle<Result<Arc<Value>, String>>)> = None;
        let link = |e: &Value| if e.get("formats").is_some() || !several { String::new() } else { first(e, &["url", "webpage_url"]).to_string() };
        while let Some(e) = todo.pop_front() {
            if self.cancel.is_set() { return Err(Fail::Cancel); }
            let u = link(&e); let read = if u.is_empty() { Ok(Arc::new(e)) } else { match ahead.take() { Some((a, h)) if a == u => h.join().unwrap_or(Err("?".into())), _ => self.read(&u, true) } };
            let done = read.map_err(Fail::Msg).and_then(|v| {
                if v.get("entries").is_some() {          // une chaîne donne ses onglets, qui donnent leurs vidéos
                    let l = crate::js::list(&v, "entries"); r.total += l.len().saturating_sub(1);
                    for x in l.iter().rev().filter(|x| !x.is_null() && !known.contains(&archive_id(x))) { todo.push_front(x.clone()); } return Ok(());
                }
                if let Some(u) = todo.front().map(&link).filter(|u| !u.is_empty()) { let (me, x) = (self.clone(), u.clone()); ahead = Some((u, aside(move || me.read(&x, true)))); }       // la suivante est lue pendant que celle-ci arrive
                self.one(&mut r, v)
            });
            match done {
                Err(Fail::Msg(m)) if r.multi && !self.cancel.is_set() => { skipped += 1; self.say("log_skip", &[("msg", utils::cut(last_line(&m), 90))]); error = m; }
                x => x?,
            }
        }
        if self.cancel.is_set() && r.multi { return Err(Fail::Cancel); }

        let title = if s(&v, "title").is_empty() { if several { "Playlist" } else { "?" } } else { s(&v, "title") }; let total = r.total.to_string();
        if several { self.say("log_playlist", &[("n", &total)]); } else { self.log(title); }
        let tracks = self.item(q.id, |q| q.tracks.clone()).unwrap_or_default();
        if tracks.is_empty() {
            if r.archive.is_some() && several && skipped == 0 { self.up_to_date(&r.folder); } else { self.fail(&self.t("log_no_file"), &self.hint(&error)); }
            return Ok(());
        }
        if f.audio && self.on("lyrics") { self.status(&self.t("w_lyrics"), "work"); for (e, p) in &tracks { if self.cancel.is_set() { break; } self.song_lyrics(e, p); } }
        self.say("log_saved", &[("folder", &r.folder)]); if skipped > 0 && list { self.say("log_skipped_n", &[("n", &skipped.to_string()), ("total", &total)]); }
        self.status(&self.t("st_done"), "ok"); self.progress(json!({"value": 1.0, "speed": 0, "eta": null})); self.finish_ok(&r.folder, tracks.iter().map(|t| t.1.clone()).collect());
        if !list { self.history_add(title, &q.url, &q.label, &r.folder, tracks.iter().map(|(e, p)| (utils::file_name(p), json!(ytdlp::video_id(e, everywhere)))).collect::<Map<_, _>>().into()); }
        self.history_save(); self.host.notify(crate::NAME, &format!("{}\n{}", self.t("notif_done"), utils::cut(title, 60))); Ok(())
    }
    pub fn up_to_date(&self, folder: &str) { self.say("log_uptodate", &[]); self.status(&self.t("log_uptodate"), "ok"); self.progress(json!({"value": 1.0})); self.finish_ok(folder, vec![]); }

    /// Paroles, seulement si YouTube connaît l'artiste et le titre (YouTube Music, chaînes « - Topic »).
    fn song_lyrics(&self, e: &Value, path: &str) {
        let artist = match s(e, "artist") { "" => e["artists"][0].as_str().unwrap_or(s(e, "creator")), a => a };
        if artist.is_empty() || s(e, "track").is_empty() { return; }
        self.say(if lyrics::add(path, artist, s(e, "track"), s(e, "album"), n(e, "duration")) { "log_lyrics_ok" } else { "log_lyrics_none" }, &[]);
    }

    /// Une vidéo, du choix du nom au fichier terminé.
    fn one(self: &E, r: &mut Run, mut v: Arc<Value>) -> Result<(), Fail> {
        let (q, f) = (r.q, r.f); let clip = q.clip.filter(|_| !r.list); let live = b(&v, "is_live"); let dur = n(&v, "duration"); let bar = !r.list;
        if clip.is_some_and(|c| dur > 0.0 && c.0 >= dur) { return Err(Fail::Msg(self.t("clip_invalid"))); }
        let parts = info::pick(&v, &r.select); let temp = self.item(q.id, |q| q.temp.clone()).unwrap_or_default();
        self.room(&r.folder, info::space_needed(&parts, dur, f, clip), &temp)?;
        if q.lang.as_ref().is_some_and(|l| !parts.iter().any(|p| s(p, "language") == l)) { self.say("log_lang_no", &[]); }
        if r.everywhere && clip.is_none() && bar && !info::reads_everywhere(&parts) { self.say("log_plays_no", &[]); }
        let mode = self.sub_mode(); let sub = if mode == "none" || f.audio { None } else { let x = info::subtitles(&v, &self.sub_lang(), mode == "auto"); if x.is_none() && bar { self.say("log_subs_no", &[]); } x };
        let mut title = match first(&v, &["title", "id"]) { "" => "video".into(), t => t.to_string() };
        if live { title += &chrono::Local::now().format(":%S").to_string(); }        // relancé dans la même minute : un autre fichier
        if !bar { self.status(&title, "work"); }

        let ext = if f.audio { f.ext } else if parts.len() == 1 && !live && clip.is_none() && !s(parts[0], "ext").is_empty() { s(parts[0], "ext") } else { "mp4" };
        let vid = ytdlp::video_id(&v, r.everywhere); let (path, raw) = self.pick_name(r, &title, clip, ext, &vid, &temp);
        let kept: Value = KEPT.iter().map(|k| (k.to_string(), v.get(*k).cloned().unwrap_or_default())).collect::<Map<_, _>>().into();
        if Path::new(&path).exists() { self.received(r, kept, path); return Ok(()); }         // déjà là, reconnu par l'historique

        // Pendant que la vidéo arrive : miniature, sous-titres et passages sponsorisés
        let pic = { let u = s(&v, "thumbnail").to_string(); let wanted = f.ext != "wav"; aside(move || if wanted { cover(&u) } else { None }) };
        let sub = sub.map(|x| { let (me, v, base) = (self.clone(), v.clone(), split_ext(&path).0.to_string()); aside(move || me.subtitle(&v, &x, &base)) });
        let ads = (self.on("skip_sponsors") && clip.is_none() && !live && s(&v, "extractor_key") == "Youtube").then(|| { let id = s(&v, "id").to_string(); aside(move || sponsors(&id, dur)) });

        let base = if f.audio { raw } else { split_ext(&path).0.to_string() };
        let mut file = if live || clip.is_some() {
            let out = if live { format!("{base}.mp4.part") } else if f.audio { format!("{base}.mka") } else { format!("{path}.part") }; self.note_files(q.id, std::slice::from_ref(&out));
            self.status(&self.t(if live { "w_live" } else { "w_download" }), "work");
            match self.record(r, &info::pick(&v, &r.select), dur, clip, live, &out) {
                Err(Fail::Msg(m)) if !live && !self.cancel.is_set() => {             // liens périmés ou refusés : une visite neuve
                    logs::info!("Extrait refusé, nouvel essai : {m}"); self.forget(&q.url); v = self.read(&q.url, true)?; self.record(r, &info::pick(&v, &r.select), dur, clip, live, &out)?; }
                x => x?,
            }
            if clip.is_some() && std::fs::metadata(&out).map_or(0, |m| m.len()) < EMPTY { let _ = std::fs::remove_file(&out); return Err(Fail::Msg(self.t("clip_invalid"))); }
            if live && !f.audio { self.status(&self.t("w_finish"), "work"); media_edit::ffmpeg(&["-i", &out, "-map", "0", "-dn", "-ignore_unknown", "-c", "copy", "-bsf:a", "aac_adtstoasc", "-movflags", "+faststart", "-f", "mp4", &path])?; let _ = std::fs::remove_file(&out); path.clone() }
            else if f.audio { out } else { std::fs::rename(&out, &path).map_err(|e| e.to_string())?; path.clone() }
        } else { self.receive(r, &v, &base)? };

        // Finitions. Rien de tout ça ne peut faire perdre la vidéo.
        if bar { self.status(&self.t(if f.audio { "w_audio" } else { "w_finish" }), "work"); self.progress(json!({"value": if f.audio { Value::Null } else { json!(1.0) }, "speed": 0, "eta": null})); }
        let mut cuts = vec![];
        match ads.map(|a| a.join().unwrap_or(Err("?".into()))) {
            Some(Err(e)) => { logs::info!("SponsorBlock : {e}"); self.say("log_sponsor_no", &[]); }
            Some(Ok((n, c))) if n > 0 => match media_edit::cut_out(&file, &c) {
                Ok(_) => { cuts = c; self.say("log_sponsor", &[("n", &n.to_string())]); }
                Err(e) => { if self.cancel.is_set() && f.audio { return Err(Fail::Cancel); } logs::error!("Coupe des passages sponsorisés : {e}"); self.say("log_sponsor_fail", &[]); }
            },
            _ => {}
        }
        if f.audio {
            self.to_audio(&file, &path, f, &v, if clip.is_some() { &[] } else { list(&v, "chapters") }, &cuts)?; let _ = std::fs::remove_file(&file); file = path;
        } else if file.to_lowercase().ends_with(".mp4") {
            let lang3 = i18n::lang3(&self.sub_lang()); let srt = sub.and_then(|h| h.join().ok().flatten()); let chapters = if self.on("keep_chapters") && clip.is_none() { list(&v, "chapters") } else { &[] };
            if let Err(e) = media_edit::put_inside(&file, srt.as_deref().map(|f| (lang3, f)), chapters, clip, &cuts) { logs::error!("Sous-titres et chapitres dans la vidéo : {e}"); if srt.is_some() { self.say("log_subs_beside", &[]); } }
        }
        if let Some(j) = pic.join().ok().flatten().filter(|_| media_edit::is_song(&file) || file.to_lowercase().ends_with(".mp4")) { if let Err(e) = media_edit::put_cover(&file, &j) { logs::info!("Miniature non ajoutée : {e}"); } }
        self.received(r, kept, file); Ok(())
    }

    /// (fichier final, nom provisoire du son). Jamais le fichier d'une autre vidéo, ni la même dans une autre qualité, ni un fichier de l'utilisateur : « titre (2) » dans ce cas.
    fn pick_name(&self, r: &mut Run, title: &str, clip: Clip, ext: &str, vid: &str, temp: &BTreeSet<String>) -> (String, String) {
        let mut name = utils::title_name(title); if let Some(l) = &r.q.lang { name += &format!(" [{l}]"); }
        if let Some((a, z)) = clip { name += &format!(" [{}-{}]", info::fmt_time(a, "."), z.map_or("fin".into(), |z| info::fmt_time(z, "."))); }
        // Morceaux d'un autre téléchargement en pause, au même titre : les reprendre mélangerait les deux vidéos
        let others: BTreeSet<String> = self.dl.lock().unwrap().queue.iter().filter(|q| q.id != r.q.id && q.status != "done").flat_map(|q| q.temp.iter().filter(|p| p.ends_with(".part")).map(|p| utils::stem(p))).collect();
        let folder = r.folder.trim_end_matches('\\'); let base = |n: usize| format!("{folder}\\{name}{}", if n > 1 { format!(" ({n})") } else { String::new() });
        let mut n = 1;
        let path = loop {
            let p = format!("{}.{ext}", base(n)); n += 1;
            match r.names.get(&norm(&p)) { Some(v) if v == vid => break p, Some(_) => continue, None => {} }
            if !r.f.audio && others.contains(&norm(split_ext(&p).0)) { continue; }
            if !Path::new(&p).exists() || self.same_file(&p, vid, &r.q.label) { break p; }
        };
        r.names.insert(norm(&path), vid.into()); if !r.f.audio { return (path, String::new()); }
        // Le son sort d'un fichier effacé ensuite : il porte un nom que personne d'autre n'utilise
        let there: Vec<String> = std::fs::read_dir(&r.folder).into_iter().flatten().flatten().map(|e| norm(&e.path().to_string_lossy())).collect(); let mine: BTreeSet<String> = temp.iter().map(|p| norm(p)).collect();
        let stem = split_ext(&path).0;
        let raw = (1..).map(|n| format!("{stem}.son{}", if n > 1 { n.to_string() } else { String::new() })).find(|b| { let k = norm(b); !others.contains(&k) && !there.iter().any(|f| f.starts_with(&format!("{k}.")) && !mine.contains(f) && !mine.iter().any(|m| f.starts_with(m.as_str()))) }).unwrap();
        (path, raw)
    }

    /// Réception par yt-dlp, avec la barre d'avancement.
    fn receive(&self, r: &Run, v: &Value, base: &str) -> Result<String, Fail> {
        let (q, f) = (r.q, r.f); let i = self.item(q.id, |q| q.tracks.len()).unwrap_or(0); let several = r.multi;
        let expected = if several { 0.0 } else { info::estimate(&info::quality(v), f.key, r.everywhere).1 as f64 * f64::from(u8::from(!f.audio)) }; let mut best: f64 = 0.0;
        self.fetch(&Ask { url: first(v, &["webpage_url", "original_url", "url"]), info: Some(v), select: &r.select, base, video: !f.audio }, &mut |st| {
            if !st.post.is_empty() { if !r.list { self.status(&self.t(if st.post == "Merger" { "w_assemble" } else { "w_finish" }), "work"); self.progress(json!({"value": 1.0, "speed": 0, "eta": null})); } return Ok(()); }
            self.note_files(q.id, &st.files.iter().filter(|p| f.audio || p.ends_with(".part") || utils::re!(r"\.f[\w-]+\.\w+$").is_match(p)).cloned().collect::<Vec<_>>());
            if st.finished { return Ok(()); }
            let total = if st.total > 0.0 { st.total.max(expected) } else { 0.0 }; if total > 0.0 { best = best.max((st.done / total).min(1.0)); }       // la barre ne recule jamais
            let value = if total > 0.0 || r.list { json!(((i as f64 + best) / if several { r.total.max(1) as f64 } else { 1.0 }).min(1.0)) } else { Value::Null };
            if !r.list { self.status(&self.t("w_download"), "work"); }
            self.progress(json!({"value": value, "done": st.done, "total": total, "speed": st.speed, "eta": if st.speed > 0.0 && total > 0.0 && !r.list { json!((total - st.done).max(0.0) / st.speed) } else { Value::Null },
                "index": if r.list { i + 1 } else { 0 }, "count": if r.list { r.total } else { 0 }})); Ok(())
        }).map(|x| x.0)
    }

    /// Un élément terminé : il compte même si on annule la suite.
    fn received(&self, r: &mut Run, kept: Value, file: String) {
        let id = ytdlp::video_id(&kept, r.everywhere); let name = utils::file_name(&file); let line = archive_id(&kept);
        let n = self.item(r.q.id, |q| { q.temp.clear(); q.tracks.push((kept, file)); q.tracks.len() }).unwrap_or(1);
        if let Some(a) = &r.archive {
            let known = std::fs::read_to_string(a).unwrap_or_default();
            if !known.lines().any(|l| l == line) { if let Ok(mut o) = std::fs::OpenOptions::new().create(true).append(true).open(a) { let _ = writeln!(o, "{line}"); } win::hide(a); }
        }
        if !r.list { return; }
        let song = split_ext(&name).0.to_string(); self.history_add(&song, &r.q.url, &r.q.label, &r.folder, json!({name.as_str(): id}));
        if r.saved.elapsed().as_secs() >= 10 { r.saved = Instant::now(); self.history_save(); }
        if n == 1 || n % 10 == 0 { self.log(&format!("{n}. {}", utils::cut(&song, 70))); }
    }

    /// Le fichier de sous-titres, écrit à côté de la vidéo. Un refus (429…) ne fait jamais perdre la vidéo.
    fn subtitle(&self, v: &Value, x: &info::Subs, base: &str) -> Option<String> {
        let ext = match s(&x.format, "ext") { "" => "vtt", e => e }; let path = format!("{base}.{}.{ext}", x.code); if Path::new(&path).is_file() { return Some(path); }
        let url = s(&x.format, "url"); let heads: Vec<(&str, &str)> = x.format.get("http_headers").and_then(Value::as_object).into_iter().flatten().filter_map(|(k, v)| Some((k.as_str(), v.as_str()?))).collect();
        let direct = if !s(&x.format, "data").is_empty() { Ok(s(&x.format, "data").as_bytes().to_vec()) } else if s(&x.format, "protocol").contains("m3u8") { Err("m3u8".into()) } else { http::get(url, &heads, 15) };
        match direct { Ok(d) if !d.is_empty() => if std::fs::write(&path, d).is_ok() { return Some(path); }, Ok(_) => {} Err(e) => logs::info!("Sous-titres en direct : {e}") }
        let kind = if x.auto { "--write-auto-subs" } else { "--write-subs" };
        let _ = proc::run(self.ytdlp_cmd().args(["--skip-download", "--no-playlist", kind, "--sub-langs", &x.code, "-o", &format!("{}.%(ext)s", base.replace('%', "%%")), "--", s(v, "webpage_url")]));
        if Path::new(&path).is_file() { return Some(path); }
        self.say("log_subs_no", &[]); None
    }

    // ── Son ─────────────────────────────────────────────────────────────────

    /// Le son reçu, converti en une seule fois : format, volume, infos, chapitres.
    pub fn to_audio(&self, raw: &str, out: &str, f: &Format, v: &Value, chapters: &[Value], cuts: &media_edit::Cuts) -> Result<(), Fail> {
        let level = if self.on("same_volume") { media_edit::level_filter(raw).unwrap_or_else(|e| { logs::error!("Mesure du volume : {e}"); None }) } else { None };
        let mut a: Vec<String> = vec!["-i".into(), raw.into()]; let mut add = |l: &[&str]| a.extend(l.iter().map(|x| x.to_string()));
        let meta = if chapters.is_empty() || f.ext == "wav" { None } else { Some(media_edit::Temp::with(".txt", &media_edit::chapter_text(chapters, cuts))?) };
        if let Some(m) = &meta { add(&["-f", "ffmetadata", "-i", &m.path(), "-map_chapters", "1"]); }
        add(&["-map", "0:a:0", "-vn"]); let rate = format!("{}k", f.quality);
        match f.ext {
            "mp3" => add(&["-acodec", "libmp3lame", "-b:a", &rate, "-write_id3v1", "1", "-id3v2_version", "3"]), "wav" => add(&["-f", "wav"]),
            _ if level.is_some() => add(&["-acodec", "aac", "-b:a", "256k", "-movflags", "+faststart"]),
            _ if media_edit::probe(raw).contains("Audio: aac") => add(&["-acodec", "copy", "-movflags", "+faststart"]),
            _ => add(&["-acodec", "aac", "-q:a", "4.0", "-movflags", "+faststart"]),
        }
        if let Some(l) = &level { add(&["-af", l]); }
        a.extend(song_tags(v)); let tmp = format!("{}.mg.{}", split_ext(out).0, f.ext); a.push(tmp.clone());
        let r = media_edit::ffmpeg(&a).and_then(|_| std::fs::rename(&tmp, out).map_err(|e| e.to_string()));
        if r.is_err() { let _ = std::fs::remove_file(&tmp); } if self.cancel.is_set() && r.is_err() { return Err(Fail::Cancel); } Ok(r?)
    }

    // ── Extraits et directs : c'est ffmpeg qui reçoit ───────────────────────

    fn record(&self, r: &Run, parts: &[&Value], dur: f64, clip: Clip, live: bool, out: &str) -> Result<(), Fail> {
        if parts.is_empty() { return Err(Fail::Msg("Requested format is not available".into())); }
        let mut c = proc::command(paths::ffmpeg()); c.args(["-y", "-hide_banner", "-loglevel", "error"]);
        for p in parts {
            c.args(ytdlp::net_args(p));
            if let Some((a, z)) = clip { if a > 0.0 { c.args(["-ss", &a.to_string()]); } if let Some(z) = z.or(Some(dur).filter(|d| *d > 0.0)) { c.args(["-t", &(z - a).to_string()]); } }
            if live && s(p, "protocol") == "http_dash_segments" { c.arg("-re"); }
            c.args(["-i", s(p, "url")]);
        }
        if parts.len() > 1 { for (i, p) in parts.iter().enumerate() { c.args(["-map", &format!("{i}:{}", n(p, "manifest_stream_number") as i64)]); } }
        if live { c.args(["-c", "copy", "-f", "mpegts"]); } else if r.f.audio { c.args(["-vn", "-c:a", "flac", "-f", "matroska"]); } else { c.args(["-f", "mp4"]).args(&r.extra); }
        let p = self.launch(c.arg(format!("file:{out}")).stdin(Stdio::piped()))?;
        let l = Arc::new(Live { proc: p.clone(), stdin: Mutex::new(p.stdin()), path: out.into(), since: Instant::now(), kept: AtomicBool::new(false), live }); *self.live.lock().unwrap() = Some(l.clone());
        let end = { let p = p.clone(); aside(move || p.output()) }; let (mut tick, mut before) = (0, 0);
        while p.running() {
            if live && tick % 10 == 0 {
                let size = std::fs::File::open(out).and_then(|f| f.metadata()).map_or(0, |m| m.len());
                self.progress(json!({"value": null, "live": !l.kept.load(Ordering::SeqCst), "done": size, "speed": if before > 0 { size.saturating_sub(before) } else { 0 }, "elapsed": l.since.elapsed().as_secs_f64()})); before = size;
            }
            tick += 1; std::thread::sleep(Duration::from_millis(100));
        }
        let (code, _, err) = end.join().unwrap_or((1, vec![], String::new())); self.live.lock().unwrap().take(); if live { self.progress(json!({"live": false, "elapsed": 0, "speed": 0})); }
        if self.cancel.is_set() { if !live { let _ = std::fs::remove_file(out); } return Err(Fail::Cancel); }        // un extrait interrompu ne peut pas être repris
        if code == 0 || l.kept.load(Ordering::SeqCst) { return Ok(()); }
        if live && std::fs::metadata(out).is_ok_and(|m| m.len() > EMPTY) { logs::warning!("Direct coupé : {}", last_line(err.trim())); return Ok(()); }
        Err(Fail::Msg(last_line(err.trim()).into()))
    }
    fn on_air(&self) -> Option<Arc<Live>> { self.live.lock().unwrap().clone().filter(|l| l.live && l.proc.running()) }
    /// « Arrêter et garder » : le direct devient une vidéo normale.
    pub fn live_stop(&self) -> bool {
        let Some(l) = self.on_air() else { return false }; self.status(&self.t("w_finish"), "work"); self.progress(json!({"live": false, "speed": 0})); l.keep(); true
    }
    /// L'app se ferme pendant un direct : ce qui est déjà enregistré reste lisible.
    pub fn live_rescue(&self) {
        let Some(l) = self.on_air() else { return }; self.cancel.set(); l.keep();
        for _ in 0..80 { if !l.proc.running() { break; } std::thread::sleep(Duration::from_millis(50)); } l.proc.kill();
        let whole = l.path.strip_suffix(".part").unwrap_or(&l.path);
        for _ in 0..20 { if std::fs::rename(&l.path, format!("{}.ts", split_ext(whole).0)).is_ok() { return; } std::thread::sleep(Duration::from_millis(50)); }
        logs::warning!("Direct interrompu : {} introuvable", l.path);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn passages_sponsorises() {
        let seg = |a: f64, z: f64, d: f64| json!({"segment": [a, z], "videoDuration": d, "category": "sponsor"});
        let v = json!([{"videoID": "autre", "segments": [seg(1.0, 90.0, 100.0)]}, {"videoID": "x", "segments": [seg(50.0, 60.0, 100.2), seg(0.4, 10.0, 0.0), seg(55.0, 70.0, 100.0), seg(20.0, 30.0, 140.0), seg(95.0, 99.5, 100.0)]}]);
        assert_eq!(cuts_from(&v, "x", 100.0), (4, vec![(0.0, 10.0), (50.0, 70.0), (95.0, 100.0)]));
        assert_eq!(cuts_from(&json!([{"videoID": "x", "segments": [seg(0.0, 100.0, 100.0)]}]), "x", 100.0), (0, vec![]));       // tout serait retiré : on garde la vidéo
    }
    #[test] fn infos_de_chanson() {
        let t = song_tags(&json!({"title": "Vidéo", "track": "Chanson", "artists": ["A", "B"], "webpage_url": "u", "track_number": 3}));
        for x in ["title=Chanson", "artist=A, B", "purl=u", "comment=u", "track=3"] { assert!(t.contains(&x.to_string()), "{x}"); } assert!(!t.iter().any(|x| x.starts_with("album")));
    }
}
