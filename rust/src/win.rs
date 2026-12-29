//! Petits services de Windows : presse-papier, disque, explorateur, registre, une seule fenêtre à la fois.

use crate::paths;
use std::os::windows::process::CommandExt;
use std::path::Path;
use windows::core::{w, Interface, HSTRING, PCWSTR};
use windows::Win32::Foundation::{CloseHandle, GetLastError, ERROR_ALREADY_EXISTS, GlobalFree, HANDLE, HGLOBAL, HWND};
use windows::Win32::Storage::FileSystem::{GetDiskFreeSpaceExW, SetFileAttributesW, FILE_ATTRIBUTE_HIDDEN};
use windows::Win32::System::Com::{CoCreateInstance, CoInitializeEx, CoTaskMemFree, IPersistFile, CLSCTX_INPROC_SERVER, COINIT_APARTMENTTHREADED};
use windows::Win32::System::DataExchange::*;
use windows::Win32::System::Memory::{GlobalAlloc, GlobalLock, GlobalSize, GlobalUnlock, GMEM_MOVEABLE};
use windows::Win32::System::Power::{SetThreadExecutionState, ES_CONTINUOUS, ES_SYSTEM_REQUIRED};
use windows::Win32::System::Registry::*;
use windows::Win32::System::Threading::{CreateMutexW, OpenMutexW, SYNCHRONIZATION_SYNCHRONIZE};
use windows::Win32::UI::Shell::{FOLDERID_Desktop, IShellLinkW, SHGetKnownFolderPath, ShellExecuteW, ShellLink, KF_FLAG_DEFAULT};
use windows::Win32::UI::WindowsAndMessaging::*;

pub const CLASS: &str = "MediaGrabberRust";
const TEXT: u32 = 13;               // CF_UNICODETEXT
const MAX: usize = 200_000;         // un lien n'est jamais plus long : inutile de lire un énorme texte copié

/// Ouvre un dossier ou une page, ou montre un fichier dans l'explorateur.
pub fn open(path: &str) {
    if Path::new(path).is_file() { let _ = std::process::Command::new("explorer").raw_arg(format!("/select,\"{}\"", crate::utils::tidy(path))).spawn(); return; }
    unsafe { ShellExecuteW(None, w!("open"), &HSTRING::from(path), None, None, SW_SHOWNORMAL); }
}
pub fn free_space(folder: &str) -> Option<i64> {
    let mut p = Path::new(folder); while !p.is_dir() { p = p.parent()?; }
    let mut free = 0u64; unsafe { GetDiskFreeSpaceExW(&HSTRING::from(p.as_os_str()), Some(&mut free), None, None).ok()?; } Some(free as i64)
}
pub fn hide(path: &str) { unsafe { let _ = SetFileAttributesW(&HSTRING::from(path), FILE_ATTRIBUTE_HIDDEN); } }

// ── Presse-papier ───────────────────────────────────────────────────────────

struct Clip;
impl Clip { fn open() -> Option<Clip> { for _ in 0..25 { if unsafe { OpenClipboard(None) }.is_ok() { return Some(Clip); } std::thread::sleep(std::time::Duration::from_millis(20)); } None } }       // une autre application peut l'occuper un court instant
impl Drop for Clip { fn drop(&mut self) { unsafe { let _ = CloseClipboard(); } } }

/// Change à chaque copie : permet de surveiller sans rien ouvrir.
pub fn clip_seq() -> u32 { unsafe { GetClipboardSequenceNumber() } }
pub fn clip_get() -> String {
    unsafe {
        if IsClipboardFormatAvailable(TEXT).is_err() { return String::new(); } let Some(_c) = Clip::open() else { return String::new() };
        let Ok(h) = GetClipboardData(TEXT) else { return String::new() }; let h = HGLOBAL(h.0); let p = GlobalLock(h) as *const u16; if p.is_null() { return String::new(); }
        let t = std::slice::from_raw_parts(p, (GlobalSize(h) / 2).min(MAX)); let t = String::from_utf16_lossy(t.split(|c| *c == 0).next().unwrap_or(&[])); let _ = GlobalUnlock(h); t
    }
}
pub fn clip_set(text: &str) {
    let t: Vec<u16> = text.encode_utf16().chain([0]).collect();
    unsafe {
        let Some(_c) = Clip::open() else { return }; let _ = EmptyClipboard(); let Ok(h) = GlobalAlloc(GMEM_MOVEABLE, t.len() * 2) else { return };
        let p = GlobalLock(h) as *mut u16; if p.is_null() { let _ = GlobalFree(Some(h)); return; } std::ptr::copy_nonoverlapping(t.as_ptr(), p, t.len()); let _ = GlobalUnlock(h);
        if SetClipboardData(TEXT, Some(HANDLE(h.0))).is_err() { let _ = GlobalFree(Some(h)); }
    }
}

