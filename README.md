<p align="center"><img src="docs/logo.png" width="120" alt=""></p>

<h1 align="center">MediaGrabber</h1>

<p align="center">Download videos and music from YouTube, Spotify, TikTok, Twitch and more than 1,000 other sites.<br>A free app for Windows, Mac and Linux (beta). No ads, no account.</p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="docs/images/en/button-windows.svg" height="46" alt="Download for Windows"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="docs/images/en/button-mac.svg" height="46" alt="Download for Mac"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta"><img src="docs/images/en/button-linux.svg" height="46" alt="Download for Linux"></a>
</p>

<p align="center"><a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.0-rust-beta">Rust version for Windows (beta)</a></p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="https://img.shields.io/github/v/release/TGGSIO/MediaGrabber?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=version" alt="version"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/_-MIT-0071e3?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=license" alt="license MIT"></a>
</p>

<p align="center"><b>English</b> · <a href="docs/README.fr.md">Français</a> · <a href="docs/README.es.md">Español</a> · <a href="docs/README.de.md">Deutsch</a> · <a href="docs/README.it.md">Italiano</a> · <a href="docs/README.pt.md">Português</a> · <a href="docs/README.nl.md">Nederlands</a> · <a href="docs/README.pl.md">Polski</a> · <a href="docs/README.tr.md">Türkçe</a> · <a href="docs/README.ru.md">Русский</a> · <a href="docs/README.uk.md">Українська</a> · <a href="docs/README.ar.md">العربية</a>‎ · <a href="docs/README.fa.md">فارسی</a>‎ · <a href="docs/README.ur.md">اردو</a>‎ · <a href="docs/README.hi.md">हिन्दी</a> · <a href="docs/README.bn.md">বাংলা</a> · <a href="docs/README.ta.md">தமிழ்</a> · <a href="docs/README.zh.md">简体中文</a> · <a href="docs/README.ja.md">日本語</a> · <a href="docs/README.ko.md">한국어</a> · <a href="docs/README.vi.md">Tiếng Việt</a> · <a href="docs/README.th.md">ไทย</a> · <a href="docs/README.id.md">Bahasa Indonesia</a> · <a href="docs/README.tl.md">Filipino</a> · <a href="docs/README.sw.md">Kiswahili</a></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/en/demo-dark.webp">
    <img src="docs/images/en/demo-light.webp" width="820" alt="Pasting a link, then downloading the video">
  </picture>
</p>

## Contents

