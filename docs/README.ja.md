<p align="center"><img src="logo.png" width="120" alt=""></p>

<h1 align="center">MediaGrabber</h1>

<p align="center">YouTube、Spotify、TikTok、Twitch のほか、1,000 以上のサイトから動画や音楽をダウンロード。<br>Windows、Mac、Linux（ベータ）で使える無料アプリ。広告なし、アカウント不要。</p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/ja/button-windows.svg" height="46" alt="Windows 版をダウンロード"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/ja/button-mac.svg" height="46" alt="Mac 版をダウンロード"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta"><img src="images/ja/button-linux.svg" height="46" alt="Linux 版をダウンロード"></a>
</p>

<p align="center"><a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.0-rust-beta">Windows 向け Rust 版（ベータ）</a></p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="https://img.shields.io/github/v/release/TGGSIO/MediaGrabber?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=%E3%83%90%E3%83%BC%E3%82%B8%E3%83%A7%E3%83%B3" alt="バージョン"></a>
  <a href="../LICENSE"><img src="https://img.shields.io/badge/_-MIT-0071e3?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=%E3%83%A9%E3%82%A4%E3%82%BB%E3%83%B3%E3%82%B9" alt="ライセンス MIT"></a>
</p>

<p align="center"><a href="../README.md">English</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a> · <a href="README.de.md">Deutsch</a> · <a href="README.it.md">Italiano</a> · <a href="README.pt.md">Português</a> · <a href="README.nl.md">Nederlands</a> · <a href="README.pl.md">Polski</a> · <a href="README.tr.md">Türkçe</a> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <a href="README.ar.md">العربية</a>‎ · <a href="README.fa.md">فارسی</a>‎ · <a href="README.ur.md">اردو</a>‎ · <a href="README.hi.md">हिन्दी</a> · <a href="README.bn.md">বাংলা</a> · <a href="README.ta.md">தமிழ்</a> · <a href="README.zh.md">简体中文</a> · <b>日本語</b> · <a href="README.ko.md">한국어</a> · <a href="README.vi.md">Tiếng Việt</a> · <a href="README.th.md">ไทย</a> · <a href="README.id.md">Bahasa Indonesia</a> · <a href="README.tl.md">Filipino</a> · <a href="README.sw.md">Kiswahili</a></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/ja/demo-dark.webp">
    <img src="images/ja/demo-light.webp" width="820" alt="リンクを貼り付けて動画をダウンロード">
  </picture>
</p>

## 目次