// ── Registre et système ─────────────────────────────────────────────────────

pub fn registry(root: HKEY, key: &str, name: &str) -> Option<String> {
    let (mut b, mut n) = ([0u16; 512], 1024u32); let mut kind = REG_VALUE_TYPE::default();
    unsafe { RegGetValueW(root, &HSTRING::from(key), &HSTRING::from(name), RRF_RT_REG_SZ | RRF_RT_REG_DWORD, Some(&mut kind), Some(b.as_mut_ptr() as _), Some(&mut n)).ok().ok()?; }
    Some(if kind == REG_DWORD { (b[0] as u32 | (b[1] as u32) << 16).to_string() } else { String::from_utf16_lossy(b.split(|c| *c == 0).next().unwrap_or(&[])) })
}
pub fn set_registry(key: &str, value: &str) -> Result<(), String> {
    let v: Vec<u16> = value.encode_utf16().chain([0]).collect();
    unsafe { RegSetKeyValueW(HKEY_CURRENT_USER, &HSTRING::from(key), PCWSTR::null(), REG_SZ.0, Some(v.as_ptr() as _), v.len() as u32 * 2) }.ok().map_err(|e| e.message())
}
pub fn system() -> String { let k = "SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion"; format!("Windows {} build {}", registry(HKEY_LOCAL_MACHINE, k, "DisplayVersion").unwrap_or_default(), registry(HKEY_LOCAL_MACHINE, k, "CurrentBuildNumber").unwrap_or_default()) }
pub fn system_dark() -> bool { registry(HKEY_CURRENT_USER, "Software\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize", "AppsUseLightTheme").is_some_and(|v| v == "0") }
pub fn awake(yes: bool) { unsafe { SetThreadExecutionState(if yes { ES_CONTINUOUS | ES_SYSTEM_REQUIRED } else { ES_CONTINUOUS }); } }
/// Extinction normale : une application avec un travail non enregistré peut encore la retenir.
pub fn shutdown() { crate::logs::info!("Extinction de l'ordinateur demandée"); let _ = crate::proc::command("shutdown").args(["/s", "/t", "0"]).spawn(); }

/// Raccourci sur le Bureau. Un nom à part : celui de la version habituelle n'est pas remplacé.
pub fn shortcut() -> bool {
    let make = || -> windows::core::Result<()> { unsafe {
        let _ = CoInitializeEx(None, COINIT_APARTMENTTHREADED); let p = SHGetKnownFolderPath(&FOLDERID_Desktop, KF_FLAG_DEFAULT, None)?; let desk = p.to_string().unwrap_or_default(); CoTaskMemFree(Some(p.0 as _));
        let exe = HSTRING::from(paths::EXE.as_os_str()); let l: IShellLinkW = CoCreateInstance(&ShellLink, None, CLSCTX_INPROC_SERVER)?;
        l.SetPath(&exe)?; l.SetIconLocation(&exe, 0)?; if let Some(d) = paths::EXE.parent() { l.SetWorkingDirectory(&HSTRING::from(d.as_os_str()))?; }
        l.cast::<IPersistFile>()?.Save(&HSTRING::from(format!("{desk}\\MediaGrabber Rust.lnk")), true)
    } };
    make().is_ok()
}

// ── Une seule fenêtre à la fois : deux copies s'écraseraient l'historique ───

fn lock_name() -> HSTRING { HSTRING::from(format!("MediaGrabber-{}", paths::PROFILE.to_string_lossy().replace('\\', "/"))) }
/// Faux si l'application est déjà ouverte. Le verrou est gardé jusqu'à la fin.
pub fn acquire() -> bool { unsafe { CreateMutexW(None, false, &lock_name()).is_ok() && GetLastError() != ERROR_ALREADY_EXISTS } }
pub fn running() -> bool { unsafe { OpenMutexW(SYNCHRONIZATION_SYNCHRONIZE, false, &lock_name()).map(|h| { let _ = CloseHandle(h); }).is_ok() } }
pub fn bring_front() {
    unsafe { if let Ok(h) = FindWindowW(&HSTRING::from(CLASS), None) { if IsIconic(h).as_bool() { let _ = ShowWindow(h, SW_RESTORE); } let _ = SetForegroundWindow(h); } }
}
pub fn message(text: &str) { unsafe { MessageBoxW(None::<HWND>, &HSTRING::from(text), &HSTRING::from(crate::NAME), MB_ICONINFORMATION); } }

#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn disque_et_registre() { assert!(free_space("C:\\dossier\\absent").unwrap() > 0); assert!(system().chars().any(|c| c.is_ascii_digit())); assert!(registry(HKEY_CURRENT_USER, "Rien\\Du\\Tout", "x").is_none()); }
}
