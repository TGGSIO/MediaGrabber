//! Retouches d'un fichier reçu avec ffmpeg : sous-titres, chapitres, miniature, volume, titre et artiste. Un échec laisse le fichier intact.

use crate::js::*;
use crate::utils::{self, re};
use crate::{paths, proc};
use id3::frame::{Content, Lyrics, Picture, PictureType};
use id3::{Tag, TagLike, Version};
use image::codecs::jpeg::JpegEncoder;
use image::imageops::FilterType;
use std::path::PathBuf;
use std::sync::{Arc, Mutex};

pub type Res<T> = Result<T, String>;
fn e(x: impl std::fmt::Display) -> String { x.to_string() }

/// Les ffmpeg en cours : « Annuler » les arrête.
static ACTIVE: Mutex<Vec<Arc<proc::Proc>>> = Mutex::new(vec![]);
pub fn stop_all() { for p in ACTIVE.lock().unwrap().drain(..) { p.kill(); } }

pub fn ffmpeg<S: AsRef<std::ffi::OsStr>>(args: &[S]) -> Res<String> {
    let p = proc::Proc::spawn(proc::command(paths::ffmpeg()).args(["-hide_banner", "-nostdin", "-nostats", "-y"]).args(args).stdin(std::process::Stdio::null())).map_err(e)?;
    { let mut l = ACTIVE.lock().unwrap(); l.retain(|p| p.running()); l.push(p.clone()); }
    let (code, _, err) = p.output();
    if code != 0 { return Err(err.trim().lines().last().unwrap_or("ffmpeg").to_string()); }
    Ok(err)
}
/// Ce que ffmpeg dit d'un fichier (« ffmpeg -i » seul finit toujours en erreur : c'est normal).
pub fn probe(path: &str) -> String { proc::run(proc::command(paths::ffmpeg()).args(["-hide_banner", "-i", path])).map(|r| r.2).unwrap_or_default() }
pub fn length(path: &str) -> f64 { re!(r"Duration: (\d+:\d+:[\d.]+)").captures(&probe(path)).map_or(0.0, |m| seconds(&m[1])) }

/// Refait le fichier à côté, puis prend sa place seulement si tout s'est bien passé.
fn rewrite(path: &str, args: &[&str]) -> Res<()> {
    let (stem, ext) = utils::split_ext(path); let new = format!("{stem}.mg{ext}");
    let r = ffmpeg(&[args, &[new.as_str()]].concat()).and_then(|_| std::fs::rename(&new, path).map_err(e));
    if r.is_err() { let _ = std::fs::remove_file(&new); }
    r
}

/// Fichier provisoire, effacé quand on n'en a plus besoin.
pub struct Temp(pub PathBuf);
impl Temp {
    pub fn new(ext: &str) -> Temp {
        static N: std::sync::atomic::AtomicU64 = std::sync::atomic::AtomicU64::new(0);
        Temp(std::env::temp_dir().join(format!("mg_{}_{}{ext}", std::process::id(), N.fetch_add(1, std::sync::atomic::Ordering::Relaxed))))
    }
    pub fn with(ext: &str, text: &str) -> Res<Temp> { let t = Temp::new(ext); std::fs::write(&t.0, text).map_err(e)?; Ok(t) }
    pub fn path(&self) -> String { self.0.to_string_lossy().into_owned() }
}
impl Drop for Temp { fn drop(&mut self) { let _ = std::fs::remove_file(&self.0); } }

// ── Sous-titres et chapitres ────────────────────────────────────────────────

/// Passages retirés d'une vidéo : [(début, fin)], dans l'ordre et sans se toucher.
pub type Cuts = [(f64, f64)];
/// Où se retrouve ce moment une fois les passages retirés.
pub fn after(t: f64, cuts: &Cuts) -> f64 { t - cuts.iter().map(|(a, z)| (t.min(*z) - a).max(0.0)).sum::<f64>() }

pub fn chapter_text(chapters: &[Value], cuts: &Cuts) -> String {
    let mut out = String::from(";FFMETADATA1\n");
    for c in chapters {
        let (Some(a), Some(z)) = (c.get("start_time").and_then(Value::as_f64), c.get("end_time").and_then(Value::as_f64)) else { continue };
        let (a, z) = (after(a, cuts), after(z, cuts)); if z <= a { continue; }
        let title = re!(r"([=;#\\\n])").replace_all(s(c, "title"), r"\$1");
        out += &format!("[CHAPTER]\nTIMEBASE=1/1000\nSTART={}\nEND={}\ntitle={title}\n", (a * 1000.0) as i64, (z * 1000.0) as i64);
    }
    out
}

