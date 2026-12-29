//! La fenêtre : la page de l'application dans WebView2, sans barre de titre, comme la version habituelle.

use crate::engine::{Engine, Host, E};
use crate::js::*;
use crate::{logs, paths, storage, win};
use raw_window_handle::{DisplayHandle, HandleError, HasDisplayHandle, HasWindowHandle, RawWindowHandle, Win32WindowHandle, WindowHandle, WindowsDisplayHandle};
use std::borrow::Cow;
use std::num::NonZeroIsize;
use std::sync::atomic::{AtomicBool, AtomicIsize, Ordering::SeqCst};
use std::sync::{Arc, Mutex, OnceLock};
use std::time::Duration;
use tao::dpi::PhysicalSize;
use tao::event::{Event, WindowEvent};
use tao::event_loop::{ControlFlow, EventLoopBuilder, EventLoopProxy};
use tao::platform::windows::{IconExtWindows, WindowBuilderExtWindows, WindowExtWindows};
use tao::window::{Icon, ProgressBarState, ProgressState, Theme, WindowBuilder};
use webview2_com::Microsoft::Web::WebView2::Win32::*;
use webview2_com::WebMessageReceivedEventHandler;
use windows::core::{Interface, HSTRING, PWSTR};
use windows::Win32::Foundation::{HWND, LPARAM, LRESULT, RECT, WPARAM};
use windows::Win32::Graphics::Dwm::{DwmSetWindowAttribute, DWMWA_USE_IMMERSIVE_DARK_MODE};
use windows::Win32::Graphics::Gdi::{GetMonitorInfoW, MonitorFromWindow, MONITORINFO, MONITOR_DEFAULTTOPRIMARY};
use windows::Win32::System::LibraryLoader::GetModuleHandleW;
use windows::Win32::UI::HiDpi::{GetDpiForWindow, GetSystemMetricsForDpi};
use windows::Win32::UI::Shell::*;
use windows::Win32::UI::WindowsAndMessaging::*;
use wry::http::{Request, Response};
use wry::{WebContext, WebViewBuilder, WebViewBuilderExtWindows, WebViewExtWindows};

include!(concat!(env!("OUT_DIR"), "/pages.rs"));
const SIZE: (i32, i32) = (1056, 728); const MIN: (i32, i32) = (896, 620);          // 8 px de bords invisibles compris

enum Ev { Show, Close(bool), Theme(bool), Taskbar(Option<f64>), Notify(String, String) }

// ── Services pour le moteur ─────────────────────────────────────────────────

