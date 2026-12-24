<img src="docs/logo.png" alt="MediaGrabber logo" width="96">

# MediaGrabber

**English** | [Français](README.fr.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Italiano](README.it.md) | [Português](README.pt.md)

MediaGrabber is a Windows desktop app to download and convert video and audio.
It works with YouTube, Spotify, Deezer, TikTok, Twitch and the 1000+ other sites supported by yt-dlp.

![Download tab](docs/screenshots/01_download.png)

## Download

Get the Windows installer from the [Releases page](https://github.com/TGGSIO/MediaGrabber/releases/latest).
Run `MediaGrabber_Setup_v2.6.exe` and follow the steps. No admin rights needed.

The installer is not signed, so Windows may show a warning the first time. Click "More info", then "Run anyway".

The app uses WebView2, a free Microsoft component already present on Windows 11 and most Windows 10 PCs. If it is missing, the app opens its download page.

## Features

- Download video (MP4, up to 2K) or audio (MP3, WAV, M4A).
- Search YouTube by name, or paste a link.
- Download playlists and albums. For a YouTube playlist, you can tick only the tracks you want.
- Download queue, kept when you close the app.
- Cut one or several clips from a video: drag along its pictures, pick a chapter, or type the times.
- Spotify and Deezer links: each track is found and downloaded from YouTube Music.
- Convert local files, one at a time or in batch.
- Download history with search and filters.
- Cut the sponsored parts out of YouTube videos (optional, uses [SponsorBlock](https://sponsor.ajay.app)).
- Pause a download and resume it later, even after closing the app.
- Choose the sound language when a video has several.
- Record a live stream and stop it whenever you want: the video is kept.
- Browser extension: a button on videos sends them to the app.
- Synced lyrics, drag and drop, clipboard detection.
- Send a downloaded file to your phone on the same Wi-Fi with a QR code.
- French and English interface, dark and light mode.
- The app and yt-dlp update themselves automatically.

## How to use

1. Copy a video link and paste it in the Download tab, or type a title and press Enter. The app shows the title, the length and the available qualities.
2. Pick a format and a destination folder. To keep only part of the video, turn on "Keep only a clip" and type the start and end times, or click "Pictures" to choose them by dragging.
3. Click Download. Click "Add to queue" instead to add several links and download them one after another.
4. When it is done, click "Open folder", or "Send to phone" to get a QR code.

![Choosing a clip](docs/screenshots/07_clip.png)

![Download finished](docs/screenshots/02_download_done.png)

The other tabs:

- **Convert**: pick a file or a whole folder, choose the output format, click Convert.
- **History**: find past downloads, download again, or export the list as CSV.
- **Settings**: Spotify key, browser cookies for YouTube, speed limit, theme and more.

| History | Settings |
|---|---|
| ![History tab](docs/screenshots/04_history.png) | ![Settings tab](docs/screenshots/05_settings.png) |

| Convert | Dark mode |
|---|---|
| ![Convert tab](docs/screenshots/03_convert.png) | ![Dark mode](docs/screenshots/06_dark_mode.png) |

The videos shown in the screenshots are made-up examples.

## Browser extension

For Chrome, Edge and Brave. In the app, open Settings, "Browser extension", click Install and follow the four steps shown.
A Download button then appears when you move the mouse over a video on YouTube, Twitch, TikTok, X, Instagram, Vimeo and others. Right-clicking a link works too.
The extension only hands the link to the app on your computer. It sends nothing over the internet and opens no port.

## Run from source

You need Windows 10 or 11 and Python 3.10 or newer.

```
git clone https://github.com/TGGSIO/MediaGrabber.git
cd MediaGrabber
python -m pip install -r requirements.txt
python download_ffmpeg.py
python download_spotdl.py
python download_deno.py
python mediagrabber.py
```

The Spotify key is stored encrypted on your computer (Windows DPAPI), never in the project folder.

## Build the installer

- `build.bat` creates the app in `dist\MediaGrabber\`.
- `build_installer.bat` creates the installer in `installer_output\` (uses Inno Setup).

## Tests

Run `lancer_tests.bat`. It checks the interface, the download queue, encryption, the yt-dlp auto-update and real YouTube downloads (over 400 checks). It uses a temporary config, so your real settings and history are not touched. An internet connection is needed.

## Project layout

```
mediagrabber.py            entry point
mediagrabber_app/          app code (Deezer, storage, translations)
mediagrabber_app/engine/   downloads, conversion, history, settings
mediagrabber_app/window/   the Windows window
mediagrabber_app/web/      the interface (HTML, CSS, JavaScript)
extension/                 the browser extension
tests/                     automated tests
docs/screenshots/          images used in this README
```

## Disclaimer

Only download content you have the right to download. Respect the terms of service of each site and copyright law.

## License

MIT. See [LICENSE](LICENSE).
