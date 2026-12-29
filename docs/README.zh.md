<p align="center"><img src="logo.png" width="120" alt=""></p>

<h1 align="center">MediaGrabber</h1>

<p align="center">从 YouTube、Spotify、TikTok、Twitch 以及 1000 多个其他网站下载视频和音乐。<br>适用于 Windows、Mac 和 Linux（beta）的免费应用。没有广告，无需账号。</p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/zh/button-windows.svg" height="46" alt="下载 Windows 版"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/zh/button-mac.svg" height="46" alt="下载 Mac 版"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta"><img src="images/zh/button-linux.svg" height="46" alt="下载 Linux 版"></a>
</p>

<p align="center"><a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.0-rust-beta">Windows 的 Rust 版（beta）</a></p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="https://img.shields.io/github/v/release/TGGSIO/MediaGrabber?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=%E7%89%88%E6%9C%AC" alt="版本"></a>
  <a href="../LICENSE"><img src="https://img.shields.io/badge/_-MIT-0071e3?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=%E8%AE%B8%E5%8F%AF%E8%AF%81" alt="许可证 MIT"></a>
</p>

<p align="center"><a href="../README.md">English</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a> · <a href="README.de.md">Deutsch</a> · <a href="README.it.md">Italiano</a> · <a href="README.pt.md">Português</a> · <a href="README.nl.md">Nederlands</a> · <a href="README.pl.md">Polski</a> · <a href="README.tr.md">Türkçe</a> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <a href="README.ar.md">العربية</a>‎ · <a href="README.fa.md">فارسی</a>‎ · <a href="README.ur.md">اردو</a>‎ · <a href="README.hi.md">हिन्दी</a> · <a href="README.bn.md">বাংলা</a> · <a href="README.ta.md">தமிழ்</a> · <b>简体中文</b> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.vi.md">Tiếng Việt</a> · <a href="README.th.md">ไทย</a> · <a href="README.id.md">Bahasa Indonesia</a> · <a href="README.tl.md">Filipino</a> · <a href="README.sw.md">Kiswahili</a></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/zh/demo-dark.webp">
    <img src="images/zh/demo-light.webp" width="820" alt="粘贴链接，然后下载视频">
  </picture>
</p>

## 目录

