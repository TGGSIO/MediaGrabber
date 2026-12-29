<p align="center"><img src="logo.png" width="120" alt=""></p>

<h1 align="center">MediaGrabber</h1>

<p align="center">Mag-download ng mga video at musika mula sa YouTube, Spotify, TikTok, Twitch, at mahigit 1,000 pang site.<br>Libreng app para sa Windows, Mac at Linux (beta). Walang ad, walang account.</p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/tl/button-windows.svg" height="46" alt="I-download para sa Windows"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/tl/button-mac.svg" height="46" alt="I-download para sa Mac"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta"><img src="images/tl/button-linux.svg" height="46" alt="I-download para sa Linux"></a>
</p>

<p align="center"><a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.0-rust-beta">Bersyong Rust para sa Windows (beta)</a></p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="https://img.shields.io/github/v/release/TGGSIO/MediaGrabber?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=bersiyon" alt="bersiyon"></a>
  <a href="../LICENSE"><img src="https://img.shields.io/badge/_-MIT-0071e3?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=lisensiya" alt="lisensiya MIT"></a>
</p>

<p align="center"><a href="../README.md">English</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a> · <a href="README.de.md">Deutsch</a> · <a href="README.it.md">Italiano</a> · <a href="README.pt.md">Português</a> · <a href="README.nl.md">Nederlands</a> · <a href="README.pl.md">Polski</a> · <a href="README.tr.md">Türkçe</a> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <a href="README.ar.md">العربية</a>‎ · <a href="README.fa.md">فارسی</a>‎ · <a href="README.ur.md">اردو</a>‎ · <a href="README.hi.md">हिन्दी</a> · <a href="README.bn.md">বাংলা</a> · <a href="README.ta.md">தமிழ்</a> · <a href="README.zh.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.vi.md">Tiếng Việt</a> · <a href="README.th.md">ไทย</a> · <a href="README.id.md">Bahasa Indonesia</a> · <b>Filipino</b> · <a href="README.sw.md">Kiswahili</a></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/tl/demo-dark.webp">
    <img src="images/tl/demo-light.webp" width="820" alt="Pag-paste ng link, saka pag-download ng video">
  </picture>
</p>

## Nilalaman

