//! Met la page (web/) dans le programme, puis lui donne son icône et sa fiche Windows.

use std::fmt::Write;
use std::path::Path;

fn walk(dir: &Path, out: &mut Vec<String>) {
    for e in std::fs::read_dir(dir).unwrap() { let p = e.unwrap().path(); if p.is_dir() { walk(&p, out) } else { out.push(p.to_str().unwrap().replace('\\', "/")) } }
}
fn main() {
    println!("cargo:rerun-if-changed=web"); println!("cargo:rerun-if-changed=mediagrabber.ico"); println!("cargo:rerun-if-changed=build.rs");
    let root = std::env::var("CARGO_MANIFEST_DIR").unwrap().replace('\\', "/"); let mut files = vec![]; walk(Path::new(&format!("{root}/web")), &mut files); files.sort();
    let mut code = String::from("pub static PAGES: &[(&str, &[u8])] = &[\n");
    for f in files { writeln!(code, "({:?}, include_bytes!({f:?})),", &f[root.len() + 4..]).unwrap(); }
    std::fs::write(format!("{}/pages.rs", std::env::var("OUT_DIR").unwrap()), code + "];\n").unwrap();

    // windres ne supporte pas les espaces dans les chemins : tout est préparé dans son dossier de travail
    let out = std::env::var("OUT_DIR").unwrap(); let v = std::env::var("CARGO_PKG_VERSION").unwrap(); let nums = v.replace('.', ",") + ",0";
    std::fs::copy("mediagrabber.ico", format!("{out}/app.ico")).unwrap(); std::fs::write(format!("{out}/app.manifest"), MANIFEST).unwrap();
    let texts: String = [("ProductName", "MediaGrabber"), ("FileDescription", "MediaGrabber"), ("CompanyName", "Thomas Joao"), ("LegalCopyright", "Thomas Joao, MIT"), ("OriginalFilename", "MediaGrabber.exe"), ("ProductVersion", &v), ("FileVersion", &v)]
        .iter().map(|(k, x)| format!("VALUE \"{k}\", \"{x}\"\n")).collect();
    std::fs::write(format!("{out}/app.rc"), format!("1 ICON \"app.ico\"\n1 24 \"app.manifest\"\n1 VERSIONINFO\nFILEVERSION {nums}\nPRODUCTVERSION {nums}\nFILEOS 0x40004\nFILETYPE 1\nBEGIN\nBLOCK \"StringFileInfo\"\nBEGIN\nBLOCK \"040c04b0\"\nBEGIN\n{texts}END\nEND\nBLOCK \"VarFileInfo\"\nBEGIN\nVALUE \"Translation\", 0x40c, 1200\nEND\nEND\n")).unwrap();
    let run = |tool: &str, args: &[&str]| assert!(std::process::Command::new(tool).args(args).current_dir(&out).status().unwrap().success());
    run("windres", &["-O", "coff", "app.rc", "app.o"]);
    // gcc ajoute toujours son propre « default-manifest.o », qui doublerait le nôtre : on lui en donne un vide
    std::fs::write(format!("{out}/vide.s"), "").unwrap(); run("as", &["-o", "default-manifest.o", "vide.s"]);
    let near = out.replace('\\', "/").replace(&format!("{root}/"), "");          // chemin court : gcc coupe aussi aux espaces
    println!("cargo:rustc-link-arg-bins=-B{near}");
    println!("cargo:rustc-link-arg-bins={out}/app.o");
}

const MANIFEST: &str = r#"<assembly xmlns="urn:schemas-microsoft-com:asm.v1" manifestVersion="1.0">
<dependency><dependentAssembly><assemblyIdentity type="win32" name="Microsoft.Windows.Common-Controls" version="6.0.0.0" processorArchitecture="*" publicKeyToken="6595b64144ccf1df" language="*"/></dependentAssembly></dependency>
<compatibility xmlns="urn:schemas-microsoft-com:compatibility.v1"><application><supportedOS Id="{8e0f7a12-bfb3-4fe8-b9a5-48fd50a15a9a}"/></application></compatibility>
<application xmlns="urn:schemas-microsoft-com:asm.v3"><windowsSettings><dpiAwareness xmlns="http://schemas.microsoft.com/SMI/2016/WindowsSettings">PerMonitorV2</dpiAwareness><longPathAware xmlns="http://schemas.microsoft.com/SMI/2016/WindowsSettings">true</longPathAware></windowsSettings></application>
<trustInfo xmlns="urn:schemas-microsoft-com:asm.v3"><security><requestedPrivileges><requestedExecutionLevel level="asInvoker" uiAccess="false"/></requestedPrivileges></security></trustInfo>
</assembly>"#;
