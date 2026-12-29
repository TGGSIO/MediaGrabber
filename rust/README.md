# MediaGrabber in Rust (beta)

The same app and the same look as MediaGrabber 2.7, with the engine rewritten in Rust. Windows only for now. The main version stays the Python one, on the [main page](https://github.com/TGGSIO/MediaGrabber).

**Download**: [v2.7.0-rust-beta](https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.0-rust-beta)

## Build it

You need Rust with the `x86_64-pc-windows-gnu` target, and MinGW-w64 (`gcc`, `windres` and `as` in the PATH).

1. Put the tools in `rust/outils/`:
   - `yt-dlp/`: the content of `yt-dlp_win.zip` from [yt-dlp](https://github.com/yt-dlp/yt-dlp/releases), plus a `version.txt` holding its version, such as `2026.12.12`;
   - `ffmpeg.exe`, `deno.exe` and `spotdl.exe`: `download_ffmpeg.py`, `download_deno.py` and `download_spotdl.py`, at the root of this repository, fetch them.
2. In `rust/`, run `cargo test`, then `cargo build --release`.
3. Put `target/release/MediaGrabber.exe`, `WebView2Loader.dll` (the x64 one, in `target/release/build/webview2-com-sys/*/out/x64/`), `outils/` and `extension/` in the same folder.

## How it works

- `web/` and `langues/`: the interface and its 25 languages, shared with the Python version.
- `src/`: the window (WebView2), the queue, and everything the page can ask for.
- `outils/`: yt-dlp, FFmpeg, Deno and spotDL, started as separate programs.
- `essais/`: answers of the Python version, which `cargo test` compares with the Rust ones.

Released under the [MIT license](LICENSE).
