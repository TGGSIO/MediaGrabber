//! Moteur : réglages, événements envoyés à l'écran, liste fermée des actions, démarrage et arrêt.

use crate::convert::Conv;
use crate::downloads::Dl;
use crate::explore::Infos;
use crate::i18n::{self, FORMATS};
use crate::js::*;
use crate::proc::{self, Proc, Stop};
use crate::{logs, paths, storage, utils};
use std::collections::VecDeque;
use std::sync::{Arc, Condvar, Mutex, OnceLock, RwLock};
use std::time::Duration;

pub type E = Arc<Engine>;

/// Services de Windows dont le moteur a besoin. La fenêtre les fournit, les essais en donnent des faux.
pub trait Host: Send + Sync {
    fn pick_files(&self, _title: &str, _types: &[(String, Vec<&str>)], _multiple: bool) -> Vec<String> { vec![] }
    fn pick_folder(&self, _start: &str) -> String { String::new() }
    fn save_file(&self, _name: &str, _types: &[(String, Vec<&str>)]) -> String { String::new() }
    fn clipboard_text(&self) -> String { String::new() }
    fn clipboard_seq(&self) -> u32 { 0 }
    fn set_clipboard(&self, _text: &str) {}
    /// 0 à 1, -1 si inconnu, None pour effacer.
    fn taskbar(&self, _value: Option<f64>) {}
    fn awake(&self, _yes: bool) {}
    fn shutdown(&self) {}
    fn notify(&self, _title: &str, _text: &str) {}
    fn system_dark(&self) -> bool { true }
}

