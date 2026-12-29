//! MediaGrabber, version Rust : point d'entrée.
#![cfg_attr(not(test), windows_subsystem = "windows")]

mod browser; mod convert; mod deezer; mod deezer_run; mod downloads; mod engine; mod explore; mod history; mod http; mod i18n; mod info; mod js; mod logs; mod lyrics; mod media_edit; mod paths; mod proc;
mod settings; mod share; mod spotify; mod storage; mod utils; mod video; mod win; mod window; mod ytdlp;
#[cfg(test)] mod reference;

pub const NAME: &str = "MediaGrabber";
pub const AUTHOR: &str = "Thomas Joao";
pub const VERSION: &str = env!("CARGO_PKG_VERSION");

fn main() {
    if browser::is_host_call() { return browser::host_main(); }         // lancé par l'extension du navigateur, sans fenêtre
    logs::setup(); std::process::exit(window::run());
}