- [Pangkalahatang-ideya](#pangkalahatang-ideya)
- [Mga feature](#mga-feature)
- [Mga suportadong site](#mga-suportadong-site)
- [Pag-install](#pag-install)
- [Gabay sa paggamit](#gabay-sa-paggamit)
- [Extension ng browser](#extension-ng-browser)
- [Spotify at Deezer](#spotify-at-deezer)
- [Mga Setting](#mga-setting)
- [Mga format](#mga-format)
- [Paglutas ng problema](#paglutas-ng-problema)
- [Privacy at seguridad](#privacy-at-seguridad)
- [Mga tanong](#mga-tanong)
- [Para sa mga developer](#para-sa-mga-developer)
- [Mag-report ng problema](#mag-report-ng-problema)
- [Mga pasasalamat](#mga-pasasalamat)
- [Lisensya at legal na paalala](#lisensya-at-legal-na-paalala)

## Pangkalahatang-ideya

Ang MediaGrabber ay app sa computer na nagse-save ng mga video at musika. Mag-paste ng link o mag-type ng pamagat, piliin ang format, at i-click ang I-download. Nangyayari ang lahat sa iisang window, walang command line at wala nang ibang i-install.

Gumagamit ito ng [yt-dlp](https://github.com/yt-dlp/yt-dlp), ang pangunahing tool sa pag-download mula sa web, at kusa itong ina-update. Kaya gumagana ito sa mahigit 1,000 site.

- **Simple**: isang link, isang button, isang file. Opsyonal ang lahat ng iba pa.
- **Libre at bukas**: walang ad, walang account, walang bayad na bersyon. Narito ang lahat ng code.
- **Pribado**: walang kinokolekta. Nananatili sa computer mo ang kasaysayan at mga setting.
- **25 wika**: mula Filipino at Ingles hanggang Arabic, Hindi, Chinese at Japanese. Nasa itaas ng page na ito ang buong listahan.

### Bago sa bersyon 2.7

- Nasa loob na ng video ang mga **subtitle**, bukod sa file sa tabi nito.
- Puwede kang **makinig nang 10 segundo** bago mag-download.
- Makikita sa folder mo ang **thumbnail** ng video.
- **Nagbababala ang app bago magsimula** kung kulang ang espasyo sa disk.
- Puwedeng **mamatay ang computer mo** kapag tapos na ang lahat.
- **Mga bagong opsyon** sa Mga Setting: Gumagana kahit saan, Parehong volume sa lahat ng kanta, Panatilihin ang mga kabanata, Itama ang detalye ng mga kanta, Pigilan ang sleep, at temang maliwanag o madilim na sumusunod sa computer mo.

Nasa [page ng mga release](https://github.com/TGGSIO/MediaGrabber/releases/latest) ang listahan ng mga pagbabago sa bawat bersyon.

## Mga feature

| Pag-download | |
|---|---|
| Video | MP4, mula 480p hanggang sa pinakamagandang kalidad ng video, hanggang 4K |
| Audio | MP3 (320 o 192 kbps), WAV o M4A, may pamagat, artist at cover |
| Paghahanap | Mag-type ng pamagat at piliin ang video sa mga resulta ng YouTube |
| Mga playlist at album | Lahat nang sabay, o ang mga kantang nilagyan mo lang ng tsek, sa sariling folder |
| Mga clip | Itago ang isa o ilang bahagi ng video, pinili sa pag-drag, ayon sa chapter o oras |
| Mga live stream | Mag-record at ihinto kung kailan mo gusto |
| Wika ng tunog | Piliin ang dubbed o orihinal na bersyon |
| Mga subtitle | Sa wikang pipiliin mo, nasa loob ng video at nasa file sa tabi nito |
| Lyrics | Idinadagdag sa MP3 at sine-save sa naka-sync na file |
| Mga bahaging may sponsor | Inaalis sa mga video sa YouTube, kung gusto mo |

| Pag-aayos | |
|---|---|
| Pila | Nananatili kapag isinara ang app, may pause, tuloy at subok ulit |
| Kasaysayan | Paghahanap, mga filter, muling pag-download, pag-export |
| Pag-convert | 11 uri ng file, 9 na format, isang buong folder nang sabay |
| Telepono | Ipadala ang file sa telepono gamit ang QR code |
| Extension ng browser | Isang button sa mga video sa Chrome, Edge at Brave |
| Hitsura | Maliwanag, madilim o awtomatiko, tatlong kulay |

## Mga suportadong site

| Site | Ano ang gumagana |
|---|---|
| YouTube, YouTube Music | Mga video, Shorts, playlist, album, live stream, paghahanap |
| Spotify | Mga kanta, album at playlist, gamit ang libreng key ([paano](#spotify)) |
| Deezer | Mga kanta, album at playlist, walang kailangang account |
| TikTok, Instagram, Facebook, X, Reddit | Mga pampublikong video |
| Twitch | Mga live stream, nakaraang broadcast at clip |
| Vimeo, Dailymotion, Bilibili | Mga video |
| Mahigit 1,000 iba pa | Tingnan ang [buong listahan](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) |

Hindi kinukuha sa Spotify at Deezer mismo ang musika: hinahanap ang bawat kanta sa YouTube Music at doon dina-download.

Hindi gumagana, at hindi gagana, ang mga protektadong serbisyo gaya ng Netflix, Disney+ o Prime Video. Madalas ding magbago ang mga site: kung may tumigil sa paggana, karaniwang naaayos ito ng update ng yt-dlp.

## Pag-install

| Computer | File | Kailangan mo |
|---|---|---|
| Windows | `MediaGrabber_Setup_v2.7.1.exe` | Windows 10 o 11 |
| Mac na may Apple chip (M1 o mas bago) | `MediaGrabber_v2.7.1_Mac_Apple.dmg` | macOS 13 o mas bago |
| Mac na may Intel processor | `MediaGrabber_v2.7.1_Mac_Intel.dmg` | macOS 12 o mas bago |

Nasa [page ng mga release](https://github.com/TGGSIO/MediaGrabber/releases/latest) ang lahat ng file.

Hindi gumagana ang mga link ng Spotify sa Mac na may Intel processor.

### Windows

1. I-download at patakbuhin ang file.
2. Piliin ang wika mo: iyon din ang gagamitin ng app.
3. Sundin ang mga hakbang. Hindi kailangan ng admin rights.

> **"Windows protected your PC"?** Normal iyan: hindi naka-sign ang installer, dahil may bayad ang certificate taon-taon. I-click ang "More info", pagkatapos ang "Run anyway".

Gumagamit ang app ng WebView2, libreng bahagi ng Microsoft na nasa Windows 11 na at sa karamihan ng PC na may Windows 10. Kung wala ito, bubuksan ng app ang page para i-download ito.

### Mac

1. Tingnan kung aling Mac ang mayroon ka: Apple menu, "About This Mac".
2. I-download ang tamang file at buksan ito.
3. I-drag ang MediaGrabber sa Applications, pagkatapos ay buksan ito mula roon.
4. Haharangin ito ng macOS sa unang beses, dahil hindi naka-sign ng Apple ang app. Buksan ang System Settings, "Privacy & Security", mag-scroll pababa at i-click ang "Open Anyway".

Nagsisimula sa French ang app. Para palitan, i-click ang **FR** sa ibabang kaliwa at piliin ang wika mo.

### Suriin ang na-download na file

Nasa page ng release ang SHA-256 fingerprint ng bawat file. Para ihambing ito sa iyo:

```powershell
Get-FileHash .\MediaGrabber_Setup_v2.7.1.exe
```

```bash
shasum -a 256 MediaGrabber_v2.7.1_Mac_Apple.dmg
```

### Pag-update

Naghahanap ang app ng bagong bersyon tuwing binubuksan. Kapag nag-click ka ng **Mamaya na**, hindi na nito babanggitin ang bersyong iyon sa loob ng isang linggo. Sa Windows, i-click ang **I-install**: magsasara ito, mag-a-update at bubukas ulit. Sa Mac, bubuksan nito ang page ng download. Mananatili ang mga setting at kasaysayan mo.

Kusang nag-a-update sa background ang yt-dlp, ang makinang nagda-download.

### Pag-uninstall

- **Windows**: Settings, "Apps", "Installed apps", MediaGrabber, "Uninstall".
- **Mac**: i-drag ang MediaGrabber mula Applications papunta sa Trash.

Mananatili ang mga na-download mong file. Mananatili rin ang mga setting at kasaysayan: para burahin, i-delete ang folder na nakasulat sa [Kung saan naka-save ang lahat](#kung-saan-naka-save-ang-lahat).

## Gabay sa paggamit

### Mag-download ng video o musika

1. Kopyahin ang link ng video sa browser mo.
2. Sa **Mag-download**, i-click ang **I-paste**. Ipapakita ng app ang pamagat, haba at mga available na kalidad.
3. Piliin ang video o audio, pagkatapos ang kalidad. Tatandaan ng app ang pinili mo.
4. Tingnan ang folder sa linyang **I-save sa**. Ang nakatakda ay ang folder mong Downloads.
5. I-click ang **I-download**. Kapag tapos na, dadalhin ka ng **Buksan ang folder** sa file.

Kung na-download mo na ang link na ito, sasabihin ng app at ipapakita ang folder.

### Maghanap nang walang link

Mag-type ng pamagat kung saan ka nagpe-paste ng link, pagkatapos ay pindutin ang Enter. I-click ang isang resulta para piliin ang format.

<p align="center"><img src="images/tl/search.webp" width="760" alt="Mga resulta ng paghahanap sa isang pamagat"></p>

### Mga playlist at album

I-paste ang link ng playlist. Kung walang babaguhin, dina-download ang lahat sa folder na kapangalan ng playlist. Para sa playlist sa YouTube, i-click ang **Pumili** para lagyan ng tsek ang mga kantang gusto mo lang.

Kung ida-download mo ulit ang parehong playlist sa ibang araw, ang mga bagong kanta lang ang idadagdag.

<p align="center"><img src="images/tl/playlist.webp" width="760" alt="Pagpili ng mga kanta sa playlist"></p>

### Isang clip lang ang itago

1. I-on ang **Isang bahagi lang ang itago**.
2. I-type ang simula at dulo, halimbawa `80`, `1:20` o `1:02:03`. O i-click ang **Mga larawan** at mag-drag sa mga larawan ng video. Kung may mga chapter ang video, puwede ka ring pumili ng isa.
3. Para sa pangalawang clip, i-click ang **Magdagdag ng isa pang bahagi**. Magiging sariling file ang bawat clip.

<p align="center"><img src="images/tl/clip.webp" width="760" alt="Pagpili ng clip sa pag-drag sa mga larawan ng video"></p>

### Pila, pause at pagtuloy

I-click ang **Idagdag sa pila** para maghanda ng ilang download, pagkatapos ang **I-download lahat**. Puwede mo ring i-click ang **Mag-import ng listahan ng mga link** para magdagdag ng text file na may isang link bawat linya.

Inihihinto ng pause button ang download nang hindi nawawala ang dumating na. Nananatili ang pila kapag isinara ang app, kaya puwede mong tapusin kinabukasan. Inuulit ng **Ulitin ang mga pumalya** ang lahat ng pumalya.

Hindi puwedeng i-pause ang mga clip at live stream.

Habang nagda-download, puwede mong i-on ang **Patayin ang computer kapag tapos na**. May isang minuto ka pagkatapos para magbago ng isip. Hindi kailanman tinatandaan ng app ang pinili mong ito.

<p align="center"><img src="images/tl/queue.webp" width="760" alt="Ang pila ng download, sa madilim na mode"></p>

### Mga live stream at wika ng tunog

- **Live stream**: i-paste ang link at i-click ang **I-record ang live**. I-click ang **Itigil at itago** kung kailan mo gusto: mananatili ang video.
- **Wika ng tunog**: kapag marami ang nasa video, lalabas ang linyang **Wika ng tunog**. Ang orihinal na bersyon ang nakatakda.

### Mag-convert ng mga file

Sa **Mag-convert**, mag-drop ng mga file o buong folder, piliin ang format at i-click ang **I-convert**. Hindi nababago ang mga orihinal mong file.

Kung may file nang kapangalan sa folder na pupuntahan, mananatili ito: may numero ang bago, halimbawa “pamagat (2)”. Hindi kailanman napapatungan ang mga file mo.

<p align="center"><img src="images/tl/convert.webp" width="760" alt="Ang tab na Mag-convert na may apat na file"></p>

### Kasaysayan

Itinatago ng **Kasaysayan** ang listahan ng mga download mo. Puwede kang maghanap, mag-filter ayon sa uri o site, buksan ang folder, mag-download ulit, o i-export ang lahat bilang CSV file na nabubuksan sa Excel. Hindi binubura ng paglilinis ng kasaysayan ang mga file mo.

<p align="center"><img src="images/tl/history.webp" width="760" alt="Ang tab na Kasaysayan"></p>

### Ipadala sa telepono

Kapag tapos ang download, i-click ang **Ipadala sa telepono** at i-scan ang code gamit ang telepono. Dapat nasa iisang Wi-Fi ang dalawang device. Ang mga kaka-download mo lang na file ang maaabot, sa address na mahirap hulaan, hanggang i-click mo ang **Itigil ang pagbabahagi**.

<p align="center"><img src="images/tl/phone.webp" width="760" alt="Ang QR code na lumalabas pagkatapos ng download"></p>

### Mga shortcut

| Aksyon | Paano |
|---|---|
| Maghanap o kumpirmahin | Enter |
| Burahin ang link, isara ang menu | Esc |
| Ilipat ang simula o dulo ng clip nang 1 segundo | Pataas at pababang arrow, o ang mouse wheel |
| Ilipat nang 10 segundo | Shift kasama ang mga arrow |
| Magdagdag ng mga link | Mag-drop ng link o text file sa window |
| Mag-convert ng mga file | Mag-drop ng mga video, musika o folder sa window |

## Extension ng browser

Ang extension ay maliit na button na idinadagdag sa browser mo. Kasama ito ng app, simula sa bersyon 2.6.

May lalabas na button kapag itinapat mo ang mouse sa video sa YouTube, Twitch, TikTok, X, Instagram, Facebook, Reddit, Vimeo, Dailymotion o Bilibili. Isang click lang at mapupunta ang video sa MediaGrabber, na kusang bubukas kung nakasara.

<p align="center"><img src="images/tl/extension.webp" width="760" alt="Ang button ng extension sa isang video"></p>

**Para i-install** sa Chrome, Edge o Brave:

1. Sa app, buksan ang **Mga Setting**, **Extension ng browser**, at i-click ang **I-install**. Bubukas ang isang window na may folder na "Extension MediaGrabber".
2. Sa browser mo, i-type ang `chrome://extensions` sa address bar.
3. I-on ang "Developer mode" sa page na iyon.
4. I-drag ang folder sa page.
5. Magbukas ng video, halimbawa sa YouTube, at itapat dito ang mouse: lalabas ang button sa itaas na kaliwa.

<p align="center"><img src="images/tl/extension-install.webp" width="760" alt="Pag-install ng extension: ang button sa Mga Setting, pagkatapos ang folder na dina-drag sa page ng browser"></p>

**Dalawa pang paraan ng paggamit:**

- Mag-right-click sa link o page, pagkatapos ay **I-download gamit ang MediaGrabber**.
- I-click ang icon ng MediaGrabber sa browser: sa **Buksan sa MediaGrabber** mapipili mo ang format, ginagamit ng **I-download agad** ang huli mong format. Doon mo rin puwedeng itago ang button sa mga video.

Ibinibigay lang ng extension ang link sa app sa computer mo. Wala itong ipinapadala sa internet.

## Spotify at Deezer

### Spotify

Humihingi ang Spotify ng libreng key. Isang beses mo lang itong gagawin, sa loob ng 2 minuto:

1. Buksan ang [page ng Spotify para sa mga developer](https://developer.spotify.com/dashboard) at mag-sign in.
2. I-click ang "Create app" at bigyan ito ng pangalan, halimbawa MediaGrabber.
3. Sa "Redirect URI", isulat ang `http://localhost:8888/callback`
4. Kopyahin ang Client ID at Client Secret sa **Mga Setting**, **Spotify**.

Pagkatapos ay mag-paste ng link ng kanta, album o playlist. Dumarating ang musika bilang MP3, may cover. Sa Mac, kailangan ng Apple chip para sa mga link ng Spotify.

### Deezer

Walang kailangang ayusin: mag-paste ng link ng kanta, album o playlist. Kung may mga kantang hindi mahanap, ililista ng app ang mga ito sa text file sa parehong folder.

## Mga Setting

<p align="center"><img src="images/tl/settings.webp" width="760" alt="Ang tab na Mga Setting"></p>

| Setting | Ano ang ginagawa | Sa simula |
|---|---|---|
| **Tema**, **Kulay** | Maliwanag, madilim o kapareho ng computer mo; asul, berde o madilim na asul | Madilim, asul |
| **Wika** | Wika ng app | Ang sa installer |
| **Pinakamabilis na bilis** | Nililimitahan ang mga download, mula 1 hanggang 20 MB/s | Walang limitasyon |
| **Mga playlist: mga bago lang** | Nilalaktawan ang mga kantang mayroon ka na | Naka-on |
| **Ialok ang mga nakopyang link** | Nag-aalok na i-download ang link pagkakopya mo | Naka-on (Mac: naka-off) |
| **Pigilan ang sleep** | Gising ang computer habang nagda-download. Puwedeng mamatay ang screen | Naka-off |
| **Gumagana kahit saan** | Para sa iPhone, TV at mga lumang device. Kadalasan, hanggang 1080p | Naka-off |
| **Mga subtitle** | Opisyal lang o pati awtomatiko | Wala |
| **Wika ng subtitle** | 25 wika. Makikita kapag naka-on ang subtitle | Wika ng app |
| **Panatilihin ang mga kabanata** | Para lumipat sa ibang bahagi ng video, kung may mga kabanata | Naka-off |
| **Putulin ang mga bahaging may sponsor** | Inaalis ang mga bahaging may sponsor na iniulat sa SponsorBlock | Naka-off |
| **Idagdag ang lyrics sa musika** | Hinahanap ang lyrics ng bawat kanta | Naka-on |
| **Parehong volume sa lahat ng kanta** | Hinihinaan ang masyadong malakas, nilalakasan ang masyadong mahina | Naka-off |
| **Itama ang detalye ng mga kanta** | Kapag tapos na, may button para palitan ang pamagat, artist at cover | Naka-off |
| **Gamitin ang sign-in ng browser** | Ginagamit ang iyong sign-in para sa mga video na nangangailangan nito | Wala |
| **Mga kantang sabay na dina-download** | Mga kanta sa Deezer na sabay na dina-download, mula 1 hanggang 10 | 3 |
| **Awtomatikong tumingin** | Naghahanap ng mga bagong bersyon ng app at ng yt-dlp | Naka-on |

## Mga format

| Pag-download | Mabuting malaman |
|---|---|
| MP4, pinakamagandang kalidad | Ang pinakamataas na kalidad ng video, hanggang 4K. Puwedeng malaki ang file |
| MP4 1440p, 1080p, 720p, 480p | Kung wala ang kalidad na ito, kukunin ng app ang pinakamalapit na mas mababa at sasabihin sa iyo |
| MP3 320 o 192 kbps | Gumagana kahit saan |
| M4A | Mas magaan kaysa MP3 sa parehong kalidad |
| WAV | Malaking file, para sa pag-edit. Hindi nito pinapaganda ang orihinal na tunog |

| Mag-convert | Mga format |
|---|---|
| Mula sa | MP4, MKV, WEBM, AVI, MOV, MP3, M4A, WAV, FLAC, OGG, OPUS |
| Papunta sa | MP3, MP4, WAV, M4A, AVI, MKV, WEBM, OGG, FLAC |

## Paglutas ng problema

| Problema | Solusyon |
|---|---|
| Humihingi ng sign-in ang YouTube, o iniisip na bot ka | Sa **Mga Setting**, **YouTube**, i-on ang **Gamitin ang sign-in ng browser** at piliin ang browser kung saan ka naka-sign in. Firefox ang pinakamaaasahan |
| Hindi mabasa ang sign-in ng browser | Isara nang tuluyan ang browser, o piliin ang Firefox o isang cookies.txt file |
| Pumapalya ang download | Subukan ulit. Pagkatapos, sa **Mga Setting**, **Mga update**, i-click ang **Tumingin ngayon** at buksan muli ang app |
| Hindi nagpe-play ang video, o walang tunog | Hindi kilala ng player mo ang format. Buksan ito sa [VLC](https://www.videolan.org), o i-convert sa MP4 sa app. Para sa mga susunod na video, i-on ang **Gumagana kahit saan** sa Mga Setting |
| Hindi gumagana ang mga link ng Spotify | Suriin ang key mo sa **Mga Setting**, **Spotify** |
| Hindi lumalabas ang button ng extension | I-reload ang page. Pagkatapos, tiyaking naka-on ito sa pag-click sa icon ng MediaGrabber sa browser |
| Sinasabi ng extension na hindi sumasagot ang app | Buksan ang app, pagkatapos ang **Mga Setting**, **Extension ng browser**, at i-click ulit ang **I-install** |
| Hindi mabuksan ng telepono ang page | Ikonekta ang dalawang device sa iisang Wi-Fi, at payagan ang MediaGrabber kung magtanong ang Windows Firewall |

Kung nandiyan pa rin ang problema, [i-report ito](#mag-report-ng-problema).

## Privacy at seguridad

Walang kinokolekta ang MediaGrabber: walang account, walang estadistika, walang ad. Ang mga serbisyong ito lang ang kinokontak nito:

| Serbisyo | Bakit | Kailan |
|---|---|---|
| Ang site ng video | Para i-download ito | Kapag nag-paste ka ng link |
| YouTube | Para maghanap, at mahanap ang musika ng Spotify at Deezer | Kapag naghahanap o nagda-download ka |
| GitHub | Para maghanap ng mga update | Tuwing binubuksan ang app, puwedeng i-off |
| Spotify, Deezer | Para basahin ang mga pamagat ng album o playlist | Kapag gamit ang kanilang mga link |
| [LRCLIB](https://lrclib.net) | Para mahanap ang lyrics, gamit ang artist at pamagat | Kapag musika, puwedeng i-off |
| [SponsorBlock](https://sponsor.ajay.app) | Para malaman ang mga bahaging may sponsor | Kung i-on mo lang |

### Kung saan naka-save ang lahat

| Computer | Mga setting, kasaysayan at log |
|---|---|
| Windows | `%APPDATA%\MediaGrabber` |
| Mac | `~/Library/Application Support/MediaGrabber` |

Nasa folder na ito ang Spotify key mo at sa Spotify lang ginagamit. Naka-encrypt ito sa Windows, pero hindi sa Mac.

## Mga tanong

<details>
<summary>Libre ba talaga?</summary>

Oo. Walang bayad na bersyon, walang ad at walang paghingi ng donasyon sa app.

</details>

<details>
<summary>Legal ba ito?</summary>

Isang tool ang app. Ang mahalaga ay kung ano ang dina-download mo: ayos lang ang sarili mong mga video, malayang content o content na may pahintulot kang i-save. May bisa pa rin ang batas sa copyright at ang mga tuntunin ng bawat site, at nag-iiba ito sa bawat bansa.

</details>

<details>
<summary>Bakit nagbababala ang antivirus ko o ang Windows?</summary>

Dahil hindi naka-sign ang app at kaunti pa lang ang nag-download nito. Puwede mong basahin dito ang lahat ng code, i-build mismo ang app, o ihambing ang fingerprint ng file mo sa nasa page ng release.

</details>

<details>
<summary>May bersyon ba para sa Android, iPhone o Linux?</summary>

Para sa Linux, mayroon: may [bersyong pansubok (beta)](https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta). Para sa Android at iPhone, wala.

</details>

<details>
<summary>Puwede bang gumamit ng ilang wika, o magpalit mamaya?</summary>

Oo. I-click ang dalawang titik sa ibabang kaliwa ng window, kahit may dina-download.

</details>

## Para sa mga developer

Isinulat sa Python ang app. Nagpapakita ang window nito ng lokal na web page, gamit ang [pywebview](https://pywebview.flowrl.com), na nakikipag-usap sa engine.

```mermaid
flowchart LR
  E[Extension ng browser] -->|link| M
  P[Interface<br>HTML, CSS, JavaScript] <--> M[Engine<br>Python]
  M --> Y[yt-dlp at Deno]
  M --> S[spotDL]
  M --> F[FFmpeg]
```

### Patakbuhin mula sa source

Kailangan mo ng Windows 10 o 11 at Python 3.10 o mas bago.

```
git clone https://github.com/TGGSIO/MediaGrabber.git
cd MediaGrabber
python -m pip install -r requirements.txt
python download_ffmpeg.py
python download_spotdl.py
python download_deno.py
python mediagrabber.py
```

Sa Mac, gamitin ang `python3`, at patakbuhin ang `download_mac.py` sa halip na ang tatlong `download_` script.

### I-build ang mga installer

| Command | Resulta |
|---|---|
| `build.bat` | Ang app sa Windows, sa `dist\MediaGrabber\` |
| `build_installer.bat` | Ang installer sa Windows, sa `installer_output\` (kailangan ang [Inno Setup](https://jrsoftware.org/isinfo.php)) |
| `bash build_mac.sh` | Ang app sa Mac at ang `.dmg` file nito, sa isang Mac |
| `python build_extension.py` | Ang mga file ng extension |

### Mga test

Nagpapatakbo ang `lancer_tests.bat` ng mahigit 500 pagsusuri: interface, pila, mga wika, pag-convert, mga update at totoong pag-download sa YouTube. Gumagamit ito ng mga pansamantalang folder, kaya hindi nagagalaw ang sarili mong mga setting at kasaysayan. Kailangan ng koneksyon sa internet.

Bini-build at tine-test ang bersyon sa Mac sa mga Mac ng GitHub, sa pamamagitan ng `.github/workflows/mac.yml`.

### Ayos ng proyekto

```
mediagrabber.py             simula ng app
mediagrabber_app/           pag-save, mga update, lyrics, pagbabahagi
mediagrabber_app/langues/   mga salin
mediagrabber_app/engine/    mga download, pag-convert, kasaysayan, mga setting
mediagrabber_app/window/    ang window (Windows at Mac)
mediagrabber_app/web/       ang interface
extension/                  ang extension ng browser
installateur/               mga teksto ng installer para sa mga wikang wala sa Inno Setup
tests/                      mga awtomatikong test
```

### Magdagdag ng wika

1. Kopyahin ang `mediagrabber_app/langues/es.py` at isalin ang mga teksto nito.
2. Idagdag ang wika sa `LANGUAGES` at `_MORE` sa `mediagrabber_app/i18n.py`, sa `LOCALES` sa `mediagrabber_app/web/js/base.js`, at sa `LANGUAGES` sa `gen_build_files.py`.
3. Isalin ang `extension/_locales/en/messages.json` sa bagong folder.
4. Patakbuhin ang `python tests/test_app.py`: itinuturo nito ang mga kulang na teksto.

## Mag-report ng problema

Magbukas ng [issue](https://github.com/TGGSIO/MediaGrabber/issues) at ibigay ang:

- bersyon mo ng MediaGrabber at ng Windows o macOS;
- ginawa mo, at ang link kung hindi pribado;
- report ng error: **Mga Setting**, **Tulong**, **Report ng error**, **Kopyahin**.

Basahin ang report bago i-post: nasa loob nito ang huling aktibidad ng app, pati mga link. Huwag kailanman i-post ang Spotify key mo o ang cookies.txt file.

Malugod ding tinatanggap ang mga pagwawasto sa salin: hindi pa ito nasusuri ng mga katutubong nagsasalita.

## Mga pasasalamat

| Proyekto | Papel | Lisensya |
|---|---|---|
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Mga download | Unlicense |
| [FFmpeg](https://ffmpeg.org) | Pag-convert at mga clip | GPL |
| [spotDL](https://github.com/spotDL/spotify-downloader) | Mga link ng Spotify | MIT |
| [Deno](https://deno.com) | Tinutulungan ang yt-dlp sa YouTube | MIT |
| [pywebview](https://pywebview.flowrl.com) | Ang window | BSD |
| [LRCLIB](https://lrclib.net) | Lyrics | Libreng serbisyo |
| [SponsorBlock](https://sponsor.ajay.app) | Mga bahaging may sponsor | CC BY-NC-SA 4.0 |
| [Inter](https://rsms.me/inter/) | Font | OFL |

## Lisensya at legal na paalala

Inilalabas ang MediaGrabber sa ilalim ng [lisensyang MIT](../LICENSE).

I-download lang ang content na may karapatan kang i-download. Igalang ang batas sa copyright at ang mga tuntunin ng bawat site. Hindi kaugnay ang MediaGrabber sa mga site at brand na nabanggit dito. Mga gawa-gawang halimbawa ang mga video sa mga larawan.