fn seconds(t: &str) -> f64 { t.replace(',', ".").split(':').fold(0.0, |a, p| a * 60.0 + p.parse::<f64>().unwrap_or(0.0)) }
fn stamp(t: f64) -> String { let ms = (t * 1000.0).round() as i64; format!("{:02}:{:02}:{:02},{:03}", ms / 3600000, ms / 60000 % 60, ms / 1000 % 60, ms % 1000) }

type Cue = (f64, f64, Vec<String>);
fn read_cues(text: &str) -> Vec<Cue> {
    let text = text.replace('\r', ""); let marks: Vec<_> = re!(r"(?m)^\d+\n([\d:,]+) --> ([\d:,]+).*\n").captures_iter(&text).collect();
    marks.iter().enumerate().map(|(i, m)| {
        let end = marks.get(i + 1).map_or(text.len(), |x| x.get(0).unwrap().start());
        (seconds(&m[1]), seconds(&m[2]), text[m.get(0).unwrap().end()..end].lines().map(str::trim).filter(|l| !l.is_empty()).map(String::from).collect())
    }).collect()
}
/// Les sous-titres automatiques de YouTube défilent : chaque ligne y est écrite deux ou trois fois. Une seule suffit.
fn unrolled(cues: Vec<Cue>) -> Vec<Cue> {
    let flashes = cues.iter().filter(|c| c.1 - c.0 <= 0.02).count();
    if flashes < cues.len().div_ceil(4) { return cues; }
    let (mut out, mut before): (Vec<Cue>, Vec<String>) = (vec![], vec![]);
    for (a, z, lines) in cues {
        let new = if !before.is_empty() && lines.first() == before.last() { lines[1..].to_vec() } else { lines.clone() };
        if !lines.is_empty() { before = lines; }
        if !new.is_empty() && z - a > 0.02 { out.push((a, z, new)); }
    }
    out
}
/// Lignes répétées retirées ; pour un extrait, seulement ses sous-titres, à partir de zéro.
fn tidy_cues(cues: Vec<Cue>, clip: Option<(f64, Option<f64>)>, cuts: &Cuts) -> Vec<Cue> {
    let cues = unrolled(cues);
    if let Some((start, end)) = clip {
        let last = end.map_or(f64::INFINITY, |z| z - start);
        return cues.into_iter().filter(|c| c.1 > start && c.0 - start < last).map(|(a, z, l)| ((a - start).max(0.0), (z - start).min(last), l)).collect();
    }
    if cuts.is_empty() { return cues; }
    cues.into_iter().map(|(a, z, l)| (after(a, cuts), after(z, cuts), l)).filter(|c| c.1 - c.0 > 0.02).collect()
}
fn tidy_subtitles(sub: &str, clip: Option<(f64, Option<f64>)>, cuts: &Cuts) -> Res<Option<Temp>> {
    let out = Temp::new(".srt"); ffmpeg(&["-i", sub, &out.path()])?;
    let cues = tidy_cues(read_cues(&std::fs::read_to_string(&out.0).map_err(e)?), clip, cuts);
    if cues.is_empty() { return Ok(None); }
    let text: String = cues.iter().enumerate().map(|(i, (a, z, l))| format!("{}\n{} --> {}\n{}\n\n", i + 1, stamp(*a), stamp(*z), l.join("\n"))).collect();
    std::fs::write(&out.0, text).map_err(e)?; Ok(Some(out))
}