/// États dont seul le dernier compte : inutile d'envoyer les intermédiaires.
const LATEST: &[&str] = &["progress", "queue", "status", "convert", "busy", "update", "history"];
#[derive(Default)]
struct Events { list: VecDeque<(u64, &'static str, Value)>, last: u64 }

pub struct Engine {
    pub host: Box<dyn Host>,
    pub closing: Stop, pub cancel: Stop, pub off_stop: Stop, pub conv_cancel: Stop,
    events: Mutex<Events>, news: Condvar,
    pub config: Mutex<Map<String, Value>>, pub lang: RwLock<String>, ffmpeg: OnceLock<bool>,
    pub history: Mutex<Vec<Value>>, pub infos: Mutex<Infos>, pub dl: Mutex<Dl>, pub conv: Mutex<Conv>,
    /// Programmes du téléchargement en cours : « Annuler » les arrête tous.
    pub procs: Mutex<Vec<Arc<Proc>>>, pub live: Mutex<Option<Arc<crate::video::Live>>>,
    pub update: Mutex<Value>, pub checking: Stop, pub ytdlp: RwLock<Option<(std::path::PathBuf, String)>>, pub share: Mutex<Option<crate::share::Share>>,
}

impl Engine {
    pub fn new(host: Box<dyn Host>) -> E {
        let config = storage::load(&paths::config("config.json")).as_object().cloned().unwrap_or_default();
        let lang = config.get("lang").and_then(Value::as_str).filter(|l| i18n::known(l)).unwrap_or("FR").to_string();
        let list = |f: &str| storage::load(&paths::config(f)).as_array().cloned().unwrap_or_default();
        let e = Arc::new(Engine {
            host, closing: Stop::default(), cancel: Stop::default(), off_stop: Stop::default(), conv_cancel: Stop::default(), events: Default::default(), news: Condvar::new(),
            config: Mutex::new(config), lang: RwLock::new(lang), ffmpeg: OnceLock::new(), history: Mutex::new(list("history.json")),
            infos: Mutex::new(Infos::load()), dl: Default::default(), conv: Default::default(), procs: Default::default(), live: Default::default(),
            update: Mutex::new(json!({"text": "", "kind": "idle", "offer": null})), checking: Stop::default(), ytdlp: RwLock::new(None), share: Default::default(),
        });
        e.queue_restore(&list("queue.json"));
        e.spawn("ffmpeg", |e| { e.has_ffmpeg(); });
        e
    }
    pub fn spawn(self: &E, name: &str, work: impl FnOnce(E) + Send + 'static) {
        let e = self.clone(); let _ = std::thread::Builder::new().name(name.into()).spawn(move || work(e));
    }
    /// ffmpeg répond-il ? Vérifié pendant que la fenêtre s'ouvre.
    pub fn has_ffmpeg(&self) -> bool { *self.ffmpeg.get_or_init(|| proc::run(proc::command(paths::ffmpeg()).arg("-version")).is_ok_and(|r| r.0 == 0)) }

    /// Tâches de fond, lancées une fois la fenêtre ouverte.
    pub fn start(self: &E) {
        self.spawn("extension", |e| if e.flag("extension", false) { if let Err(x) = crate::browser::install() { logs::error!("Extension pour navigateur : {x}"); } });
        self.spawn("clipboard", |e| e.clip_watch());
        let todo = self.dl.lock().unwrap().queue.iter().filter(|q| q.status == "pending" && q.title.is_empty()).map(|q| q.url.clone()).collect::<Vec<_>>();
        self.fill_titles(todo);
        if self.flag("auto_update", true) { self.spawn("update-timer", |e| if !e.closing.wait(5000) { e.check_updates(false); }); }
    }
    /// Arrête proprement : rien ne continue en arrière-plan.
    pub fn close(self: &E) {
        if self.closing.is_set() { return; }
        let gone = self.dl.lock().unwrap().queue.iter().filter(|q| q.status == "cancelled").cloned().collect::<Vec<_>>();
        self.sweep(&gone);              // ceux-là ne reviendront pas au prochain lancement
        self.closing.set(); self.dl.lock().unwrap().stop_queue = true;
        self.live_rescue(); self.cancel.set(); self.kill_all(); self.conv_stop(); self.share_stop();
        let _l = self.events.lock(); self.news.notify_all();
    }
    /// « dl », « conv » ou rien : ce qui serait interrompu en fermant.
    pub fn busy(&self) -> &'static str { if self.dl.lock().unwrap().busy { "dl" } else if self.conv.lock().unwrap().running { "conv" } else { "" } }

    // ── Événements vers l'écran ─────────────────────────────────────────────

    pub fn emit(&self, kind: &'static str, data: Value) {
        let mut ev = self.events.lock().unwrap(); ev.last += 1; let n = ev.last;
        if LATEST.contains(&kind) { if let Some(i) = ev.list.iter().rposition(|x| x.1 == kind) { ev.list.remove(i); } }
        ev.list.push_back((n, kind, data)); if ev.list.len() > 3000 { ev.list.pop_front(); }
        self.news.notify_all();
    }
    /// Attend puis rend les événements arrivés après `after`.
    fn events(&self, after: u64, wait: Duration) -> Value {
        let ev = self.events.lock().unwrap();
        let (ev, _) = self.news.wait_timeout_while(ev, wait, |v| v.last <= after && !self.closing.is_set()).unwrap();
        if ev.last <= after { return json!({"seq": after, "events": [], "closing": self.closing.is_set()}); }
        drop(ev); std::thread::sleep(Duration::from_millis(50));       // regroupe les rafales
        let ev = self.events.lock().unwrap();
        json!({"seq": ev.last, "closing": self.closing.is_set(), "events": ev.list.iter().filter(|x| x.0 > after).map(|x| json!({"type": x.1, "data": x.2})).collect::<Vec<_>>()})
    }

    fn boot(self: &E) -> Value {
        let seq = self.events.lock().unwrap().last; let lang = self.lang();
        json!({"seq": seq, "name": crate::NAME, "author": crate::AUTHOR, "version": crate::VERSION, "strings": i18n::strings(&lang), "languages": i18n::LANGUAGES, "ffmpeg": self.has_ffmpeg(),
            "guide": !paths::config("onboarding_done.flag").exists(), "formats": FORMATS.iter().map(|f| json!({"key": f.key, "audio": f.audio})).collect::<Vec<_>>(),
            "settings": self.settings(), "download": self.download_state(), "convert": self.convert_state()})
    }

    // ── Réglages et textes ──────────────────────────────────────────────────

    pub fn lang(&self) -> String { self.lang.read().unwrap().clone() }
    pub fn t(&self, key: &str) -> String { i18n::text(&self.lang(), key) }
    pub fn tf(&self, key: &str, values: &[(&str, &str)]) -> String { fill(&self.t(key), values) }
    pub fn get(&self, key: &str) -> Value { self.config.lock().unwrap().get(key).cloned().unwrap_or_default() }
    pub fn word(&self, key: &str) -> String { self.get(key).as_str().unwrap_or("").to_string() }
    pub fn flag(&self, key: &str, default: bool) -> bool { self.get(key).as_bool().unwrap_or(default) }
    pub fn save(&self, values: &[(&str, Value)]) {
        let mut c = self.config.lock().unwrap(); for (k, v) in values { c.insert(k.to_string(), v.clone()); }
        storage::save(&paths::config("config.json"), &Value::Object(c.clone()));
    }
    pub fn format_key(&self) -> String { let k = self.word("format_key"); if i18n::format(&k).is_some() { k } else { i18n::DEFAULT_FORMAT.into() } }
    pub fn out_folder(&self) -> String { let f = self.word("out_folder"); if f.is_empty() { paths::downloads() } else { f } }
    pub fn refused(&self, code: &str) -> Value { json!({"ok": false, "code": code, "text": self.t(code)}) }

    // ── Liste FERMÉE de ce que la page peut demander ────────────────────────

    /// None : action inconnue, refusée.
    pub fn call(self: &E, name: &str, args: &[Value]) -> Option<Value> {
        let a = |i: usize| args.get(i).cloned().unwrap_or_default(); let st = |i: usize| a(i).as_str().unwrap_or("").to_string();
        let int = |i: usize| a(i).as_f64().unwrap_or(0.0) as i64; let yes = |i: usize| a(i) == true;
        let strs = |i: usize| a(i).as_array().map(|l| l.iter().filter_map(|x| x.as_str().map(String::from)).collect::<Vec<_>>()).unwrap_or_default();
        Some(match name {
            "boot" => self.boot(), "events" => self.events(int(0) as u64, Duration::from_secs(20)), "strings" => i18n::strings(&self.lang()).clone(),
            "guide_done" => { storage::save(&paths::config("onboarding_done.flag"), &json!({"seen": utils::now_str()})); json!(true) }
            "preview" => self.preview(&st(0)), "search" => self.search(&st(0)), "search_pics" => self.search_pics(), "playlist_items" => self.playlist_items(&st(0)),
            "film_sheet" => self.film_sheet(&st(0), int(1)), "listen" => self.listen(&st(0)), "thumbs" => self.thumbs(&strs(0), yes(1)),
            "add" => self.add(&st(0), &st(1), &st(2), args.len() < 4 || yes(3), &a(4), &a(5), &a(6)),
            "paste" => json!(self.paste()), "import_list" => self.import_list(), "set_format" => self.set_format(&st(0)), "choose_folder" => self.choose_folder("out_folder"),
            "queue_start" => json!(self.queue_start()), "queue_remove" => self.queue_remove(int(0)), "queue_clear_finished" => self.queue_clear_finished(),
            "queue_retry" => self.queue_retry(int(0)), "queue_retry_all" => self.queue_retry_all(), "cancel" => json!(self.stop(false)), "pause" => json!(self.pause()),
            "live_stop" => json!(self.live_stop()), "log_clear" => { self.dl.lock().unwrap().log.clear(); json!(true) }
            "open_result" => self.open_result(), "share_start" => self.share_start(), "share_stop" => json!(self.share_stop()), "drop" => self.drop(&strs(0), &st(1)),
            "off_set" => { self.dl.lock().unwrap().off = yes(0); self.emit_queue(); json!(yes(0)) }
            "off_cancel" => { self.off_stop.set(); self.emit("off", json!(0)); json!(true) }
            "off_now" => { self.off_stop.set(); self.emit("off", json!(0)); self.host.shutdown(); json!(true) }
            "tags_read" => self.tags_read(a(0).as_u64()), "tags_cover" => self.tags_cover(), "tags_save" => self.tags_save(int(0) as usize, &st(1), &st(2)),
            "conv_pick" => self.conv_pick(), "conv_pick_folder" => self.conv_pick_folder(), "conv_remove" => self.conv_remove(int(0)), "conv_clear" => self.conv_clear(),
            "conv_set_format" => self.conv_set_format(&st(0)), "conv_choose_folder" => self.choose_folder("conv_folder"), "conv_start" => self.conv_start(),
            "conv_cancel" => json!(self.conv_stop()), "conv_open" => { crate::win::open(&self.conv_folder()); json!(true) }
            "history" => self.history_page(&st(0), &st(1), &st(2), int(3) as usize, a(4).as_u64().unwrap_or(40) as usize),
            "history_delete" => self.history_delete(&a(0)), "history_clear" => self.history_clear(), "history_open" => json!(self.history_open(&st(0))), "history_export" => self.history_export(),
            "settings" => self.settings(), "set_option" => self.set_option(&st(0), &a(1)), "cookies_choose" => self.cookies_choose(), "extension_install" => self.extension_install(),
            "spotify_save" => self.spotify_save(&st(0), a(1).as_str()), "open_link" => json!(st(0) == "spotify" && { crate::win::open("https://developer.spotify.com/dashboard"); true }),
            "cache_clear" => self.cache_clear(), "shortcut" => self.shortcut(), "report_copy" => self.report_copy(),
            "logs_open" => { crate::win::open(&logs::dir().to_string_lossy()); json!(true) }
            "page_error" => { logs::error!("Erreur dans l'interface : {}", utils::cut(&st(0), 2000)); json!(true) }
            "check_updates" => json!(self.check_updates(yes(0))), "update_accept" => json!({"ok": false}), "update_later" => json!({"ok": true}),
            _ => return None,
        })
    }

    // ── Programmes du téléchargement ────────────────────────────────────────

    pub fn launch(&self, cmd: &mut std::process::Command) -> Result<Arc<Proc>, String> {
        let p = Proc::spawn(cmd).map_err(|e| e.to_string())?;
        let mut l = self.procs.lock().unwrap(); l.retain(|p| p.running()); l.push(p.clone()); drop(l);
        if self.cancel.is_set() { p.kill(); }            // annulé pendant le lancement
        Ok(p)
    }
    pub fn kill_all(&self) { for p in self.procs.lock().unwrap().drain(..) { p.kill(); } crate::media_edit::stop_all(); }

    /// Conseil à afficher sous une erreur de yt-dlp, ou rien.
    pub fn hint(&self, msg: &str) -> String {
        let m = msg.to_lowercase();
        // D'abord la demande de connexion : son texte parle aussi de « cookies »
        if utils::re!(r"sign in|confirm you.re not a bot|age-restricted|age restricted|members-only|login required").is_match(&m) { return self.t("hint_cookies"); }
        if utils::re!(r"cookie|dpapi|could not copy|failed to decrypt").is_match(&m) { return self.t("hint_cookie_fail"); }
        String::new()
    }
}
