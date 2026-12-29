//! Emplacements des programmes fournis et des fichiers de réglages. Un dossier à part : la version Python garde le sien.

use std::path::PathBuf;
use std::sync::LazyLock;

pub const FOLDER: &str = "MediaGrabber Rust";

fn var(k: &str) -> PathBuf { std::env::var_os(k).or_else(|| std::env::var_os("USERPROFILE")).map(PathBuf::from).unwrap_or_default() }
pub static CONFIG_DIR: LazyLock<PathBuf> = LazyLock::new(|| var("APPDATA").join(FOLDER));
/// Fichiers techniques de l'affichage (rien de personnel).
pub static PROFILE: LazyLock<PathBuf> = LazyLock::new(|| var("LOCALAPPDATA").join(FOLDER).join("affichage"));
pub static EXE: LazyLock<PathBuf> = LazyLock::new(|| std::env::current_exe().unwrap_or_default());

/// Le dossier « outils » : à côté du programme, ou plus haut pendant le développement.
pub static TOOLS: LazyLock<PathBuf> = LazyLock::new(|| EXE.ancestors().skip(1).take(5).map(|d| d.join("outils")).find(|d| d.is_dir()).unwrap_or_else(|| "outils".into()));

pub fn tool(name: &str) -> PathBuf { TOOLS.join(name) }
pub fn ffmpeg() -> PathBuf { tool("ffmpeg.exe") }
pub fn extension() -> PathBuf { TOOLS.parent().map(|p| p.join("extension")).unwrap_or_default() }
pub fn config(name: &str) -> PathBuf { CONFIG_DIR.join(name) }
pub fn cache(name: &str) -> PathBuf { CONFIG_DIR.join("cache").join(name) }
pub fn thumbs() -> PathBuf { cache("thumbs") }
pub fn downloads() -> String { var("USERPROFILE").join("Downloads").to_string_lossy().into_owned() }