/// Met un sous-titre (langue sur 3 lettres, fichier) et les chapitres dans un MP4.
pub fn put_inside(path: &str, sub: Option<(&str, &str)>, chapters: &[Value], clip: Option<(f64, Option<f64>)>, cuts: &Cuts) -> Res<()> {
    let srt = match sub { Some((_, f)) => tidy_subtitles(f, clip, cuts)?, None => None };
    if srt.is_none() && chapters.is_empty() { return Ok(()); }          // personne ne parle dans cet extrait
    let meta = if chapters.is_empty() { None } else { Some(Temp::with(".txt", &chapter_text(chapters, cuts))?) };
    let (mut args, mut maps): (Vec<String>, Vec<String>) = (vec!["-i".into(), path.into()], ["-map", "0:v", "-map", "0:a?"].map(String::from).to_vec());
    if let Some(t) = &srt { args.extend(["-i".into(), t.path()]); maps.extend(["-map".into(), "1:s:0".into(), "-metadata:s:s:0".into(), format!("language={}", sub.unwrap().0)]); }
    if let Some(t) = &meta { args.extend(["-f".into(), "ffmetadata".into(), "-i".into(), t.path()]); maps.extend(["-map_chapters".into(), if srt.is_some() { "2" } else { "1" }.into()]); }
    args.extend(maps); args.extend(["-map_metadata", "0", "-c", "copy", "-c:s", "mov_text", "-movflags", "+faststart"].map(String::from));
    rewrite(path, &args.iter().map(String::as_str).collect::<Vec<_>>())
}

/// Retire des passages sans refaire l'image.
pub fn cut_out(path: &str, cuts: &Cuts) -> Res<()> {
    let file = path.replace('\'', r"'\''"); let mut list = String::from("ffconcat version 1.0\n"); let mut from = 0.0;
    for (a, z) in cuts { if *a > from { list += &format!("file 'file:{file}'\ninpoint {from:.6}\noutpoint {a:.6}\n"); } from = *z; }
    if from < length(path) - 0.05 { list += &format!("file 'file:{file}'\ninpoint {from:.6}\n"); }
    let t = Temp::with(".concat", &list)?;
    rewrite(path, &["-f", "concat", "-safe", "0", "-i", &t.path(), "-c", "copy", "-map", "0", "-dn", "-ignore_unknown"])
}

// ── Images ──────────────────────────────────────────────────────────────────

pub fn jpeg(im: &image::DynamicImage, quality: u8) -> Res<Vec<u8>> {
    let mut out = vec![]; JpegEncoder::new_with_quality(&mut out, quality).encode_image(&im.to_rgb8()).map_err(e)?; Ok(out)
}
/// En JPEG, réduite pour tenir dans la place donnée, jamais agrandie.
pub fn as_jpeg(raw: &[u8], w: u32, h: u32, quality: u8) -> Res<Vec<u8>> {
    let im = image::load_from_memory(raw).map_err(e)?;
    jpeg(&if im.width() > w || im.height() > h { im.resize(w, h, FilterType::Lanczos3) } else { im }, quality)
}

// ── Volume ──────────────────────────────────────────────────────────────────

/// Le filtre ffmpeg qui amène cette chanson au volume des sites de musique (-14 LUFS), ou None s'il n'y a rien à faire.
pub fn level_filter(path: &str) -> Res<Option<String>> {
    let text = ffmpeg(&["-i", path, "-map", "0:a:0", "-af", "ebur128=framelog=quiet", "-f", "null", "-"])?;
    let Some(i) = re!(r"\bI:\s+(-?[\d.]+) LUFS").captures_iter(&text).last().and_then(|m| m[1].parse::<f64>().ok()).filter(|i| *i >= -50.0) else { return Ok(None) };
    let gain = (-14.0 - i).clamp(-20.0, 12.0);
    if gain.abs() < 0.5 { return Ok(None); }
    Ok(Some(format!("volume={gain:.2}dB{}", if gain > 0.0 { ",alimiter=limit=0.89:level=disabled" } else { "" })))       // une chanson montée ne doit pas saturer
}
/// Même volume, pour un MP3 déjà terminé. Infos, pochette et paroles sont gardées.
pub fn level_mp3(path: &str) -> Res<()> {
    let Some(af) = level_filter(path)? else { return Ok(()) }; let tags = Tag::read_from_path(path).ok();
    rewrite(path, &["-i", path, "-map", "0:a:0", "-map_metadata", "0", "-c:a", "libmp3lame", "-b:a", "320k", "-af", &af])?;
    if let Some(t) = tags { t.write_to_path(path, Version::Id3v23).map_err(e)?; }
    Ok(())
}

// ── Titre, artiste, pochette, paroles ───────────────────────────────────────

