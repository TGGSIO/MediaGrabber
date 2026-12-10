# MediaGrabber

MediaGrabber is a Windows desktop app to download and convert video and audio.
It works with YouTube, Spotify, Deezer, TikTok, Twitch and the 1000+ other sites supported by yt-dlp.

## Features

- Download video (MP4, up to 2K) or audio (MP3 and other formats).
- Download playlists and albums, with a download queue.
- Cut a short clip from a video.
- Spotify downloads through spotDL, Deezer downloads with a fallback to YouTube Music.
- Convert local files, one at a time or in batch.
- Download history, synced lyrics, drag and drop, clipboard detection.
- Share a downloaded file to a phone on the same network with a QR code.
- French and English interface, dark and light mode.
- yt-dlp updates itself automatically.

## Requirements

- Windows 10 or 11
- Python 3.10 or newer
- ffmpeg, spotDL and Deno. The scripts below download them for you.

## Installation

```
git clone https://github.com/TGGSIO/MediaGrabber.git
cd MediaGrabber
python -m pip install -r requirements.txt
python download_ffmpeg.py
python download_spotdl.py
python download_deno.py
```

## Usage

Start the app:

```
python mediagrabber.py
```

Paste a link in the Download tab, pick a format, then click Download.
Spotify and Deezer options are set in the Settings tab. Your credentials are stored encrypted on your computer (Windows DPAPI), never in the project folder.

## Build a Windows executable

- `build.bat` creates the app in `dist\MediaGrabber\`.
- `build_installer.bat` creates an installer in `installer_output\` (uses Inno Setup).

## Tests

Run `lancer_tests.bat`. It uses a temporary config, so your real settings and history are not touched. An internet connection is needed.

## Project layout

```
mediagrabber.py        entry point
mediagrabber_app/      app code (downloads, Deezer, storage, translations)
mediagrabber_app/ui/   interface (one file per tab, download workers)
tests/                 automated tests
```

## Disclaimer

Only download content you have the right to download. Respect the terms of service of each site and copyright law.

## License

MIT. See [LICENSE](LICENSE).
