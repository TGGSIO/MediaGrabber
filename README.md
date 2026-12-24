<p align="center"><img src="docs/logo.png" width="120" alt=""></p>

<h1 align="center">MediaGrabber</h1>

<p align="center">Download videos and music from YouTube, Spotify, TikTok, Twitch and more than 1,000 other sites.<br>A free app for Windows and Mac. No ads, no account.</p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="docs/images/en/button-windows.svg" height="46" alt="Download for Windows"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="docs/images/en/button-mac.svg" height="46" alt="Download for Mac"></a>
</p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="https://img.shields.io/github/v/release/TGGSIO/MediaGrabber?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=version" alt="version"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/_-MIT-0071e3?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=license" alt="license MIT"></a>
</p>

<p align="center"><b>English</b> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a> · <a href="README.de.md">Deutsch</a> · <a href="README.it.md">Italiano</a> · <a href="README.pt.md">Português</a></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/en/demo-dark.webp">
    <img src="docs/images/en/demo-light.webp" width="820" alt="Pasting a link, then downloading the video">
  </picture>
</p>

## Paste a link, or just type a title

Paste a link and the app shows the title, the length and the qualities available. No link? Type a title and pick the video from the results. Then choose video (MP4, up to 2K) or audio (MP3, WAV, M4A) and click Download.

## Keep only the part you want

Turn on "Keep only a clip", then drag along the video's pictures, pick a chapter or type the times. You can take several clips from the same video: each one becomes its own file.

<p align="center"><img src="docs/images/en/clip.webp" width="820" alt="Choosing a clip by dragging along the video's pictures"></p>

## Line up as many as you like

Add links one after another, or import a whole list. Pause a download and pick it up later, even after closing the app: the queue is kept. If some fail, one click tries them again.

<p align="center"><img src="docs/images/en/queue.webp" width="820" alt="The download queue, in dark mode"></p>

## Send videos straight from your browser

With the extension for Chrome, Edge and Brave, a button appears when you move the mouse over a video on YouTube, Twitch, TikTok, X, Instagram, Vimeo and others. One click and the video is in the app. Right-clicking a link works too.

<p align="center"><img src="docs/images/en/extension.webp" width="820" alt="The extension's Download button on a video"></p>

## Convert your files, find your downloads

| Convert | History |
|---|---|
| Drop files or a whole folder and choose the format. | Search, filter, open the folder or download again. |
| ![Convert](docs/images/en/convert.webp) | ![History](docs/images/en/history.webp) |

## And also

- **Playlists and albums**: take everything, or tick only the tracks you want. Next time, only the new ones are downloaded.
- **Spotify and Deezer**: each track is found and downloaded from YouTube Music, with its cover.
- **Lyrics**: added to your music and saved in a synced file, thanks to [LRCLIB](https://lrclib.net).
- **Live streams**: record one and stop whenever you want. The video is kept.
- **Subtitles and sound language**: choose them when a video offers several.
- **Sponsored parts**: cut them out of YouTube videos, thanks to [SponsorBlock](https://sponsor.ajay.app) (optional).
- **Phone**: scan a QR code to get the file on your phone, over the same Wi-Fi.
- **Six languages**: English, French, Spanish, German, Italian and Portuguese. Light or dark, with a choice of colors.
- **Always up to date**: on Windows the app updates itself. On a Mac it tells you when a new version is out.

## Install

Everything is on the [Releases page](https://github.com/TGGSIO/MediaGrabber/releases/latest). Take the file that matches your computer:

| Computer | File | You need |
|---|---|---|
| Windows | `MediaGrabber_Setup_v2.6.exe` | Windows 10 or 11 |
| Mac with an Apple chip (M1 or later) | `MediaGrabber_v2.6.0_Mac_Apple.dmg` | macOS 13 or later |
| Mac with an Intel processor | `MediaGrabber_v2.6.0_Mac_Intel.dmg` | macOS 12 or later |

**Windows**: run the file, choose your language and follow the steps. No admin rights needed.

**Mac**: open the file, drag MediaGrabber into Applications, then open it from there. To know which Mac you have: Apple menu, "About This Mac".

> **A warning the first time?** That is normal: the app is not signed, because a certificate costs money every year.
> - On Windows, click "More info", then "Run anyway".
> - On a Mac, open System Settings, "Privacy & Security", scroll down and click "Open Anyway".

**Browser extension**: in the app, open Settings, "Browser extension", click Install and follow the four steps shown.

## Questions

<details>
<summary>Where do my files go?</summary>

Into your Downloads folder. You can choose another one before each download, on the "Save in" line.

</details>

<details>
<summary>YouTube asks me to sign in. What do I do?</summary>

In Settings, under YouTube, turn on "Use the browser's sign-in" and choose the browser where you are signed in to YouTube.

</details>

<details>
<summary>What do I need for Spotify?</summary>

A free Spotify key, created once in 2 minutes: the app shows you how in Settings. On a Mac, Spotify links need an Apple chip. YouTube Music and Deezer work without a key.

</details>

<details>
<summary>What does the app send over the internet?</summary>

MediaGrabber collects nothing about you: no account, no statistics. It only contacts the sites you download from, GitHub to look for updates, [LRCLIB](https://lrclib.net) for lyrics, and [SponsorBlock](https://sponsor.ajay.app) if you turn that option on. The extension only hands links to the app on your computer.

Your Spotify key stays on your computer. It is encrypted on Windows, but not on a Mac.

</details>

<details>
<summary>Windows says WebView2 is missing</summary>

It is a free Microsoft component, already present on Windows 11 and most Windows 10 PCs. If it is missing, the app opens its download page.

</details>

## For developers

<details>
<summary>Run from source</summary>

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

On a Mac, use `python3`, and run `download_mac.py` instead of the three `download_` scripts.

</details>

<details>
<summary>Build the installers</summary>

- `build.bat` creates the app in `dist\MediaGrabber\`.
- `build_installer.bat` creates the installer in `installer_output\` (uses Inno Setup).
- On a Mac, `bash build_mac.sh` creates the app and its `.dmg` file in `installer_output/`.
- `python build_extension.py` creates the extension files.

</details>

<details>
<summary>Run the tests</summary>

Run `lancer_tests.bat`: over 500 checks on the interface, the queue, the languages, the updates and real YouTube downloads. It uses a temporary config, so your real settings and history are not touched. An internet connection is needed.

</details>

<details>
<summary>Project layout</summary>

```
mediagrabber.py            entry point
mediagrabber_app/          app code (storage, updates, texts)
mediagrabber_app/langues/  translations
mediagrabber_app/engine/   downloads, conversion, history, settings
mediagrabber_app/window/   the app window (Windows and Mac)
mediagrabber_app/web/      the interface (HTML, CSS, JavaScript)
extension/                 the browser extension
tests/                     automated tests
```

</details>

## Thanks

MediaGrabber is built on [yt-dlp](https://github.com/yt-dlp/yt-dlp), [FFmpeg](https://ffmpeg.org), [spotDL](https://github.com/spotDL/spotify-downloader), [Deno](https://deno.com) and [pywebview](https://pywebview.flowrl.com). Thank you to the people who make them.

## Use it fairly

Only download content you have the right to download. Respect copyright law and the terms of service of each site.

The videos shown in the images are made-up examples. MediaGrabber is not affiliated with the sites and brands mentioned here.

Released under the [MIT license](LICENSE).