fn is_mp3(p: &str) -> bool { p.to_lowercase().ends_with(".mp3") }
/// Chansons dont on sait changer le titre, l'artiste et la pochette.
pub fn is_song(p: &str) -> bool { is_mp3(p) || p.to_lowercase().ends_with(".m4a") }
fn open(path: &str) -> Res<Tag> { match Tag::read_from_path(path) { Ok(t) => Ok(t), Err(x) if matches!(x.kind, id3::ErrorKind::NoTag) => Ok(Tag::new()), Err(x) => Err(e(x)) } }

pub fn read_tags(path: &str) -> Res<(String, String, Option<Vec<u8>>)> {
    if is_mp3(path) {
        let t = open(path)?; let text = |k: Option<&str>| k.unwrap_or("").replace('\0', ", ");
        return Ok((text(t.title()), text(t.artist()), t.pictures().next().map(|p| p.data.clone())));
    }
    let t = mp4ameta::Tag::read_from_path(path).map_err(e)?;
    Ok((t.title().unwrap_or("").into(), t.artists().collect::<Vec<_>>().join(", "), t.artwork().map(|a| a.data.to_vec())))
}
/// Une case vide efface l'info. Sans nouvelle image, la pochette reste.
pub fn write_tags(path: &str, title: &str, artist: &str, cover: Option<&[u8]>) -> Res<()> {
    if is_mp3(path) {
        let mut t = open(path)?;
        if title.is_empty() { t.remove_title() } else { t.set_title(title) }
        if artist.is_empty() { t.remove_artist() } else { t.set_artist(artist) }
        if let Some(c) = cover { set_cover(&mut t, c); }
        return t.write_to_path(path, Version::Id3v23).map_err(e);
    }
    let mut t = mp4ameta::Tag::read_from_path(path).map_err(e)?;
    if title.is_empty() { t.remove_title() } else { t.set_title(title) }
    if artist.is_empty() { t.remove_artists() } else { t.set_artist(artist) }
    if let Some(c) = cover { t.set_artwork(mp4ameta::Img::jpeg(c.to_vec())); }
    t.write_to_path(path).map_err(e)
}
fn set_cover(t: &mut Tag, jpeg: &[u8]) {
    t.remove_all_pictures();
    t.add_frame(Picture { mime_type: "image/jpeg".into(), picture_type: PictureType::CoverFront, description: "Cover".into(), data: jpeg.to_vec() });
}
/// Miniature dans une vidéo MP4, un M4A ou un MP3, sans refaire le fichier.
pub fn put_cover(path: &str, jpeg: &[u8]) -> Res<()> {
    if is_mp3(path) { let mut t = open(path)?; set_cover(&mut t, jpeg); return t.write_to_path(path, Version::Id3v23).map_err(e); }
    let mut t = mp4ameta::Tag::read_from_path(path).map_err(e)?; t.set_artwork(mp4ameta::Img::jpeg(jpeg.to_vec())); t.write_to_path(path).map_err(e)
}
pub fn put_lyrics(path: &str, text: &str) -> Res<()> {
    let mut t = open(path)?; t.remove_all_lyrics(); t.add_frame(Lyrics { lang: "und".into(), description: String::new(), text: text.into() });
    t.write_to_path(path, Version::Id3v23).map_err(e)
}
/// Un MP3 que spotDL n'a pas fini : ffmpeg y a mis sa marque, mais le titre, écrit en dernier, manque.
pub fn unfinished(path: &str) -> bool {
    if std::fs::metadata(path).is_ok_and(|m| m.len() == 0) { return true; }
    let Ok(t) = Tag::read_from_path(path) else { return false };
    t.get("TSSE").is_some_and(|f| matches!(f.content(), Content::Text(x) if x.starts_with("Lavf"))) && t.title().is_none()
}

#[cfg(test)]
mod tests {
    use super::*;
    fn cue(a: f64, z: f64, l: &[&str]) -> Cue { (a, z, l.iter().map(|s| s.to_string()).collect()) }