struct WinHost { out: Mutex<EventLoopProxy<Ev>>, hwnd: AtomicIsize }
impl WinHost { fn send(&self, e: Ev) { let _ = self.out.lock().unwrap().send_event(e); } fn dialog(&self, types: &[(String, Vec<&str>)]) -> rfd::FileDialog { types.iter().fold(rfd::FileDialog::new().set_parent(&Parent(self.hwnd.load(SeqCst))), |d, (n, t)| d.add_filter(n, t)) } }
struct Parent(isize);
impl HasWindowHandle for Parent { fn window_handle(&self) -> Result<WindowHandle<'_>, HandleError> { let h = NonZeroIsize::new(self.0).ok_or(HandleError::Unavailable)?; Ok(unsafe { WindowHandle::borrow_raw(RawWindowHandle::Win32(Win32WindowHandle::new(h))) }) } }
impl HasDisplayHandle for Parent { fn display_handle(&self) -> Result<DisplayHandle<'_>, HandleError> { Ok(unsafe { DisplayHandle::borrow_raw(WindowsDisplayHandle::new().into()) }) } }
fn text(p: std::path::PathBuf) -> String { p.to_string_lossy().into_owned() }

struct Services(Arc<WinHost>);
impl Host for Services {
    fn pick_files(&self, title: &str, types: &[(String, Vec<&str>)], multiple: bool) -> Vec<String> {
        let d = self.0.dialog(types).set_title(title); if multiple { d.pick_files().unwrap_or_default().into_iter().map(text).collect() } else { d.pick_file().into_iter().map(text).collect() }
    }
    fn pick_folder(&self, start: &str) -> String { let d = self.0.dialog(&[]); if start.is_empty() { d } else { d.set_directory(crate::utils::tidy(start)) }.pick_folder().map_or(String::new(), text) }
    fn save_file(&self, name: &str, types: &[(String, Vec<&str>)]) -> String { self.0.dialog(types).set_file_name(name).save_file().map_or(String::new(), text) }
    fn clipboard_text(&self) -> String { win::clip_get() }
    fn clipboard_seq(&self) -> u32 { win::clip_seq() }
    fn set_clipboard(&self, t: &str) { win::clip_set(t) }
    fn taskbar(&self, v: Option<f64>) { self.0.send(Ev::Taskbar(v)) }
    fn awake(&self, yes: bool) { win::awake(yes) }
    fn shutdown(&self) { win::shutdown() }
    fn notify(&self, title: &str, t: &str) { self.0.send(Ev::Notify(title.into(), t.into())) }
    fn system_dark(&self) -> bool { win::system_dark() }
}

// ── Cadre : une vraie fenêtre Windows, dont seule la barre de titre est retirée ──

unsafe extern "system" fn frame(h: HWND, msg: u32, w: WPARAM, l: LPARAM, _: usize, _: usize) -> LRESULT {
    if msg == WM_NCCALCSIZE && w.0 != 0 {
        let r = l.0 as *mut RECT; let mut top = (*r).top; DefSubclassProc(h, msg, w, l);           // bords gauche, droit et bas normaux
        if IsZoomed(h).as_bool() { let dpi = GetDpiForWindow(h); top += GetSystemMetricsForDpi(SM_CYSIZEFRAME, dpi) + GetSystemMetricsForDpi(SM_CXPADDEDBORDER, dpi); }       // agrandie, une fenêtre dépasse un peu de l'écran
        (*r).top = top; return LRESULT(0);
    }
    let out = DefSubclassProc(h, msg, w, l);
    if msg == WM_GETMINMAXINFO { let (m, dpi) = (l.0 as *mut MINMAXINFO, GetDpiForWindow(h) as i32); (*m).ptMinTrackSize.x = MIN.0 * dpi / 96; (*m).ptMinTrackSize.y = MIN.1 * dpi / 96; }
    out
}
fn install(h: HWND) {
    unsafe {
        let _ = SetWindowSubclass(h, Some(frame), 77, 0); let dpi = GetDpiForWindow(h) as i32; let mut m = MONITORINFO { cbSize: size_of::<MONITORINFO>() as u32, ..Default::default() }; let _ = GetMonitorInfoW(MonitorFromWindow(h, MONITOR_DEFAULTTOPRIMARY), &mut m);
        let a = m.rcWork; let (w, t) = ((SIZE.0 * dpi / 96).min(a.right - a.left), (SIZE.1 * dpi / 96).min(a.bottom - a.top));
        let _ = SetWindowPos(h, None, a.left + (a.right - a.left - w) / 2, a.top + (a.bottom - a.top - t) / 2, w, t, SWP_FRAMECHANGED | SWP_NOZORDER | SWP_NOACTIVATE);
    }
}
fn set_dark(h: HWND, dark: bool) { let v = i32::from(dark); unsafe { let _ = DwmSetWindowAttribute(h, DWMWA_USE_IMMERSIVE_DARK_MODE, &v as *const _ as _, 4); } }
fn command(h: isize, what: u32) { unsafe { let _ = PostMessageW(Some(HWND(h as _)), WM_SYSCOMMAND, WPARAM(what as usize), LPARAM(0)); } }

/// Petit message de Windows, à côté de l'heure. L'icône repart quelques secondes après.
fn balloon(h: HWND, title: &str, t: &str) {
    fn put(to: &mut [u16], t: &str) { let max = to.len() - 1; for (d, c) in to[..max].iter_mut().zip(t.encode_utf16()) { *d = c; } }
    unsafe {
        let icon = GetModuleHandleW(None).ok().and_then(|m| LoadIconW(Some(m.into()), windows::core::PCWSTR(1 as _)).ok()).unwrap_or_default();
        let mut d = NOTIFYICONDATAW { cbSize: size_of::<NOTIFYICONDATAW>() as u32, hWnd: h, uID: 1, uFlags: NIF_ICON | NIF_INFO | NIF_TIP, hIcon: icon, hBalloonIcon: icon, dwInfoFlags: NIIF_USER | NIIF_LARGE_ICON, ..Default::default() };
        put(&mut d.szInfoTitle, title); put(&mut d.szInfo, t); put(&mut d.szTip, title);
        if !Shell_NotifyIconW(NIM_ADD, &d).as_bool() { let _ = Shell_NotifyIconW(NIM_MODIFY, &d); }
        let h = h.0 as isize; static LAST: Mutex<u32> = Mutex::new(0); let me = { let mut l = LAST.lock().unwrap(); *l += 1; *l };
        std::thread::spawn(move || { std::thread::sleep(Duration::from_secs(8)); if *LAST.lock().unwrap() == me { let d = NOTIFYICONDATAW { cbSize: size_of::<NOTIFYICONDATAW>() as u32, hWnd: HWND(h as _), uID: 1, ..Default::default() }; let _ = Shell_NotifyIconW(NIM_DELETE, &d); } });
    }
}

// ── La page ─────────────────────────────────────────────────────────────────

fn mime(p: &str) -> &'static str { match p.rsplit('.').next().unwrap_or("") { "html" => "text/html; charset=utf-8", "js" => "text/javascript; charset=utf-8", "css" => "text/css; charset=utf-8", "woff2" => "font/woff2", "png" => "image/png", "svg" => "image/svg+xml", "webp" => "image/webp", "jpg" => "image/jpeg", _ => "application/octet-stream" } }
fn reply(code: u16, kind: &str, body: impl Into<Cow<'static, [u8]>>) -> Response<Cow<'static, [u8]>> { Response::builder().status(code).header("Content-Type", kind).header("Cache-Control", "no-store").body(body.into()).unwrap() }

/// Une demande de la page : [nom, paramètres] → {"value": …} ou {"error": …}. Tout nom hors de la liste est refusé.
fn answer(e: &E, h: &WinHost, ready: &AtomicBool, body: &[u8]) -> Value {
    let q: Value = serde_json::from_slice(body).unwrap_or_default(); let (name, args) = (q[0].as_str().unwrap_or(""), q[1].as_array().map(Vec::as_slice).unwrap_or(&[])); let yes = |i: usize| args.get(i) == Some(&json!(true)); let me = h.hwnd.load(SeqCst);
    match name {
        "page_ready" => { if !ready.swap(true, SeqCst) { logs::info!("Page prête"); h.send(Ev::Show); } }
        "win_min" => command(me, SC_MINIMIZE), "win_max" => command(me, if unsafe { IsZoomed(HWND(me as _)) }.as_bool() { SC_RESTORE } else { SC_MAXIMIZE }),
        "win_close" => h.send(Ev::Close(yes(0))), "win_theme" => h.send(Ev::Theme(yes(0))), "win_drop" => {}
        _ => return match std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| e.call(name, args))) { Ok(Some(v)) => json!({"value": v}), Ok(None) => { logs::warning!("Action refusée : {name:?}"); json!({"error": "refused"}) } Err(_) => json!({"error": "erreur interne"}) },
    }
    json!({"value": true})
}

/// Fichiers lâchés sur la fenêtre : la page n'en connaît pas l'adresse, WebView2 la donne au moteur.
const DROPS: &str = r#"addEventListener("drop", e => { const f = e.dataTransfer?.files; if (f?.length) chrome.webview.postMessageWithAdditionalObjects("files", f); }, true);"#;
unsafe fn dropped(a: Option<ICoreWebView2WebMessageReceivedEventArgs>) -> windows::core::Result<Vec<String>> {
    let Some(a) = a else { return Ok(vec![]) }; let l = a.cast::<ICoreWebView2WebMessageReceivedEventArgs2>()?.AdditionalObjects()?; let mut n = 0; l.Count(&mut n)?;
    (0..n).map(|i| { let mut p = PWSTR::null(); l.GetValueAtIndex(i)?.cast::<ICoreWebView2File>()?.Path(&mut p)?; Ok(webview2_com::take_pwstr(p)) }).collect()
}
unsafe fn tune(v: &ICoreWebView2, e: E) -> windows::core::Result<()> {
    let s = v.Settings()?; s.SetIsStatusBarEnabled(false)?;
    s.cast::<ICoreWebView2Settings5>()?.SetIsPinchZoomEnabled(false)?; s.cast::<ICoreWebView2Settings9>()?.SetIsNonClientRegionSupportEnabled(true)?;       // les zones « app-region: drag » de la page déplacent la fenêtre
    let mut t = 0; v.add_WebMessageReceived(&WebMessageReceivedEventHandler::create(Box::new(move |_, a| { match dropped(a) { Ok(f) if !f.is_empty() => { e.spawn("drop", move |e| { e.drop(&f, ""); }); } Err(x) => logs::warning!("Fichier lâché illisible : {x}"), _ => {} } Ok(()) })), &mut t)
}
/// Fenêtre réduite : l'affichage rend sa mémoire à Windows, et la reprend au retour. La page continue de vivre.
fn light(v: &ICoreWebView2, yes: bool) { unsafe { if let Ok(v) = v.cast::<ICoreWebView2_19>() { let _ = v.SetMemoryUsageTargetLevel(if yes { COREWEBVIEW2_MEMORY_USAGE_TARGET_LEVEL_LOW } else { COREWEBVIEW2_MEMORY_USAGE_TARGET_LEVEL_NORMAL }); } } }

pub fn run() -> i32 {
    if wry::webview_version().is_err() {
        logs::error!("WebView2 absent"); let lang = s(&storage::load(&paths::config("config.json")), "lang").to_string(); win::message(&crate::i18n::text(&lang, "no_webview")); win::open("https://go.microsoft.com/fwlink/p/?LinkId=2124703"); return 1;
    }
    if !win::acquire() { win::bring_front(); return 0; }
    let ev = EventLoopBuilder::<Ev>::with_user_event().build(); let host = Arc::new(WinHost { out: Mutex::new(ev.create_proxy()), hwnd: AtomicIsize::new(0) }); let engine = Engine::new(Box::new(Services(host.clone())));
    let dark = b(&engine.settings(), "dark"); let back = if dark { (0x1c, 0x1c, 0x1e, 255) } else { (0xf5, 0xf5, 0xf7, 255) }; let theme = |d: bool| Some(if d { Theme::Dark } else { Theme::Light });
    let window = WindowBuilder::new().with_title(crate::NAME).with_visible(false).with_inner_size(PhysicalSize::new(SIZE.0, SIZE.1)).with_background_color(back).with_theme(theme(dark))
        .with_window_icon(Icon::from_resource(1, None).ok()).with_window_classname(win::CLASS).with_drag_and_drop(false).build(&ev).expect("fenêtre");
    let h = HWND(window.hwnd() as _); host.hwnd.store(window.hwnd(), SeqCst); install(h); set_dark(h, dark);

    let _ = std::fs::create_dir_all(&*paths::PROFILE); let mut context = WebContext::new(Some(paths::PROFILE.clone())); let ready = Arc::new(AtomicBool::new(false));
    let pages = { let (e, host, ready) = (engine.clone(), host.clone(), ready.clone()); move |_: wry::WebViewId, q: Request<Vec<u8>>, out: wry::RequestAsyncResponder| {
        let path = q.uri().path().to_string();
        if path == "/api" {
            let (e, host, ready) = (e.clone(), host.clone(), ready.clone());          // chaque demande a son fil : une réponse lente ne bloque pas les autres
            let _ = std::thread::Builder::new().name("page".into()).spawn(move || out.respond(reply(200, "application/json", answer(&e, &host, &ready, q.body()).to_string().into_bytes()))); return;
        }
        out.respond(match PAGES.iter().find(|p| p.0 == path) { Some(p) => reply(200, mime(p.0), p.1), None => reply(404, "text/plain", &b""[..]) });
    } };
    let view = WebViewBuilder::new_with_web_context(&mut context).with_asynchronous_custom_protocol("mg".into(), pages).with_background_color(back).with_initialization_script(DROPS).with_hotkeys_zoom(false).with_devtools(false)
        .with_browser_accelerator_keys(false).with_default_context_menus(false).with_navigation_handler(|u| u.starts_with("http://mg.localhost/") || u.starts_with("mg://localhost/") || u == "about:blank").with_url("about:blank").build(&window).expect("affichage");
    let web: ICoreWebView2 = view.webview(); if let Err(e) = unsafe { tune(&web, engine.clone()) } { logs::error!("Réglages de l'affichage : {e}"); }
    let url = HSTRING::from(format!("http://mg.localhost/index.html#{}", if dark { "dark" } else { "light" })); unsafe { let _ = web.Navigate(&url); }
    { let (host, ready) = (host.clone(), ready.clone()); std::thread::spawn(move || { std::thread::sleep(Duration::from_secs(8)); if !ready.swap(true, SeqCst) { logs::warning!("La page n'a pas répondu en 8 s"); host.send(Ev::Show); } }); }

    static ONCE: OnceLock<()> = OnceLock::new(); let mut small = false; let mut bar = ProgressState::None; let _keep = context;
    let quit = { let (e, view) = (engine.clone(), window.id()); let _ = view; move |force: bool| -> bool { let busy = e.busy(); if !busy.is_empty() && !force { e.emit("ask_quit", json!(busy)); return false; } true } };
    ev.run(move |event, _, flow| {
        *flow = ControlFlow::Wait; let _ = &view;
        let leave = |force: bool| if quit(force) { window.set_visible(false); engine.close(); logs::info!("Fermeture"); std::process::exit(0); };
        match event {
            Event::WindowEvent { event: WindowEvent::CloseRequested, .. } => leave(false),
            Event::WindowEvent { event: WindowEvent::Resized(_), .. } => { let m = window.is_minimized(); if m != small { small = m; light(&web, m); } }
            Event::UserEvent(Ev::Close(force)) => leave(force),
            Event::UserEvent(Ev::Show) => { window.set_visible(true); window.set_focus(); let _ = view.focus(); ONCE.get_or_init(|| engine.start()); }
            Event::UserEvent(Ev::Theme(d)) => { window.set_theme(theme(d)); set_dark(h, d); }
            Event::UserEvent(Ev::Taskbar(v)) => {
                let state = match v { None => ProgressState::None, Some(x) if x < 0.0 => ProgressState::Indeterminate, _ => ProgressState::Normal }; let same = std::mem::discriminant(&state) == std::mem::discriminant(&bar); if same && !matches!(state, ProgressState::Normal) { return; }
                window.set_progress_bar(ProgressBarState { state: if same { None } else { Some(match v { None => ProgressState::None, Some(x) if x < 0.0 => ProgressState::Indeterminate, _ => ProgressState::Normal }) }, progress: v.filter(|x| *x >= 0.0).map(|x| (x * 100.0) as u64), desktop_filename: None }); bar = state;
            }
            Event::UserEvent(Ev::Notify(title, t)) => balloon(h, &title, &t),
            _ => {}
        }
    });
}
