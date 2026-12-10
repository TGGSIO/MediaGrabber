# MediaGrabber

**English** | [Français](README.fr.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Italiano](README.it.md) | [Português](README.pt.md)

MediaGrabber is a Windows desktop app to download and convert video and audio.
It works with YouTube, Spotify, Deezer, TikTok, Twitch and the 1000+ other sites supported by yt-dlp.

![Download tab](docs/screenshots/01_download.png)

## Download

Get the Windows installer from the [Releases page](https://github.com/TGGSIO/MediaGrabber/releases/latest).
Run `MediaGrabber_Setup_v2.3.exe` and follow the steps. No admin rights needed.

The installer is not signed, so Windows may show a warning the first time. Click "More info", then "Run anyway".

## Features

- Download video (MP4, up to 2K) or audio (MP3, WAV, M4A).
- Download playlists and albums, with a download queue.
- Cut a short clip from a video.
- Spotify downloads through spotDL, Deezer downloads with a fallback to YouTube Music.
- Convert local files, one at a time or in batch.
- Download history with search and filters.
- Synced lyrics, drag and drop, clipboard detection.
- Send a downloaded file to your phone on the same Wi-Fi with a QR code.
- French and English interface, dark and light mode.
- The app and yt-dlp update themselves automatically.

## How to use

1. Copy a video link and paste it in the Download tab. The app shows the title, the length and the available qualities.
2. Pick a format and a destination folder. To keep only part of the video, fill in the Clip start and end times.
3. Click Download. Click "+ Queue" instead to add several links and download them one after another.
4. When it is done, click "Open folder", or "Send to phone" to get a QR code.

![Download finished](docs/screenshots/02_download_done.png)

The other tabs:

- **Convert**: pick a file or a whole folder, choose the output format, click Convert.
- **History**: find past downloads, download again, or export the list as CSV.
- **Settings**: Spotify key, Deezer account, browser cookies for YouTube, speed limit, theme and more.

| History | Settings |
|---|---|
| ![History tab](docs/screenshots/04_history.png) | ![Settings tab](docs/screenshots/05_settings.png) |

| Convert | Light mode |
|---|---|
| ![Convert tab](docs/screenshots/03_convert.png) | ![Light mode](docs/screenshots/06_light_mode.png) |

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

Spotify and Deezer credentials are stored encrypted on your computer (Windows DPAPI), never in the project folder.

## Build the installer

- `build.bat` creates the app in `dist\MediaGrabber\`.
- `build_installer.bat` creates the installer in `installer_output\` (uses Inno Setup).

## Tests

Run `lancer_tests.bat`. It checks the interface, the download queue, encryption, the yt-dlp auto-update and real YouTube downloads (138 checks). It uses a temporary config, so your real settings and history are not touched. An internet connection is needed.

## Project layout

```
mediagrabber.py        entry point
mediagrabber_app/      app code (downloads, Deezer, storage, translations)
mediagrabber_app/ui/   interface (one file per tab, download workers)
tests/                 automated tests
docs/screenshots/      images used in this README
```

## Disclaimer

Only download content you have the right to download. Respect the terms of service of each site and copyright law.

## License

MIT. See [LICENSE](LICENSE).