    #[test] fn moments_apres_coupe() {
        let cuts = [(10.0, 20.0), (30.0, 35.0)];
        assert_eq!([5.0, 10.0, 15.0, 20.0, 25.0, 40.0].map(|t| after(t, &cuts)), [5.0, 10.0, 10.0, 10.0, 15.0, 25.0]);
    }
    #[test] fn sous_titres_qui_defilent() {
        let c = vec![cue(0.0, 2.0, &["un"]), cue(2.0, 2.01, &["un"]), cue(2.01, 4.0, &["un", "deux"]), cue(4.0, 4.01, &["deux"]), cue(4.01, 6.0, &["deux", "trois"])];
        let r = unrolled(c); assert_eq!(r.iter().map(|c| c.2.join("|")).collect::<Vec<_>>(), ["un", "deux", "trois"]);
    }
    #[test] fn sous_titres_d_un_extrait() {
        let r = tidy_cues(vec![cue(0.0, 2.0, &["a"]), cue(4.0, 8.0, &["b"]), cue(9.0, 12.0, &["c"]), cue(20.0, 21.0, &["d"])], Some((5.0, Some(10.0))), &[]);
        assert_eq!(r, vec![cue(0.0, 3.0, &["b"]), cue(4.0, 5.0, &["c"])]);
    }
    #[test] fn lecture_des_sous_titres() {
        assert_eq!(read_cues("1\r\n00:00:01,500 --> 00:00:03,000\r\nBonjour\r\ntoi\r\n\r\n2\n00:01:00,000 --> 00:01:02,000\nFin\n"), vec![cue(1.5, 3.0, &["Bonjour", "toi"]), cue(60.0, 62.0, &["Fin"])]);
        assert_eq!(stamp(3723.0456), "01:02:03,046");
    }
    /// Sur de vrais fichiers, fabriqués par ffmpeg.
    #[test] fn retouches_reelles() {
        let d = std::env::temp_dir().join("mg essai é'100%"); let _ = std::fs::remove_dir_all(&d); std::fs::create_dir_all(&d).unwrap(); let f = |x: &str| d.join(x).to_string_lossy().into_owned();
        let (v, m, a) = (f("v.mp4"), f("m.mp3"), f("a.m4a"));
        ffmpeg(&["-f", "lavfi", "-i", "testsrc=d=12:s=320x240:r=10", "-f", "lavfi", "-i", "sine=d=12", "-g", "10", "-pix_fmt", "yuv420p", &v]).unwrap();
        ffmpeg(&["-f", "lavfi", "-i", "sine=d=3", "-metadata", "title=vieux", &m]).unwrap(); ffmpeg(&["-f", "lavfi", "-i", "sine=d=3", &a]).unwrap();
        cut_out(&v, &[(0.0, 2.0), (5.0, 8.0)]).unwrap(); assert!((length(&v) - 7.0).abs() < 1.2, "{}", length(&v));
        let srt = f("s.srt"); std::fs::write(&srt, "1\n00:00:01,000 --> 00:00:02,000\nBonjour\n\n").unwrap();
        put_inside(&v, Some(("fra", &srt)), &[json!({"start_time": 0, "end_time": 3, "title": "Un=1"}), json!({"start_time": 3, "end_time": 6, "title": "Deux"})], None, &[]).unwrap();
        let mut im = vec![]; image::DynamicImage::new_rgb8(2000, 1000).write_to(&mut std::io::Cursor::new(&mut im), image::ImageFormat::Png).unwrap();
        let cover = as_jpeg(&im, 1280, 1280, 88).unwrap(); let s = image::load_from_memory(&cover).unwrap(); assert_eq!((s.width(), s.height()), (1280, 640));
        put_cover(&v, &cover).unwrap(); let p = probe(&v);
        for x in ["Subtitle: mov_text", "(fra)", "Un=1", "attached pic", "Video: h264"] { assert!(p.contains(x), "{x} absent :\n{p}"); }
        ffmpeg(&["-v", "error", "-i", &v, "-f", "null", "-"]).unwrap();          // toujours lisible en entier
        for x in [&m, &a] {
            write_tags(x, "Été", "Zoé", Some(&cover)).unwrap(); let r = read_tags(x).unwrap(); assert_eq!((r.0.as_str(), r.1.as_str(), r.2.is_some()), ("Été", "Zoé", true));
            write_tags(x, "", "Zoé", None).unwrap(); let r = read_tags(x).unwrap(); assert_eq!((r.0.as_str(), r.2.is_some()), ("", true));
        }
        put_lyrics(&m, "la la").unwrap(); level_mp3(&m).unwrap(); let t = Tag::read_from_path(&m).unwrap(); assert_eq!(t.lyrics().next().unwrap().text, "la la"); assert!(level_filter(&m).unwrap().is_none());
        std::fs::remove_dir_all(&d).unwrap();
    }
}