- [概要](#概要)
- [機能](#機能)
- [対応サイト](#対応サイト)
- [インストール](#インストール)
- [使い方](#使い方)
- [ブラウザー拡張機能](#ブラウザー拡張機能)
- [Spotify と Deezer](#spotify-と-deezer)
- [設定](#設定)
- [形式](#形式)
- [困ったときは](#困ったときは)
- [プライバシーとセキュリティ](#プライバシーとセキュリティ)
- [よくある質問](#よくある質問)
- [開発者向け](#開発者向け)
- [問題を報告する](#問題を報告する)
- [クレジット](#クレジット)
- [ライセンスと法的情報](#ライセンスと法的情報)

## 概要

MediaGrabber は、動画と音楽をパソコンに保存するデスクトップアプリです。リンクを貼り付けるかタイトルを入力し、形式を選んで「ダウンロード」をクリックします。すべてが 1 つのウィンドウで完結し、コマンド操作も追加のインストールも不要です。

ウェブからのダウンロードの定番ツール [yt-dlp](https://github.com/yt-dlp/yt-dlp) を使い、自動で最新の状態に保ちます。そのため 1,000 以上のサイトで使えます。

- **シンプル**：リンク、ボタン、ファイル。それ以外はすべて任意です。
- **無料でオープン**：広告なし、アカウント不要、有料版なし。コードはすべてここにあります。
- **プライベート**：何も収集しません。履歴と設定はパソコンの中に残ります。
- **25 言語**：日本語や英語からアラビア語、ヒンディー語、中国語、スペイン語まで。全リストはこのページの上にあります。

### バージョン 2.7 の新機能

- **字幕**が、横のファイルに加えて動画の中にも入るようになりました。
- ダウンロード前に **10 秒間試聴**できます。
- 動画の**サムネイル**がフォルダーに表示されます。
- ディスクの空きが足りないときは、**始める前にお知らせ**します。
- すべて終わったら、パソコンの**電源を切る**ことができます。
- 設定の**新しい項目**：どこでも再生できる形式、すべての曲を同じ音量にする、チャプターを残す、曲の情報を修正、スリープを防ぐ、パソコンに合わせたライトまたはダークのテーマ。

各バージョンの変更点は[リリースページ](https://github.com/TGGSIO/MediaGrabber/releases/latest)にあります。

## 機能

| ダウンロード | |
|---|---|
| 動画 | MP4、480p から動画の最高画質まで（最大 4K） |
| 音声 | MP3（320 または 192 kbps）、WAV、M4A。タイトル、アーティスト、ジャケット付き |
| 検索 | タイトルを入力し、YouTube の結果から動画を選べます |
| プレイリストとアルバム | まとめて全部、またはチェックした曲だけを、専用のフォルダに保存 |
| クリップ | 動画の一部分または複数の部分を保存。ドラッグ、チャプター、時間で選べます |
| ライブ配信 | 録画して、好きなときに停止 |
| 音声の言語 | 吹き替え版かオリジナル版を選択 |
| 字幕 | 選んだ言語で、動画の中と、同じ場所のファイルに保存 |
| 歌詞 | MP3 に追加し、同期ファイルとしても保存 |
| スポンサー部分 | 希望すれば YouTube 動画からカット |

| 整理 | |
|---|---|
| キュー | アプリを閉じても残り、一時停止、再開、再試行ができます |
| 履歴 | 検索、フィルター、再ダウンロード、書き出し |
| 変換 | 11 種類のファイルから 9 種類の形式へ。フォルダごとまとめて変換可能 |
| スマートフォン | QR コードでスマートフォンにファイルを送信 |
| ブラウザー拡張機能 | Chrome、Edge、Brave の動画上にボタンを表示 |
| 外観 | ライト、ダーク、自動、3 色 |

## 対応サイト

| サイト | 使えるもの |
|---|---|
| YouTube, YouTube Music | 動画、Shorts、プレイリスト、アルバム、ライブ配信、検索 |
| Spotify | 曲、アルバム、プレイリスト。無料のキーが必要（[手順](#spotify)） |
| Deezer | 曲、アルバム、プレイリスト。アカウント不要 |
| TikTok, Instagram, Facebook, X, Reddit | 公開動画 |
| Twitch | ライブ配信、過去の配信、クリップ |
| Vimeo, Dailymotion, Bilibili | 動画 |
| その他 1,000 以上 | [全リスト](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md)を見る |

Spotify と Deezer の音楽は、そのサービス自体から取得するわけではありません。各曲を YouTube Music で探し、そこからダウンロードします。

Netflix、Disney+、Prime Video などの保護されたサービスには対応しておらず、今後も対応しません。サイトの仕様はよく変わります。使えなくなった場合は、たいてい yt-dlp の更新で直ります。

## インストール

| パソコン | ファイル | 必要なもの |
|---|---|---|
| Windows | `MediaGrabber_Setup_v2.7.1.exe` | Windows 10 または 11 |
| Apple チップの Mac（M1 以降） | `MediaGrabber_v2.7.1_Mac_Apple.dmg` | macOS 13 以降 |
| Intel プロセッサの Mac | `MediaGrabber_v2.7.1_Mac_Intel.dmg` | macOS 12 以降 |

すべてのファイルは[リリースページ](https://github.com/TGGSIO/MediaGrabber/releases/latest)にあります。

Intel プロセッサの Mac では、Spotify のリンクは使えません。

### Windows

1. ファイルをダウンロードして実行します。
2. 言語を選びます。アプリも同じ言語になります。
3. 手順に従います。管理者権限は不要です。

> **「Windows によって PC が保護されました」と出たら？** 正常な動作です。証明書には毎年費用がかかるため、インストーラーには署名がありません。「詳細情報」をクリックし、「実行」をクリックしてください。

アプリは Microsoft の無料コンポーネント WebView2 を使います。Windows 11 とほとんどの Windows 10 には最初から入っています。ない場合は、アプリがダウンロードページを開きます。

### Mac

1. Mac の種類を確認します。Apple メニューの「この Mac について」を開きます。
2. 対応するファイルをダウンロードして開きます。
3. MediaGrabber を「アプリケーション」にドラッグし、そこから開きます。
4. アプリに Apple の署名がないため、初回は macOS にブロックされます。「システム設定」の「プライバシーとセキュリティ」を開き、下にスクロールして「このまま開く」をクリックします。

最初はフランス語で表示されます。左下の **FR** をクリックして言語を選んでください。

### ダウンロードしたファイルの確認

各ファイルの SHA-256 値はリリースページにあります。手元のファイルと比べるには：

```powershell
Get-FileHash .\MediaGrabber_Setup_v2.7.1.exe
```

```bash
shasum -a 256 MediaGrabber_v2.7.1_Mac_Apple.dmg
```

### 更新

アプリは起動するたびに新しいバージョンを確認します。**後で** をクリックすると、そのバージョンは 1 週間通知されません。Windows では **インストール** をクリックすると、アプリが閉じて更新され、再び開きます。Mac ではダウンロードページが開きます。設定と履歴は残ります。

ダウンロードエンジンの yt-dlp は、バックグラウンドで自動更新されます。

### アンインストール

- **Windows**：「設定」、「アプリ」、「インストールされているアプリ」、MediaGrabber、「アンインストール」。
- **Mac**：MediaGrabber を「アプリケーション」からゴミ箱にドラッグします。

ダウンロードしたファイルはそのまま残ります。設定と履歴も残ります。消すには、[保存場所](#保存場所)に書かれたフォルダを削除してください。

## 使い方

### 動画や音楽をダウンロードする

1. ブラウザーで動画のリンクをコピーします。
2. **ダウンロード** で **貼り付け** をクリックします。タイトル、長さ、選べる画質が表示されます。
3. 動画か音声を選び、次に画質を選びます。選んだ内容は記憶されます。
4. **保存先** の行でフォルダを確認します。初期設定は「ダウンロード」フォルダです。
5. **ダウンロード** をクリックします。完了したら **フォルダを開く** でファイルの場所を開けます。

すでにダウンロードしたリンクの場合は、アプリが知らせてフォルダを表示します。

### リンクなしで検索する

リンクを貼り付ける場所にタイトルを入力し、Enter を押します。結果をクリックして形式を選びます。

<p align="center"><img src="images/ja/search.webp" width="760" alt="タイトルの検索結果"></p>

### プレイリストとアルバム

プレイリストのリンクを貼り付けます。初期設定では、プレイリスト名のフォルダに全曲がダウンロードされます。YouTube のプレイリストでは、**選ぶ** をクリックして欲しい曲だけにチェックを付けられます。

後で同じプレイリストをもう一度ダウンロードすると、新しい曲だけが追加されます。

<p align="center"><img src="images/ja/playlist.webp" width="760" alt="プレイリストの曲を選ぶ"></p>

### 一部だけを保存する

1. **一部だけを残す** をオンにします。
2. 開始と終了を入力します。例：`80`、`1:20`、`1:02:03`。または **画像** をクリックし、動画の画像の上をドラッグします。チャプターがある動画では、チャプターも選べます。
3. 2 つ目のクリップを作るには **範囲をもう 1 つ追加** をクリックします。クリップごとに別のファイルになります。

<p align="center"><img src="images/ja/clip.webp" width="760" alt="動画の画像の上をドラッグしてクリップを選ぶ"></p>

### キュー、一時停止、再開

**キューに追加** をクリックして複数のダウンロードを準備し、**すべてダウンロード** をクリックします。**リンクの一覧を読み込む** をクリックすると、1 行に 1 つリンクを書いたテキストファイルを追加できます。

一時停止ボタンは、受信済みの分を失わずにダウンロードを止めます。キューはアプリを閉じても残るので、続きは翌日でもできます。**失敗したものを再試行** は失敗したものをすべてやり直します。

クリップとライブ配信は一時停止できません。

ダウンロード中に「**完了後にパソコンの電源を切る**」をオンにできます。その後 1 分間は取り消せます。この選択をアプリが記憶することはありません。

<p align="center"><img src="images/ja/queue.webp" width="760" alt="ダークモードのダウンロードキュー"></p>

### ライブ配信と音声の言語

- **ライブ配信**：リンクを貼り付けて **ライブ配信を録画** をクリックします。好きなときに **停止して保存** をクリックすると、動画が保存されます。
- **音声の言語**：動画に複数の言語があると **音声の言語** の行が現れます。初期設定ではオリジナル版が選ばれます。

### ファイルを変換する

**変換** にファイルやフォルダをドロップし、形式を選んで **変換** をクリックします。元のファイルは変わりません。

保存先に同じ名前のファイルがすでにある場合、そのファイルは残ります。新しいファイルには「タイトル (2)」のように番号が付きます。ファイルが上書きされることはありません。

<p align="center"><img src="images/ja/convert.webp" width="760" alt="4 つのファイルがある「変換」タブ"></p>

### 履歴

**履歴** にはダウンロードの一覧が残ります。検索、種類やサイトでの絞り込み、フォルダを開く、再ダウンロードのほか、Excel で開ける CSV ファイルとして書き出せます。履歴を消してもファイルは削除されません。

<p align="center"><img src="images/ja/history.webp" width="760" alt="「履歴」タブ"></p>

### スマートフォンに送る

ダウンロードが終わったら **スマホに送る** をクリックし、スマートフォンでコードを読み取ります。両方の端末が同じ Wi-Fi につながっている必要があります。アクセスできるのは今ダウンロードしたファイルだけで、推測しにくいアドレスを使い、**共有を停止** をクリックするまで有効です。

<p align="center"><img src="images/ja/phone.webp" width="760" alt="ダウンロード後に表示される QR コード"></p>

### ショートカット

| 操作 | 方法 |
|---|---|
| 検索または確定 | Enter |
| リンクを消す、メニューを閉じる | Esc |
| クリップの開始または終了を 1 秒動かす | 上下の矢印キー、またはマウスホイール |
| 10 秒動かす | Shift と矢印キー |
| リンクを追加 | リンクまたはテキストファイルをウィンドウにドロップ |
| ファイルを変換する | 動画、音楽、フォルダをウィンドウにドロップ |

## ブラウザー拡張機能

拡張機能は、ブラウザーに追加される小さなボタンです。バージョン 2.6 からアプリに付属しています。

YouTube、Twitch、TikTok、X、Instagram、Facebook、Reddit、Vimeo、Dailymotion、Bilibili の動画にマウスを重ねるとボタンが現れます。ワンクリックで動画が MediaGrabber に送られます。アプリが閉じていれば自動で開きます。

<p align="center"><img src="images/ja/extension.webp" width="760" alt="動画の上に出る拡張機能のボタン"></p>

Chrome、Edge、Brave に**インストールするには**：

1. アプリで **設定**、**ブラウザ拡張機能** を開き、**インストール** をクリックします。「Extension MediaGrabber」というフォルダがあるウィンドウが開きます。
2. ブラウザーのアドレスバーに `chrome://extensions` と入力します。
3. そのページで「デベロッパー モード」をオンにします。
4. フォルダをそのページにドラッグします。
5. YouTube などで動画を開き、マウスを重ねます。左上にボタンが現れます。

<p align="center"><img src="images/ja/extension-install.webp" width="760" alt="拡張機能のインストール：設定のボタンを押し、フォルダをブラウザーのページにドラッグ"></p>

**ほかに 2 つの使い方があります：**

- リンクやページを右クリックし、**MediaGrabber でダウンロード** を選びます。
- ブラウザーのツールバーにある MediaGrabber のアイコンをクリックします。**MediaGrabber で開く** では形式を選べ、**すぐにダウンロード** では前回の形式を使います。動画上のボタンを隠すこともできます。

拡張機能は、パソコン上のアプリにリンクを渡すだけです。インターネットには何も送信しません。

## Spotify と Deezer

### Spotify

Spotify には無料のキーが必要です。作るのは一度だけ、2 分で終わります：

1. [Spotify の開発者ページ](https://developer.spotify.com/dashboard)を開いてログインします。
2. 「Create app」をクリックし、MediaGrabber などの名前を付けます。
3. 「Redirect URI」に次のように入力します：`http://localhost:8888/callback`
4. Client ID と Client Secret を **設定**、**Spotify** にコピーします。

あとは曲、アルバム、プレイリストのリンクを貼り付けるだけです。音楽はジャケット付きの MP3 で保存されます。Mac で Spotify のリンクを使うには Apple チップが必要です。

### Deezer

設定は不要です。曲、アルバム、プレイリストのリンクを貼り付けてください。見つからない曲があれば、同じフォルダのテキストファイルに一覧が書き出されます。

## 設定

<p align="center"><img src="images/ja/settings.webp" width="760" alt="「設定」タブ"></p>

| 項目 | 内容 | 初期値 |
|---|---|---|
| **テーマ**, **色** | ライト、ダーク、またはパソコンと同じ。青、緑、紺 | ダーク、青 |
| **言語** | アプリの言語 | インストーラーと同じ |
| **最高速度** | ダウンロード速度を 1 から 20 MB/s に制限 | 無制限 |
| **プレイリスト：新しい曲だけ** | すでに持っている曲を飛ばす | オン |
| **コピーしたリンクを提案** | リンクをコピーするとすぐにダウンロードを提案 | オン（Mac：オフ） |
| **スリープを防ぐ** | ダウンロード中はスリープしません。画面は消えることがあります | オフ |
| **どこでも再生できる形式** | iPhone、テレビ、古い機器向け。ほとんどの場合、最大 1080p です | オフ |
| **字幕** | 公式のみ、または自動生成も含む | なし |
| **字幕の言語** | 25 言語。字幕をオンにすると表示 | アプリの言語 |
| **チャプターを残す** | チャプターがある動画で、場面から場面へ移動できます | オフ |
| **スポンサー部分をカット** | SponsorBlock に報告されたスポンサー部分を削除 | オフ |
| **音楽に歌詞を追加** | 各曲の歌詞を探す | オン |
| **すべての曲を同じ音量にする** | 大きすぎる曲は下げ、小さすぎる曲は上げます | オフ |
| **曲の情報を修正** | 完了後、ボタンからタイトル、アーティスト、ジャケットを変更できます | オフ |
| **ブラウザのログインを使う** | ログインが必要な動画で、あなたのログイン状態を使用 | なし |
| **同時にダウンロードする曲数** | 同時にダウンロードする Deezer の曲数（1 から 10） | 3 |
| **自動で確認** | アプリと yt-dlp の新しいバージョンを確認 | オン |

## 形式

| ダウンロード | 知っておきたいこと |
|---|---|
| MP4、最高画質 | 動画の最高画質（最大 4K）。ファイルが大きくなることがあります |
| MP4 1440p, 1080p, 720p, 480p | この画質がない場合は、下で最も近い画質を選んで知らせます |
| MP3 320 または 192 kbps | どこでも再生できます |
| M4A | 同じ音質で MP3 より軽い |
| WAV | 編集向けの大きなファイル。元の音質は良くなりません |

| 変換 | 形式 |
|---|---|
| 変換元 | MP4, MKV, WEBM, AVI, MOV, MP3, M4A, WAV, FLAC, OGG, OPUS |
| 変換先 | MP3, MP4, WAV, M4A, AVI, MKV, WEBM, OGG, FLAC |

## 困ったときは

| 問題 | 解決方法 |
|---|---|
| YouTube がログインを求める、またはボットと判断される | **設定**、**YouTube** で **ブラウザのログインを使う** をオンにし、ログイン済みのブラウザーを選びます。Firefox が最も確実です |
| ブラウザーのログイン情報を読み取れない | ブラウザーを完全に閉じるか、Firefox または cookies.txt ファイルを選びます |
| ダウンロードに失敗する | もう一度試します。その後 **設定**、**アップデート** で **今すぐ確認** をクリックし、アプリを再起動します |
| 動画が再生されない、または音が出ない | お使いのプレーヤーが形式に対応していません。[VLC](https://www.videolan.org) で開くか、アプリで MP4 に変換してください。次の動画からは、設定で「**どこでも再生できる形式**」をオンにしてください |
| Spotify のリンクが使えない | **設定**、**Spotify** でキーを確認します |
| 拡張機能のボタンが出ない | ページを再読み込みします。次に、ブラウザーの MediaGrabber アイコンをクリックし、ボタンがオンか確認します |
| 拡張機能に「アプリが応答しない」と出る | アプリを開き、**設定**、**ブラウザ拡張機能** で **インストール** をもう一度クリックします |
| スマートフォンでページが開かない | 両方の端末を同じ Wi-Fi につなぎ、Windows ファイアウォールに聞かれたら MediaGrabber を許可します |

それでも直らない場合は、[ご報告ください](#問題を報告する)。

## プライバシーとセキュリティ

MediaGrabber は何も収集しません。アカウントも統計も広告もありません。接続するのは次のサービスだけです：

| サービス | 目的 | タイミング |
|---|---|---|
| 動画のサイト | 動画をダウンロードするため | リンクを貼り付けたとき |
| YouTube | 検索と、Spotify や Deezer の曲を探すため | 検索またはダウンロードのとき |
| GitHub | 更新を確認するため | アプリを起動するたび。オフにできます |
| Spotify, Deezer | アルバムやプレイリストの曲名を読み取るため | それらのリンクを使うとき |
| [LRCLIB](https://lrclib.net) | アーティスト名と曲名で歌詞を探すため | 音楽のとき。オフにできます |
| [SponsorBlock](https://sponsor.ajay.app) | スポンサー部分を知るため | オンにした場合のみ |

### 保存場所

| パソコン | 設定、履歴、ログ |
|---|---|
| Windows | `%APPDATA%\MediaGrabber` |
| Mac | `~/Library/Application Support/MediaGrabber` |

Spotify のキーはこのフォルダに保存され、Spotify にのみ使われます。Windows では暗号化されますが、Mac では暗号化されません。

## よくある質問

<details>
<summary>本当に無料ですか？</summary>

はい。有料版も広告も、アプリ内での寄付のお願いもありません。

</details>

<details>
<summary>合法ですか？</summary>

アプリは道具です。大切なのは何をダウンロードするかです。自分の動画、自由に使えるコンテンツ、保存が許可されたコンテンツなら問題ありません。著作権法と各サイトの規約は引き続き適用され、国によって異なります。

</details>

<details>
<summary>ウイルス対策ソフトや Windows が警告を出すのはなぜですか？</summary>

アプリに署名がなく、まだダウンロードした人が少ないためです。ここですべてのコードを読むことも、自分でビルドすることも、ファイルの SHA-256 値をリリースページと比べることもできます。

</details>

<details>
<summary>Android、iPhone、Linux 版はありますか？</summary>

Linux 版はあります。[テスト版（ベータ）](https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta)を利用できます。Android 版と iPhone 版はありません。

</details>

<details>
<summary>複数の言語を使ったり、後で変えたりできますか？</summary>

はい。ウィンドウの左下にある 2 文字をクリックしてください。ダウンロード中でもできます。

</details>

## 開発者向け

アプリは Python で書かれています。ウィンドウは [pywebview](https://pywebview.flowrl.com) を通してローカルのウェブページを表示し、エンジンとやり取りします。

```mermaid
flowchart LR
  E[ブラウザー拡張機能] -->|リンク| M
  P[画面<br>HTML, CSS, JavaScript] <--> M[エンジン<br>Python]
  M --> Y[yt-dlp と Deno]
  M --> S[spotDL]
  M --> F[FFmpeg]
```

### ソースから実行する

Windows 10 または 11 と、Python 3.10 以降が必要です。

```
git clone https://github.com/TGGSIO/MediaGrabber.git
cd MediaGrabber
python -m pip install -r requirements.txt
python download_ffmpeg.py
python download_spotdl.py
python download_deno.py
python mediagrabber.py
```

Mac では `python3` を使い、3 つの `download_` スクリプトの代わりに `download_mac.py` を実行します。

### インストーラーを作る

| コマンド | 結果 |
|---|---|
| `build.bat` | Windows アプリ。場所は `dist\MediaGrabber\` |
| `build_installer.bat` | Windows インストーラー。場所は `installer_output\`（[Inno Setup](https://jrsoftware.org/isinfo.php) が必要） |
| `bash build_mac.sh` | Mac アプリと `.dmg` ファイル。Mac で実行 |
| `python build_extension.py` | 拡張機能のファイル |

### テスト

`lancer_tests.bat` は 500 以上の確認を行います：画面、キュー、言語、変換、更新、実際の YouTube ダウンロード。一時フォルダを使うので、自分の設定と履歴には触れません。インターネット接続が必要です。

Mac 版は `.github/workflows/mac.yml` により GitHub の Mac でビルドとテストが行われます。

### プロジェクトの構成

```
mediagrabber.py             開始点
mediagrabber_app/           保存、更新、歌詞、共有
mediagrabber_app/langues/   翻訳
mediagrabber_app/engine/    ダウンロード、変換、履歴、設定
mediagrabber_app/window/    ウィンドウ（Windows と Mac）
mediagrabber_app/web/       画面
extension/                  ブラウザー拡張機能
installateur/               Inno Setup にない言語のインストーラー用テキスト
tests/                      自動テスト
```

### 言語を追加する

1. `mediagrabber_app/langues/es.py` をコピーして、テキストを翻訳します。
2. `mediagrabber_app/i18n.py` の `LANGUAGES` と `_MORE`、`mediagrabber_app/web/js/base.js` の `LOCALES`、`gen_build_files.py` の `LANGUAGES` に言語を追加します。
3. 新しいフォルダで `extension/_locales/en/messages.json` を翻訳します。
4. `python tests/test_app.py` を実行します。足りないテキストを教えてくれます。

## 問題を報告する

[issue](https://github.com/TGGSIO/MediaGrabber/issues) を作成し、次の内容を書いてください：

- MediaGrabber と、Windows または macOS のバージョン
- 行った操作と、非公開でなければそのリンク
- エラーレポート：**設定**、**ヘルプ**、**エラーレポート**、**コピー**

投稿する前にレポートを読んでください。リンクを含む、アプリの最近の動作が書かれています。Spotify のキーや cookies.txt ファイルは絶対に公開しないでください。

翻訳の修正も歓迎します。まだネイティブの方の確認を受けていません。

## クレジット

| プロジェクト | 役割 | ライセンス |
|---|---|---|
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | ダウンロード | Unlicense |
| [FFmpeg](https://ffmpeg.org) | 変換とクリップ | GPL |
| [spotDL](https://github.com/spotDL/spotify-downloader) | Spotify のリンク | MIT |
| [Deno](https://deno.com) | YouTube で yt-dlp を補助 | MIT |
| [pywebview](https://pywebview.flowrl.com) | ウィンドウ | BSD |
| [LRCLIB](https://lrclib.net) | 歌詞 | 無料サービス |
| [SponsorBlock](https://sponsor.ajay.app) | スポンサー部分 | CC BY-NC-SA 4.0 |
| [Inter](https://rsms.me/inter/) | フォント | OFL |

## ライセンスと法的情報

MediaGrabber は [MIT ライセンス](../LICENSE)で公開されています。

ダウンロードする権利のあるコンテンツだけをダウンロードしてください。著作権法と各サイトの利用規約を守ってください。MediaGrabber は、ここに挙げたサイトやブランドとは関係ありません。画像の動画は架空の例です。