- [Overview](#overview)
- [Features](#features)
- [Supported sites](#supported-sites)
- [Install](#install)
- [User guide](#user-guide)
- [Browser extension](#browser-extension)
- [Spotify and Deezer](#spotify-and-deezer)
- [Settings](#settings)
- [Formats](#formats)
- [Troubleshooting](#troubleshooting)
- [Privacy and security](#privacy-and-security)
- [Questions](#questions)
- [For developers](#for-developers)
- [Report a problem](#report-a-problem)
- [Credits](#credits)
- [Code signing policy](#code-signing-policy)
- [License and legal notice](#license-and-legal-notice)

## Overview

MediaGrabber is a desktop app that saves videos and music on your computer. Paste a link, or type a title, choose the format and click Download. Everything happens in one window, with no command line and nothing else to install.

It relies on [yt-dlp](https://github.com/yt-dlp/yt-dlp), the reference tool for downloading from the web, and keeps it up to date by itself. That is what makes it work with more than 1,000 sites.

- **Simple**: a link, a button, a file. Everything else is optional.
- **Free and open**: no ads, no account, no paid version. All the code is here.
- **Private**: nothing is collected. Your history and settings stay on your computer.
- **25 languages**: from English and Spanish to Arabic, Hindi, Chinese and Japanese. The full list is at the top of this page.

### New in version 2.7

- **Subtitles** are now inside the video, as well as in the file next to it.
- **Listen for 10 seconds** before you download.
- The video's **thumbnail** shows in your folder.
- The app **warns you before it starts** if your disk does not have enough room.
- Your computer can **shut down** when everything is done.
- **New options** in Settings: Plays everywhere, Same volume for all songs, Keep chapters, Correct song details, Prevent sleep, and a light or dark theme that follows your computer.

The list of changes for every version is on the [Releases page](https://github.com/TGGSIO/MediaGrabber/releases/latest).

## Features

| Download | |
|---|---|
| Video | MP4, from 480p to the best quality the video offers, up to 4K |
| Audio | MP3 (320 or 192 kbps), WAV or M4A, with title, artist and cover |
| Search | Type a title and pick the video from the YouTube results |
| Playlists and albums | Everything at once, or only the tracks you tick, in their own folder |
| Clips | Keep one or several parts of a video, chosen by dragging, by chapter or by time |
| Live streams | Record one and stop whenever you want |
| Sound language | Choose the dubbed or original version |
| Subtitles | In the language of your choice, inside the video and in a file next to it |
| Lyrics | Added to the MP3 and saved in a synced file |
| Sponsored parts | Cut out of YouTube videos, if you want |

| Organize | |
|---|---|
| Queue | Kept when you close the app, with pause, resume and retry |
| History | Search, filters, download again, export |
| Conversion | 11 file types accepted, 9 output formats, a whole folder at once |
| Phone | Send the file to your phone with a QR code |
| Browser extension | A button on videos in Chrome, Edge and Brave |
| Appearance | Light, dark or automatic, three colors |

## Supported sites

| Site | What works |
|---|---|
| YouTube, YouTube Music | Videos, Shorts, playlists, albums, live streams, search |
| Spotify | Tracks, albums and playlists, with a free key ([how to](#spotify)) |
| Deezer | Tracks, albums and playlists, no account needed |
| TikTok, Instagram, Facebook, X, Reddit | Public videos |
| Twitch | Live streams, past broadcasts and clips |
| Vimeo, Dailymotion, Bilibili | Videos |
| More than 1,000 others | See the [full list](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) |

Music from Spotify and Deezer is not taken from those services: each track is found on YouTube Music and downloaded from there.

Protected services such as Netflix, Disney+ or Prime Video do not work, and will not. Sites also change often: if one stops working, an update of yt-dlp usually fixes it.

## Install

| Computer | File | You need |
|---|---|---|
| Windows | `MediaGrabber_Setup_v2.7.1.exe` | Windows 10 or 11 |
| Mac with an Apple chip (M1 or later) | `MediaGrabber_v2.7.1_Mac_Apple.dmg` | macOS 13 or later |
| Mac with an Intel processor | `MediaGrabber_v2.7.1_Mac_Intel.dmg` | macOS 12 or later |

All the files are on the [Releases page](https://github.com/TGGSIO/MediaGrabber/releases/latest).

Spotify links do not work on a Mac with an Intel processor.

### Windows

1. Download and run the file.
2. Choose your language: the app will use the same one.
3. Follow the steps. No admin rights are needed.

> **"Windows protected your PC"?** That is normal: the installer is not signed, because a certificate costs money every year. Click "More info", then "Run anyway".

The app uses WebView2, a free Microsoft component already present on Windows 11 and most Windows 10 PCs. If it is missing, the app opens its download page.

### Mac

1. Check which Mac you have: Apple menu, "About This Mac".
2. Download the matching file and open it.
3. Drag MediaGrabber into Applications, then open it from there.
4. macOS blocks it the first time, because the app is not signed by Apple. Open System Settings, "Privacy & Security", scroll down and click "Open Anyway".

The app starts in French. To change it, click **FR** at the bottom left and choose your language.

### Check the file you downloaded

The SHA-256 fingerprint of each file is on its release page. To compare it with yours:

```powershell
Get-FileHash .\MediaGrabber_Setup_v2.7.1.exe
```

```bash
shasum -a 256 MediaGrabber_v2.7.1_Mac_Apple.dmg
```

### Update

The app looks for a new version each time it opens. If you click **Later**, it does not mention that version again for a week. On Windows, click **Install**: it closes, updates and reopens. On a Mac, it opens the download page. Your settings and history are kept.

yt-dlp, the download engine, updates by itself in the background.

### Uninstall

- **Windows**: Settings, "Apps", "Installed apps", MediaGrabber, "Uninstall".
- **Mac**: drag MediaGrabber from Applications to the Trash.

Your downloaded files stay where they are. Your settings and history stay too: to erase them, delete the folder shown in [Where things are stored](#where-things-are-stored).

## User guide

### Download a video or music

1. Copy the link of the video in your browser.
2. In **Download**, click **Paste**. The app shows the title, the length and the available qualities.
3. Choose video or audio, then the quality. The app remembers your choice.
4. Check the folder on the **Save in** line. By default, it is your Downloads folder.
5. Click **Download**. When it is done, **Open folder** takes you to the file.

If you have already downloaded this link, the app tells you and shows you the folder.

### Search without a link

Type a title where you would paste a link, then press Enter. Click a result to choose its format.

<p align="center"><img src="docs/images/en/search.webp" width="760" alt="Search results for a title"></p>

### Playlists and albums

Paste the link of the playlist. By default, everything is downloaded, into a folder with the name of the playlist. For a YouTube playlist, click **Choose** to tick only the tracks you want.

If you download the same playlist again later, only the new tracks are added.

<p align="center"><img src="docs/images/en/playlist.webp" width="760" alt="Choosing the tracks of a playlist"></p>

### Keep only a clip

1. Turn on **Keep only a clip**.
2. Type the start and the end, for example `80`, `1:20` or `1:02:03`. Or click **Pictures** and drag along the pictures of the video. If the video has chapters, you can also pick one.
3. For a second clip, click **Add another clip**. Each clip becomes its own file.

<p align="center"><img src="docs/images/en/clip.webp" width="760" alt="Choosing a clip by dragging along the video's pictures"></p>

### Queue, pause and resume

Click **Add to queue** to prepare several downloads, then **Download all**. You can also click **Import a list of links** to add a text file with one link per line.

The pause button stops a download without losing what has already arrived. The queue is kept when you close the app, so you can finish the next day. **Try failed ones again** restarts everything that failed.

Clips and live streams cannot be paused.

During a download, you can turn on **Shut down the computer when done**. You then have one minute to change your mind. The app never remembers this choice.

<p align="center"><img src="docs/images/en/queue.webp" width="760" alt="The download queue, in dark mode"></p>

### Live streams and sound language

- **Live stream**: paste its link and click **Record the live stream**. Click **Stop and keep** whenever you want: the video is kept.
- **Sound language**: when a video has several, a **Sound language** line appears. The original version is chosen by default.

### Convert files

In **Convert**, drop files or a whole folder, choose the format and click **Convert**. Your original files are not changed.

If a file with the same name is already in the destination folder, it is kept: the new one gets a number, for example “title (2)”. Your files are never overwritten.

<p align="center"><img src="docs/images/en/convert.webp" width="760" alt="The Convert tab with four files"></p>

### History

**History** keeps the list of your downloads. You can search, filter by type or by site, open the folder, download again, or export everything as a CSV file that opens in Excel. Clearing the history does not delete your files.

<p align="center"><img src="docs/images/en/history.webp" width="760" alt="The History tab"></p>

### Send to your phone

When a download is done, click **Send to phone** and scan the code with your phone. Both devices must be on the same Wi-Fi. Only the files you just downloaded can be reached, at an address that is hard to guess, until you click **Stop sharing**.

<p align="center"><img src="docs/images/en/phone.webp" width="760" alt="The QR code shown after a download"></p>

### Shortcuts

| Action | How |
|---|---|
| Search, or confirm | Enter |
| Clear the link, close a menu | Esc |
| Move the start or end of a clip by 1 second | Up and down arrows, or the mouse wheel |
| Move it by 10 seconds | Shift with the arrows |
| Add links | Drop a link or a text file on the window |
| Convert files | Drop videos, music or a folder on the window |

## Browser extension

The extension is a small button added to your browser. It comes with the app, from version 2.6.

A button appears when you move the mouse over a video on YouTube, Twitch, TikTok, X, Instagram, Facebook, Reddit, Vimeo, Dailymotion or Bilibili. One click sends the video to MediaGrabber, which opens by itself if it is closed.

<p align="center"><img src="docs/images/en/extension.webp" width="760" alt="The extension's button on a video"></p>

**To install it** in Chrome, Edge or Brave:

1. In the app, open **Settings**, **Browser extension**, and click **Install**. A window opens with a folder named "Extension MediaGrabber".
2. In your browser, type `chrome://extensions` in the address bar.
3. Turn on "Developer mode" on that page.
4. Drag the folder onto the page.
5. Open a video, on YouTube for example, and move the mouse over it: the button appears at its top left.

<p align="center"><img src="docs/images/en/extension-install.webp" width="760" alt="Installing the extension: the Install button in Settings, then the folder dragged onto the browser's page"></p>

**Two other ways to use it:**

- Right-click a link or a page, then **Download with MediaGrabber**.
- Click the MediaGrabber icon in the browser bar: **Open in MediaGrabber** lets you choose the format, **Download right away** uses your last one. You can also hide the button on videos there.

The extension only gives the link to the app on your computer. It sends nothing over the internet.

## Spotify and Deezer

### Spotify

Spotify asks for a free key. You create it once, in 2 minutes:

1. Open the [Spotify developer page](https://developer.spotify.com/dashboard) and sign in.
2. Click "Create app" and give it a name, for example MediaGrabber.
3. In "Redirect URI", write `http://localhost:8888/callback`
4. Copy the Client ID and the Client Secret into **Settings**, **Spotify**.

Then paste a link to a track, an album or a playlist. The music arrives as MP3, with its cover. On a Mac, Spotify links need an Apple chip.

### Deezer

Nothing to set up: paste a link to a track, an album or a playlist. If some tracks cannot be found, the app lists them in a text file in the same folder.

## Settings

<p align="center"><img src="docs/images/en/settings.webp" width="760" alt="The Settings tab"></p>

| Setting | What it does | At first |
|---|---|---|
| **Theme**, **Color** | Light, dark or the same as your computer; blue, green or dark blue | Dark, blue |
| **Language** | Language of the app | The installer's |
| **Maximum speed** | Limits downloads, from 1 to 20 MB/s | Unlimited |
| **Playlists: only get what is new** | Skips the tracks you already have | On |
| **Offer copied links** | Offers to download a link as soon as you copy it | On (Mac: off) |
| **Prevent sleep** | The computer stays awake during downloads. The screen can still turn off | Off |
| **Plays everywhere** | For iPhones, TVs and older devices. Most often, 1080p at most | Off |
| **Subtitles** | Official only, or automatic too | None |
| **Subtitle language** | 25 languages. Shown when subtitles are on | The app's language |
| **Keep chapters** | Jump from one part of the video to another, if it has chapters | Off |
| **Cut sponsored parts** | Removes the sponsored parts reported on SponsorBlock | Off |
| **Add lyrics to music** | Looks for the lyrics of each song | On |
| **Same volume for all songs** | Songs that are too loud are turned down, quiet ones are turned up | Off |
| **Correct song details** | When a song is done, a button lets you change its title, artist and cover | Off |
| **Use the browser's sign-in** | Uses your sign-in for videos that require it | None |
| **Tracks downloaded at once** | Deezer tracks downloaded at the same time, from 1 to 10 | 3 |
| **Check automatically** | Looks for new versions of the app and of yt-dlp | On |

## Formats

| Download | Good to know |
|---|---|
| MP4, best quality | The highest quality of the video, up to 4K. The file can be large |
| MP4 1440p, 1080p, 720p, 480p | If this quality does not exist, the app takes the closest one below and tells you |
| MP3 320 or 192 kbps | Works everywhere |
| M4A | Lighter than MP3 for the same quality |
| WAV | Large file, for editing. It does not improve the original sound |

| Convert | Formats |
|---|---|
| From | MP4, MKV, WEBM, AVI, MOV, MP3, M4A, WAV, FLAC, OGG, OPUS |
| To | MP3, MP4, WAV, M4A, AVI, MKV, WEBM, OGG, FLAC |

## Troubleshooting

| Problem | Solution |
|---|---|
| YouTube asks for a sign-in, or thinks you are a bot | In **Settings**, **YouTube**, turn on **Use the browser's sign-in** and choose the browser where you are signed in. Firefox is the most reliable |
| The browser's sign-in cannot be read | Close the browser completely, or choose Firefox or a cookies.txt file |
| A download fails | Try again. Then, in **Settings**, **Updates**, click **Check now** and restart the app |
| A video does not play, or has no sound | Your player does not know its format. Open it with [VLC](https://www.videolan.org), or convert it to MP4 in the app. For the next videos, turn on **Plays everywhere** in Settings |
| Spotify links do not work | Check your key in **Settings**, **Spotify** |
| The extension's button does not appear | Reload the page. Then check that it is turned on, by clicking the MediaGrabber icon in the browser |
| The extension says the app is not answering | Open the app, then **Settings**, **Browser extension**, and click **Install** again |
| The phone cannot open the page | Put both devices on the same Wi-Fi, and let MediaGrabber through if Windows Firewall asks |

If the problem remains, [report it](#report-a-problem).

## Privacy and security

MediaGrabber collects nothing: no account, no statistics, no advertising. It only contacts these services:

| Service | Why | When |
|---|---|---|
| The site of the video | To download it | When you paste a link |
| YouTube | To search, and to find Spotify and Deezer music | When you search or download |
| GitHub | To look for updates | Each time the app opens, can be turned off |
| Spotify, Deezer | To read the titles of an album or a playlist | With their links |
| [LRCLIB](https://lrclib.net) | To find lyrics, with the artist and the title | With music, can be turned off |
| [SponsorBlock](https://sponsor.ajay.app) | To know the sponsored parts | Only if you turn it on |

### Where things are stored

| Computer | Settings, history and logs |
|---|---|
| Windows | `%APPDATA%\MediaGrabber` |
| Mac | `~/Library/Application Support/MediaGrabber` |

Your Spotify key is kept in this folder and only used with Spotify. It is encrypted on Windows, but not on a Mac.

## Questions

<details>
<summary>Is it really free?</summary>

Yes. There is no paid version, no ads and no donation request in the app.

</details>

<details>
<summary>Is it legal?</summary>

The app is a tool. What matters is what you download: your own videos, free content or content you have permission to save are fine. Copyright law and the terms of each site still apply, and they differ from one country to another.

</details>

<details>
<summary>Why does my antivirus or Windows show a warning?</summary>

Because the app is not signed and few people have downloaded it yet. You can read all the code here, build the app yourself, or compare the fingerprint of your file with the one on the release page.

</details>

<details>
<summary>Is there a version for Android, iPhone or Linux?</summary>

For Linux, yes: a [test version (beta)](https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta) is available. For Android and iPhone, no.

</details>

<details>
<summary>Can I use several languages, or change later?</summary>

Yes. Click the two letters at the bottom left of the window, even during a download.

</details>

## For developers

The app is written in Python. Its window shows a local web page, through [pywebview](https://pywebview.flowrl.com), which talks to the engine.

```mermaid
flowchart LR
  E[Browser extension] -->|link| M
  P[Interface<br>HTML, CSS, JavaScript] <--> M[Engine<br>Python]
  M --> Y[yt-dlp and Deno]
  M --> S[spotDL]
  M --> F[FFmpeg]
```

### Run from source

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

### Build the installers

| Command | Result |
|---|---|
| `build.bat` | The Windows app, in `dist\MediaGrabber\` |
| `build_installer.bat` | The Windows installer, in `installer_output\` (needs [Inno Setup](https://jrsoftware.org/isinfo.php)) |
| `bash build_mac.sh` | The Mac app and its `.dmg` file, on a Mac |
| `bash build_linux.sh` | The Linux app, a single `.AppImage` file, on Linux |
| `python build_extension.py` | The extension files |

### Tests

`lancer_tests.bat` runs more than 500 checks: interface, queue, languages, conversion, updates and real YouTube downloads. It uses temporary folders, so your own settings and history are not touched. It needs an internet connection.

The Mac version is built and tested on GitHub's Macs, by `.github/workflows/mac.yml`.

### Project layout

```
mediagrabber.py             entry point
mediagrabber_app/           storage, updates, lyrics, sharing
mediagrabber_app/langues/   translations
mediagrabber_app/engine/    downloads, conversion, history, settings
mediagrabber_app/window/    the window (Windows, Mac and Linux)
mediagrabber_app/web/       the interface
extension/                  the browser extension
installateur/               installer texts for the languages Inno Setup lacks
tests/                      automated tests
```

### Add a language

1. Copy `mediagrabber_app/langues/es.py` and translate its texts.
2. Add the language to `LANGUAGES` and `_MORE` in `mediagrabber_app/i18n.py`, to `LOCALES` in `mediagrabber_app/web/js/base.js`, and to `LANGUAGES` in `gen_build_files.py`.
3. Translate `extension/_locales/en/messages.json` in a new folder.
4. Run `python tests/test_app.py`: it points out missing texts.

## Report a problem

Open an [issue](https://github.com/TGGSIO/MediaGrabber/issues) and give:

- your version of MediaGrabber and of Windows or macOS;
- what you did, and the link if it is not private;
- the error report: **Settings**, **Help**, **Error report**, **Copy**.

Read the report before posting it: it contains the latest activity of the app, including links. Never post your Spotify key or a cookies.txt file.

Corrections to the translations are welcome too: they have not been proofread by native speakers yet.

## Credits

| Project | Role | License |
|---|---|---|
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Downloads | Unlicense |
| [FFmpeg](https://ffmpeg.org) | Conversion and clips | GPL |
| [spotDL](https://github.com/spotDL/spotify-downloader) | Spotify links | MIT |
| [Deno](https://deno.com) | Helps yt-dlp with YouTube | MIT |
| [pywebview](https://pywebview.flowrl.com) | The window | BSD |
| [LRCLIB](https://lrclib.net) | Lyrics | Free service |
| [SponsorBlock](https://sponsor.ajay.app) | Sponsored parts | CC BY-NC-SA 4.0 |
| [Inter](https://rsms.me/inter/) | Font | OFL |

## Code signing policy

The current versions are not signed yet. We are asking the SignPath Foundation, which signs open source projects for free, to sign the next Windows versions. If they accept, this policy will apply:

> Free code signing provided by [SignPath.io](https://signpath.io), certificate by [SignPath Foundation](https://signpath.org).

- **Committer, reviewer and approver**: [TGGSIO](https://github.com/TGGSIO). Changes proposed by anyone else are reviewed before being accepted, and each signed version is approved by hand.
- **Origin of the files**: signed versions are built on GitHub's machines from the code published here, by [`windows.yml`](https://github.com/TGGSIO/MediaGrabber/blob/windows/.github/workflows/windows.yml). FFmpeg, spotDL and Deno are included as published by their own projects, in fixed versions whose fingerprint is checked. They are not signed in our name.
- **Privacy**: MediaGrabber collects nothing. The services it contacts, and those you can turn off, are listed in [Privacy and security](#privacy-and-security).
- **Uninstalling**: see [Uninstall](#uninstall).

The Mac version is not covered by this policy.

## License and legal notice

MediaGrabber is released under the [MIT license](LICENSE).

Only download content you have the right to download. Respect copyright law and the terms of service of each site. MediaGrabber is not affiliated with the sites and brands mentioned here. The videos shown in the images are made-up examples.