- [概览](#概览)
- [功能](#功能)
- [支持的网站](#支持的网站)
- [安装](#安装)
- [使用指南](#使用指南)
- [浏览器扩展](#浏览器扩展)
- [Spotify 和 Deezer](#spotify-和-deezer)
- [设置](#设置)
- [格式](#格式)
- [故障排除](#故障排除)
- [隐私与安全](#隐私与安全)
- [常见问题](#常见问题)
- [开发者信息](#开发者信息)
- [报告问题](#报告问题)
- [致谢](#致谢)
- [许可证和法律声明](#许可证和法律声明)

## 概览

MediaGrabber 是一款桌面应用，可以把视频和音乐保存到你的电脑。粘贴链接或输入标题，选择格式，然后点击“下载”。一切都在一个窗口里完成，不需要命令行，也不用安装其他东西。

它基于 [yt-dlp](https://github.com/yt-dlp/yt-dlp)，这是从网上下载的首选工具，应用会自动让它保持最新。正因如此，它支持 1000 多个网站。

- **简单**：一个链接，一个按钮，一个文件。其他一切都是可选的。
- **免费开放**：没有广告，无需账号，没有付费版。全部代码都在这里。
- **私密**：不收集任何信息。历史记录和设置都留在你的电脑上。
- **25 种语言**：从中文、英语到阿拉伯语、印地语、西班牙语和日语。完整列表在本页顶部。

### 2.7 版新内容

- **字幕**现在除了旁边的文件，也放在视频里。
- 下载前可以**试听 10 秒**。
- 视频的**缩略图**会显示在文件夹里。
- 如果磁盘空间不足，应用会**在开始前提醒你**。
- 全部完成后，电脑可以**自动关机**。
- 设置中的**新选项**：到处都能播放、所有歌曲音量一致、保留章节、更正歌曲信息、防止电脑睡眠，以及跟随电脑的浅色或深色主题。

每个版本的更新内容见[发布页面](https://github.com/TGGSIO/MediaGrabber/releases/latest)。

## 功能

| 下载 | |
|---|---|
| 视频 | MP4，从 480p 到视频的最高画质，最高 4K |
| 音频 | MP3（320 或 192 kbps）、WAV 或 M4A，带标题、歌手和封面 |
| 搜索 | 输入标题，从 YouTube 结果中选择视频 |
| 播放列表和专辑 | 一次全部下载，或只下载勾选的曲目，放在单独的文件夹里 |
| 片段 | 保留视频的一段或几段，可以拖动选择，也可以按章节或时间选择 |
| 直播 | 录制直播，随时停止 |
| 声音语言 | 选择配音版或原版 |
| 字幕 | 使用你选择的语言，放在视频里，也放在旁边的文件里 |
| 歌词 | 写入 MP3，并保存为同步歌词文件 |
| 赞助内容 | 如果你愿意，可从 YouTube 视频中剪掉 |

| 管理 | |
|---|---|
| 队列 | 关闭应用后仍会保留，支持暂停、继续和重试 |
| 历史记录 | 搜索、筛选、重新下载、导出 |
| 转换 | 支持 11 种文件类型、9 种输出格式，可一次处理整个文件夹 |
| 手机 | 用二维码把文件发送到手机 |
| 浏览器扩展 | 在 Chrome、Edge 和 Brave 的视频上显示一个按钮 |
| 外观 | 浅色、深色或自动，三种颜色 |

## 支持的网站

| 网站 | 支持的内容 |
|---|---|
| YouTube, YouTube Music | 视频、Shorts、播放列表、专辑、直播、搜索 |
| Spotify | 曲目、专辑和播放列表，需要免费密钥（[获取方法](#spotify)） |
| Deezer | 曲目、专辑和播放列表，无需账号 |
| TikTok, Instagram, Facebook, X, Reddit | 公开视频 |
| Twitch | 直播、往期直播和剪辑 |
| Vimeo, Dailymotion, Bilibili | 视频 |
| 其他 1000 多个网站 | 查看[完整列表](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) |

Spotify 和 Deezer 的音乐并不是从这些服务获取的：每首曲目都会在 YouTube Music 上查找并从那里下载。

Netflix、Disney+、Prime Video 等受保护的服务不支持，以后也不会支持。网站也经常变化：如果某个网站不能用了，更新 yt-dlp 通常就能解决。

## 安装

| 电脑 | 文件 | 系统要求 |
|---|---|---|
| Windows | `MediaGrabber_Setup_v2.7.1.exe` | Windows 10 或 11 |
| Apple 芯片的 Mac（M1 或更新） | `MediaGrabber_v2.7.1_Mac_Apple.dmg` | macOS 13 或更新版本 |
| Intel 处理器的 Mac | `MediaGrabber_v2.7.1_Mac_Intel.dmg` | macOS 12 或更新版本 |

所有文件都在[发布页面](https://github.com/TGGSIO/MediaGrabber/releases/latest)。

Spotify 链接无法在 Intel 处理器的 Mac 上使用。

### Windows

1. 下载文件并运行。
2. 选择语言：应用会使用同一种语言。
3. 按步骤操作。不需要管理员权限。

> **“Windows 已保护你的电脑”？** 这很正常：安装程序没有签名，因为证书每年都要花钱。点击“更多信息”，再点击“仍要运行”。

应用使用 WebView2，这是 Microsoft 的免费组件，Windows 11 和大多数 Windows 10 电脑上已经有了。如果缺少它，应用会打开它的下载页面。

### Mac

1. 查看你的 Mac 型号：苹果菜单，“关于本机”。
2. 下载对应的文件并打开。
3. 把 MediaGrabber 拖到“应用程序”，然后从那里打开。
4. 第一次打开时 macOS 会阻止，因为应用没有 Apple 签名。打开“系统设置”，“隐私与安全性”，向下滚动，点击“仍要打开”。

应用启动时是法语。要更改语言，点击左下角的 **FR**，然后选择你的语言。

### 检查下载的文件

每个文件的 SHA-256 指纹都在它的发布页面上。要与你的文件比较：

```powershell
Get-FileHash .\MediaGrabber_Setup_v2.7.1.exe
```

```bash
shasum -a 256 MediaGrabber_v2.7.1_Mac_Apple.dmg
```

### 更新

应用每次打开时都会查找新版本。如果点击 **以后再说**，一周内不会再提示该版本。在 Windows 上，点击 **安装**：应用会关闭、更新并重新打开。在 Mac 上会打开下载页面。设置和历史记录都会保留。

下载引擎 yt-dlp 会在后台自动更新。

### 卸载

- **Windows**：设置，“应用”，“安装的应用”，MediaGrabber，“卸载”。
- **Mac**：把 MediaGrabber 从“应用程序”拖到废纸篓。

已下载的文件会留在原处。设置和历史记录也会保留：要清除它们，请删除[存储位置](#存储位置)中列出的文件夹。

## 使用指南

### 下载视频或音乐

1. 在浏览器中复制视频链接。
2. 在 **下载** 中点击 **粘贴**。应用会显示标题、时长和可用画质。
3. 选择视频或音频，再选择画质。应用会记住你的选择。
4. 检查 **保存到** 一行的文件夹。默认是你的“下载”文件夹。
5. 点击 **下载**。完成后，**打开文件夹** 会带你找到文件。

如果这个链接已经下载过，应用会告诉你，并显示所在文件夹。

### 不用链接直接搜索

在粘贴链接的地方输入标题，然后按 Enter。点击一个结果来选择格式。

<p align="center"><img src="images/zh/search.webp" width="760" alt="按标题搜索的结果"></p>

### 播放列表和专辑

粘贴播放列表的链接。默认会全部下载到以播放列表命名的文件夹。对于 YouTube 播放列表，点击 **选择** 可以只勾选想要的曲目。

以后再次下载同一个播放列表时，只会添加新曲目。

<p align="center"><img src="images/zh/playlist.webp" width="760" alt="选择播放列表中的曲目"></p>

### 只保留一个片段

1. 打开 **只保留一个片段**。
2. 输入开始和结束时间，例如 `80`、`1:20` 或 `1:02:03`。或者点击 **画面**，在视频画面上拖动。如果视频有章节，也可以直接选择一章。
3. 要添加第二个片段，点击 **再添加一个片段**。每个片段都会成为单独的文件。

<p align="center"><img src="images/zh/clip.webp" width="760" alt="在视频画面上拖动来选择片段"></p>

### 队列、暂停和继续

点击 **加入队列** 准备多个下载，然后点击 **全部下载**。也可以点击 **导入链接列表**，添加每行一个链接的文本文件。

暂停按钮会停止下载，已下载的部分不会丢失。关闭应用后队列会保留，第二天可以接着下载。**重试失败项** 会重新开始所有失败的下载。

片段和直播不能暂停。

下载时，可以打开“**完成后关闭电脑**”。之后你有一分钟时间改变主意。应用不会记住这个选择。

<p align="center"><img src="images/zh/queue.webp" width="760" alt="深色模式下的下载队列"></p>

### 直播和声音语言

- **直播**：粘贴链接并点击 **录制直播**。随时点击 **停止并保留**：视频会保留下来。
- **声音语言**：视频有多种语言时，会出现 **声音语言** 一行。默认选择原版。

### 转换文件

在 **转换** 中放入文件或整个文件夹，选择格式，然后点击 **转换**。原始文件不会改变。

如果目标文件夹中已有同名文件，它会被保留：新文件会加上编号，例如“标题 (2)”。你的文件绝不会被覆盖。

<p align="center"><img src="images/zh/convert.webp" width="760" alt="包含四个文件的“转换”标签页"></p>

### 历史记录

**历史记录** 保存下载列表。你可以搜索、按类型或网站筛选、打开文件夹、重新下载，或把全部内容导出为可用 Excel 打开的 CSV 文件。清除历史记录不会删除文件。

<p align="center"><img src="images/zh/history.webp" width="760" alt="“历史记录”标签页"></p>

### 发送到手机

下载完成后，点击 **发送到手机**，用手机扫描二维码。两台设备必须在同一个 Wi-Fi 下。只能访问刚刚下载的文件，地址很难猜到，直到你点击 **停止分享** 为止。

<p align="center"><img src="images/zh/phone.webp" width="760" alt="下载后显示的二维码"></p>

### 快捷键

| 操作 | 方法 |
|---|---|
| 搜索或确认 | Enter |
| 清除链接，关闭菜单 | Esc |
| 把片段的开始或结束移动 1 秒 | 上下方向键或鼠标滚轮 |
| 移动 10 秒 | Shift 加方向键 |
| 添加链接 | 把链接或文本文件拖到窗口上 |
| 转换文件 | 把视频、音乐或文件夹拖到窗口上 |

## 浏览器扩展

扩展是添加到浏览器里的一个小按钮。从 2.6 版开始随应用提供。

当鼠标移到 YouTube、Twitch、TikTok、X、Instagram、Facebook、Reddit、Vimeo、Dailymotion 或 Bilibili 的视频上时，会出现一个按钮。点击一下就能把视频发送到 MediaGrabber；如果应用没有打开，它会自动打开。

<p align="center"><img src="images/zh/extension.webp" width="760" alt="视频上的扩展按钮"></p>

在 Chrome、Edge 或 Brave 中**安装**：

1. 在应用中打开 **设置**，**浏览器扩展**，点击 **安装**。会打开一个窗口，里面有名为“Extension MediaGrabber”的文件夹。
2. 在浏览器地址栏中输入 `chrome://extensions`。
3. 在该页面打开“开发者模式”。
4. 把文件夹拖到该页面上。
5. 打开一个视频，例如 YouTube 上的视频，把鼠标移上去：按钮会出现在左上角。

<p align="center"><img src="images/zh/extension-install.webp" width="760" alt="安装扩展：“设置”中的安装按钮，然后把文件夹拖到浏览器页面上"></p>

**另外两种用法：**

- 右键点击链接或页面，然后选择 **用 MediaGrabber 下载**。
- 点击浏览器工具栏上的 MediaGrabber 图标：**在 MediaGrabber 中打开** 可以选择格式，**立即下载** 使用上次的格式。你也可以在那里隐藏视频上的按钮。

扩展只会把链接交给你电脑上的应用，不会通过互联网发送任何内容。

## Spotify 和 Deezer

### Spotify

Spotify 需要一个免费密钥。只需创建一次，2 分钟即可：

1. 打开 [Spotify 开发者页面](https://developer.spotify.com/dashboard)并登录。
2. 点击“Create app”并起个名字，例如 MediaGrabber。
3. 在“Redirect URI”中填写 `http://localhost:8888/callback`
4. 把 Client ID 和 Client Secret 复制到 **设置**，**Spotify**。

然后粘贴曲目、专辑或播放列表的链接。音乐会保存为带封面的 MP3。在 Mac 上，Spotify 链接需要 Apple 芯片。

### Deezer

无需任何设置：粘贴曲目、专辑或播放列表的链接即可。如果有些曲目找不到，应用会把它们列在同一文件夹的文本文件中。

## 设置

<p align="center"><img src="images/zh/settings.webp" width="760" alt="“设置”标签页"></p>

| 设置项 | 作用 | 初始值 |
|---|---|---|
| **主题**, **颜色** | 浅色、深色或跟随电脑；蓝色、绿色或深蓝色 | 深色，蓝色 |
| **语言** | 应用的语言 | 与安装程序相同 |
| **最高速度** | 限制下载速度，从 1 到 20 MB/s | 不限速 |
| **播放列表：只下载新增** | 跳过你已经有的曲目 | 开 |
| **复制链接后提示下载** | 复制链接后立即提示下载 | 开（Mac：关） |
| **防止电脑睡眠** | 下载期间电脑保持唤醒，屏幕可以关闭 | 关 |
| **到处都能播放** | 适用于 iPhone、电视和较旧的设备。通常最高 1080p | 关 |
| **字幕** | 仅官方字幕，或也包括自动字幕 | 无 |
| **字幕语言** | 25 种语言。开启字幕后显示 | 应用的语言 |
| **保留章节** | 如果视频有章节，可在各部分之间跳转 | 关 |
| **剪掉赞助内容** | 去掉 SponsorBlock 上标记的赞助内容 | 关 |
| **为音乐添加歌词** | 查找每首歌的歌词 | 开 |
| **所有歌曲音量一致** | 声音太大的歌曲会调低，太小的会调高 | 关 |
| **更正歌曲信息** | 完成后，可通过按钮修改标题、歌手和封面 | 关 |
| **使用浏览器的登录状态** | 对需要登录的视频使用你的登录状态 | 无 |
| **同时下载的曲目数** | 同时下载的 Deezer 曲目数，从 1 到 10 | 3 |
| **自动检查** | 查找应用和 yt-dlp 的新版本 | 开 |

## 格式

| 下载 | 须知 |
|---|---|
| MP4，最高画质 | 视频的最高画质，最高 4K。文件可能很大 |
| MP4 1440p, 1080p, 720p, 480p | 如果没有该画质，应用会选择低一级中最接近的画质并告诉你 |
| MP3 320 或 192 kbps | 到处都能播放 |
| M4A | 同等音质下比 MP3 更小 |
| WAV | 文件较大，适合编辑。不会改善原始音质 |

| 转换 | 格式 |
|---|---|
| 从 | MP4, MKV, WEBM, AVI, MOV, MP3, M4A, WAV, FLAC, OGG, OPUS |
| 到 | MP3, MP4, WAV, M4A, AVI, MKV, WEBM, OGG, FLAC |

## 故障排除

| 问题 | 解决方法 |
|---|---|
| YouTube 要求登录，或认为你是机器人 | 在 **设置**，**YouTube** 中打开 **使用浏览器的登录状态**，选择你已登录的浏览器。Firefox 最可靠 |
| 无法读取浏览器的登录状态 | 完全关闭浏览器，或选择 Firefox 或 cookies.txt 文件 |
| 下载失败 | 再试一次。然后在 **设置**，**更新** 中点击 **立即检查**，并重启应用 |
| 视频无法播放或没有声音 | 你的播放器不支持该格式。用 [VLC](https://www.videolan.org) 打开，或在应用中转换为 MP4。以后的视频，请在设置中打开“**到处都能播放**” |
| Spotify 链接不能用 | 在 **设置**，**Spotify** 中检查密钥 |
| 扩展按钮没有出现 | 刷新页面。然后点击浏览器中的 MediaGrabber 图标，确认按钮已打开 |
| 扩展提示应用没有响应 | 打开应用，进入 **设置**，**浏览器扩展**，再次点击 **安装** |
| 手机打不开页面 | 让两台设备连接同一个 Wi-Fi；如果 Windows 防火墙询问，请允许 MediaGrabber |

如果问题仍然存在，请[告诉我们](#报告问题)。

## 隐私与安全

MediaGrabber 不收集任何信息：没有账号，没有统计，没有广告。它只连接以下服务：

| 服务 | 用途 | 时间 |
|---|---|---|
| 视频所在的网站 | 下载视频 | 粘贴链接时 |
| YouTube | 搜索，以及查找 Spotify 和 Deezer 的音乐 | 搜索或下载时 |
| GitHub | 查找更新 | 每次打开应用时，可以关闭 |
| Spotify, Deezer | 读取专辑或播放列表的标题 | 使用它们的链接时 |
| [LRCLIB](https://lrclib.net) | 按歌手和标题查找歌词 | 下载音乐时，可以关闭 |
| [SponsorBlock](https://sponsor.ajay.app) | 获取赞助内容的位置 | 仅在你打开此功能时 |

### 存储位置

| 电脑 | 设置、历史记录和日志 |
|---|---|
| Windows | `%APPDATA%\MediaGrabber` |
| Mac | `~/Library/Application Support/MediaGrabber` |

你的 Spotify 密钥保存在这个文件夹中，只用于 Spotify。它在 Windows 上是加密的，在 Mac 上没有加密。

## 常见问题

<details>
<summary>真的免费吗？</summary>

是的。没有付费版，没有广告，应用里也没有捐款请求。

</details>

<details>
<summary>合法吗？</summary>

这款应用只是一个工具，关键在于你下载什么：自己的视频、自由内容或允许你保存的内容都没问题。版权法和各网站的条款依然适用，而且各国有所不同。

</details>

<details>
<summary>为什么杀毒软件或 Windows 会显示警告？</summary>

因为应用没有签名，而且目前下载的人还不多。你可以在这里阅读全部代码，自己构建应用，或把文件指纹与发布页面上的比较。

</details>

<details>
<summary>有 Android、iPhone 或 Linux 版本吗？</summary>

Linux 有：提供[测试版（beta）](https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta)。Android 和 iPhone 没有。

</details>

<details>
<summary>可以使用多种语言，或以后再更改吗？</summary>

可以。点击窗口左下角的两个字母即可，下载过程中也行。

</details>

## 开发者信息

应用用 Python 编写。它的窗口通过 [pywebview](https://pywebview.flowrl.com) 显示一个本地网页，并与引擎通信。

```mermaid
flowchart LR
  E[浏览器扩展] -->|链接| M
  P[界面<br>HTML, CSS, JavaScript] <--> M[引擎<br>Python]
  M --> Y[yt-dlp 和 Deno]
  M --> S[spotDL]
  M --> F[FFmpeg]
```

### 从源代码运行

需要 Windows 10 或 11，以及 Python 3.10 或更新版本。

```
git clone https://github.com/TGGSIO/MediaGrabber.git
cd MediaGrabber
python -m pip install -r requirements.txt
python download_ffmpeg.py
python download_spotdl.py
python download_deno.py
python mediagrabber.py
```

在 Mac 上使用 `python3`，并运行 `download_mac.py`，代替三个 `download_` 脚本。

### 构建安装程序

| 命令 | 结果 |
|---|---|
| `build.bat` | Windows 应用，位于 `dist\MediaGrabber\` |
| `build_installer.bat` | Windows 安装程序，位于 `installer_output\`（需要 [Inno Setup](https://jrsoftware.org/isinfo.php)） |
| `bash build_mac.sh` | Mac 应用及其 `.dmg` 文件，需在 Mac 上运行 |
| `python build_extension.py` | 扩展文件 |

### 测试

`lancer_tests.bat` 会执行 500 多项检查：界面、队列、语言、转换、更新和真实的 YouTube 下载。它使用临时文件夹，因此不会动你自己的设置和历史记录。需要联网。

Mac 版由 `.github/workflows/mac.yml` 在 GitHub 的 Mac 上构建和测试。

### 项目结构

```
mediagrabber.py             入口
mediagrabber_app/           存储、更新、歌词、共享
mediagrabber_app/langues/   翻译
mediagrabber_app/engine/    下载、转换、历史记录、设置
mediagrabber_app/window/    窗口（Windows 和 Mac）
mediagrabber_app/web/       界面
extension/                  浏览器扩展
installateur/               Inno Setup 没有的语言的安装程序文本
tests/                      自动测试
```

### 添加语言

1. 复制 `mediagrabber_app/langues/es.py` 并翻译其中的文本。
2. 把语言添加到 `mediagrabber_app/i18n.py` 的 `LANGUAGES` 和 `_MORE`，`mediagrabber_app/web/js/base.js` 的 `LOCALES`，以及 `gen_build_files.py` 的 `LANGUAGES`。
3. 在新文件夹中翻译 `extension/_locales/en/messages.json`。
4. 运行 `python tests/test_app.py`：它会指出缺少的文本。

## 报告问题

提交一个 [issue](https://github.com/TGGSIO/MediaGrabber/issues)，并说明：

- MediaGrabber 的版本，以及 Windows 或 macOS 的版本；
- 你做了什么，如果链接不涉及隐私，请附上链接；
- 错误报告：**设置**，**帮助**，**错误报告**，**复制**。

发布前请先阅读报告：其中包含应用最近的活动，包括链接。切勿公开你的 Spotify 密钥或 cookies.txt 文件。

也欢迎修正翻译：这些翻译还没有经过母语者校对。

## 致谢

| 项目 | 作用 | 许可证 |
|---|---|---|
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | 下载 | Unlicense |
| [FFmpeg](https://ffmpeg.org) | 转换和片段 | GPL |
| [spotDL](https://github.com/spotDL/spotify-downloader) | Spotify 链接 | MIT |
| [Deno](https://deno.com) | 帮助 yt-dlp 处理 YouTube | MIT |
| [pywebview](https://pywebview.flowrl.com) | 窗口 | BSD |
| [LRCLIB](https://lrclib.net) | 歌词 | 免费服务 |
| [SponsorBlock](https://sponsor.ajay.app) | 赞助内容 | CC BY-NC-SA 4.0 |
| [Inter](https://rsms.me/inter/) | 字体 | OFL |

## 许可证和法律声明

MediaGrabber 以 [MIT 许可证](../LICENSE)发布。

请只下载你有权下载的内容。请遵守版权法和各网站的服务条款。MediaGrabber 与这里提到的网站和品牌没有任何关联。图片中的视频均为虚构示例。
