<p align="center"><img src="logo.png" width="120" alt=""></p>

<h1 align="center">MediaGrabber</h1>

<p align="center">Download video's en muziek van YouTube, Spotify, TikTok, Twitch en meer dan 1000 andere sites.<br>Een gratis app voor Windows, Mac en Linux (bèta). Geen reclame, geen account.</p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/nl/button-windows.svg" height="46" alt="Downloaden voor Windows"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/nl/button-mac.svg" height="46" alt="Downloaden voor Mac"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta"><img src="images/nl/button-linux.svg" height="46" alt="Downloaden voor Linux"></a>
</p>

<p align="center"><a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.0-rust-beta">Rust-versie voor Windows (bèta)</a></p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="https://img.shields.io/github/v/release/TGGSIO/MediaGrabber?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=versie" alt="versie"></a>
  <a href="../LICENSE"><img src="https://img.shields.io/badge/_-MIT-0071e3?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=licentie" alt="licentie MIT"></a>
</p>

<p align="center"><a href="../README.md">English</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a> · <a href="README.de.md">Deutsch</a> · <a href="README.it.md">Italiano</a> · <a href="README.pt.md">Português</a> · <b>Nederlands</b> · <a href="README.pl.md">Polski</a> · <a href="README.tr.md">Türkçe</a> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <a href="README.ar.md">العربية</a>‎ · <a href="README.fa.md">فارسی</a>‎ · <a href="README.ur.md">اردو</a>‎ · <a href="README.hi.md">हिन्दी</a> · <a href="README.bn.md">বাংলা</a> · <a href="README.ta.md">தமிழ்</a> · <a href="README.zh.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.vi.md">Tiếng Việt</a> · <a href="README.th.md">ไทย</a> · <a href="README.id.md">Bahasa Indonesia</a> · <a href="README.tl.md">Filipino</a> · <a href="README.sw.md">Kiswahili</a></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/nl/demo-dark.webp">
    <img src="images/nl/demo-light.webp" width="820" alt="Een link plakken en de video downloaden">
  </picture>
</p>

## Inhoud

- [Overzicht](#overzicht)
- [Functies](#functies)
- [Ondersteunde sites](#ondersteunde-sites)
- [Installeren](#installeren)
- [Handleiding](#handleiding)
- [Browserextensie](#browserextensie)
- [Spotify en Deezer](#spotify-en-deezer)
- [Instellingen](#instellingen)
- [Formaten](#formaten)
- [Problemen oplossen](#problemen-oplossen)
- [Privacy en veiligheid](#privacy-en-veiligheid)
- [Vragen](#vragen)
- [Voor ontwikkelaars](#voor-ontwikkelaars)
- [Een probleem melden](#een-probleem-melden)
- [Dankwoord](#dankwoord)
- [Licentie en juridische informatie](#licentie-en-juridische-informatie)

## Overzicht

MediaGrabber is een programma dat video's en muziek op je computer opslaat. Plak een link of typ een titel, kies het formaat en klik op Downloaden. Alles gebeurt in één venster, zonder opdrachtregel en zonder iets anders te installeren.

Het werkt met [yt-dlp](https://github.com/yt-dlp/yt-dlp), de standaard voor downloaden van het web, en houdt die zelf up-to-date. Daardoor werkt het met meer dan 1000 sites.

- **Eenvoudig**: een link, een knop, een bestand. De rest is optioneel.
- **Gratis en open**: geen reclame, geen account, geen betaalde versie. Alle code staat hier.
- **Privé**: er wordt niets verzameld. Je geschiedenis en instellingen blijven op je computer.
- **25 talen**: van Nederlands en Engels tot Arabisch, Hindi, Chinees en Japans. De volledige lijst staat bovenaan deze pagina.

### Nieuw in versie 2.7

- **Ondertitels** zitten nu in de video, naast het bestand ernaast.
- Je kunt **10 seconden luisteren** voordat je downloadt.
- De **miniatuur** van de video is zichtbaar in je map.
- De app **waarschuwt je voor het begin** als er te weinig ruimte op je schijf is.
- Je computer kan **uitgaan** als alles klaar is.
- **Nieuwe opties** in de Instellingen: Overal afspeelbaar, Zelfde volume voor alle nummers, Hoofdstukken behouden, Gegevens van nummers corrigeren, Slaapstand voorkomen, en een licht of donker thema dat je computer volgt.

De lijst met wijzigingen per versie staat op de [releasepagina](https://github.com/TGGSIO/MediaGrabber/releases/latest).

## Functies

| Downloaden | |
|---|---|
| Video | MP4, van 480p tot de beste kwaliteit van de video, tot 4K |
| Audio | MP3 (320 of 192 kbps), WAV of M4A, met titel, artiest en hoes |
| Zoeken | Typ een titel en kies de video uit de resultaten van YouTube |
| Playlists en albums | Alles in één keer, of alleen de nummers die je aanvinkt, in een eigen map |
| Fragmenten | Bewaar een of meer delen van een video, gekozen door te slepen, per hoofdstuk of op tijd |
| Livestreams | Neem er een op en stop wanneer je wilt |
| Taal van het geluid | Kies de nagesynchroniseerde of de originele versie |
| Ondertitels | In de taal van je keuze, in de video en in een bestand ernaast |
| Songteksten | Toegevoegd aan de MP3 en opgeslagen in een gesynchroniseerd bestand |
| Gesponsorde stukken | Uit YouTube-video's geknipt, als je dat wilt |

| Beheren | |
|---|---|
| Wachtrij | Blijft bewaard als je de app sluit, met pauze, hervatten en opnieuw proberen |
| Geschiedenis | Zoeken, filters, opnieuw downloaden, exporteren |
| Conversie | 11 bestandstypen, 9 uitvoerformaten, een hele map in één keer |
| Telefoon | Stuur het bestand naar je telefoon met een QR-code |
| Browserextensie | Een knop op video's in Chrome, Edge en Brave |
| Uiterlijk | Licht, donker of automatisch, drie kleuren |

## Ondersteunde sites

| Site | Wat werkt |
|---|---|
| YouTube, YouTube Music | Video's, Shorts, playlists, albums, livestreams, zoeken |
| Spotify | Nummers, albums en playlists, met een gratis sleutel ([uitleg](#spotify)) |
| Deezer | Nummers, albums en playlists, zonder account |
| TikTok, Instagram, Facebook, X, Reddit | Openbare video's |
| Twitch | Livestreams, eerdere uitzendingen en clips |
| Vimeo, Dailymotion, Bilibili | Video's |
| Meer dan 1000 andere | Bekijk de [volledige lijst](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) |

Muziek van Spotify en Deezer komt niet van die diensten zelf: elk nummer wordt op YouTube Music gezocht en daar gedownload.

Beveiligde diensten zoals Netflix, Disney+ of Prime Video werken niet, en dat blijft zo. Sites veranderen ook vaak: als er een niet meer werkt, lost een update van yt-dlp dat meestal op.

## Installeren

| Computer | Bestand | Je hebt nodig |
|---|---|---|
| Windows | `MediaGrabber_Setup_v2.7.1.exe` | Windows 10 of 11 |
| Mac met een Apple-chip (M1 of nieuwer) | `MediaGrabber_v2.7.1_Mac_Apple.dmg` | macOS 13 of nieuwer |
| Mac met een Intel-processor | `MediaGrabber_v2.7.1_Mac_Intel.dmg` | macOS 12 of nieuwer |

Alle bestanden staan op de [releasepagina](https://github.com/TGGSIO/MediaGrabber/releases/latest).

Spotify-links werken niet op een Mac met een Intel-processor.

### Windows

1. Download het bestand en open het.
2. Kies je taal: de app gebruikt dezelfde.
3. Volg de stappen. Beheerdersrechten zijn niet nodig.

> **"Windows heeft uw pc beveiligd"?** Dat is normaal: het installatieprogramma is niet ondertekend, omdat een certificaat elk jaar geld kost. Klik op "Meer informatie" en dan op "Toch uitvoeren".

De app gebruikt WebView2, een gratis onderdeel van Microsoft dat al op Windows 11 en de meeste pc's met Windows 10 staat. Ontbreekt het, dan opent de app de downloadpagina ervan.

### Mac

1. Kijk welke Mac je hebt: Apple-menu, "Over deze Mac".
2. Download het bijbehorende bestand en open het.
3. Sleep MediaGrabber naar Apps en open het daar.
4. macOS blokkeert het de eerste keer, omdat de app niet door Apple is ondertekend. Open Systeeminstellingen, "Privacy en beveiliging", scrol omlaag en klik op "Open toch".

De app start in het Frans. Klik linksonder op **FR** om je taal te kiezen.

### Het gedownloade bestand controleren

De SHA-256-vingerafdruk van elk bestand staat op de releasepagina. Zo vergelijk je hem met die van jou:

```powershell
Get-FileHash .\MediaGrabber_Setup_v2.7.1.exe
```

```bash
shasum -a 256 MediaGrabber_v2.7.1_Mac_Apple.dmg
```

### Bijwerken

De app zoekt bij elke start naar een nieuwe versie. Klik je op **Later**, dan meldt de app die versie een week lang niet meer. Klik in Windows op **Installeren**: de app sluit, werkt zichzelf bij en opent weer. Op een Mac opent de downloadpagina. Je instellingen en geschiedenis blijven behouden.

yt-dlp, de downloadmotor, werkt zichzelf op de achtergrond bij.

### Verwijderen

- **Windows**: Instellingen, "Apps", "Geïnstalleerde apps", MediaGrabber, "Verwijderen".
- **Mac**: sleep MediaGrabber van Apps naar de Prullenmand.

Je gedownloade bestanden blijven staan. Ook je instellingen en geschiedenis blijven: om ze te wissen, verwijder je de map uit [Waar alles wordt opgeslagen](#waar-alles-wordt-opgeslagen).

## Handleiding

### Een video of muziek downloaden

1. Kopieer de link van de video in je browser.
2. Klik in **Downloaden** op **Plakken**. De app toont de titel, de duur en de beschikbare kwaliteiten.
3. Kies video of audio, en dan de kwaliteit. De app onthoudt je keuze.
4. Controleer de map op de regel **Opslaan in**. Standaard is dat je map Downloads.
5. Klik op **Downloaden**. Als het klaar is, brengt **Map openen** je naar het bestand.

Heb je deze link al eens gedownload, dan meldt de app dat en toont die de map.

### Zoeken zonder link

Typ een titel op de plek van de link en druk op Enter. Klik op een resultaat om het formaat te kiezen.

<p align="center"><img src="images/nl/search.webp" width="760" alt="Zoekresultaten voor een titel"></p>

### Playlists en albums

Plak de link van de playlist. Standaard wordt alles gedownload, in een map met de naam van de playlist. Klik bij een YouTube-playlist op **Kiezen** om alleen de gewenste nummers aan te vinken.

Download je dezelfde playlist later opnieuw, dan worden alleen de nieuwe nummers toegevoegd.

<p align="center"><img src="images/nl/playlist.webp" width="760" alt="De nummers van een playlist kiezen"></p>

### Alleen een fragment bewaren

1. Zet **Alleen een fragment bewaren** aan.
2. Typ het begin en het einde, bijvoorbeeld `80`, `1:20` of `1:02:03`. Of klik op **Beelden** en sleep over de beelden van de video. Heeft de video hoofdstukken, dan kun je er ook een kiezen.
3. Klik voor een tweede fragment op **Nog een fragment toevoegen**. Elk fragment wordt een eigen bestand.

<p align="center"><img src="images/nl/clip.webp" width="760" alt="Een fragment kiezen door over de beelden van de video te slepen"></p>

### Wachtrij, pauze en hervatten

Klik op **Aan wachtrij toevoegen** om meerdere downloads klaar te zetten, en dan op **Alles downloaden**. Met **Een lijst met links importeren** voeg je een tekstbestand toe met één link per regel.

De pauzeknop stopt een download zonder te verliezen wat al binnen is. De wachtrij blijft bewaard als je de app sluit, dus je kunt de volgende dag verdergaan. **Mislukte opnieuw proberen** start alles opnieuw wat is mislukt.

Fragmenten en livestreams kunnen niet worden gepauzeerd.

Tijdens een download kun je **Computer uitzetten als alles klaar is** aanzetten. Je hebt daarna een minuut om je te bedenken. De app onthoudt deze keuze nooit.

<p align="center"><img src="images/nl/queue.webp" width="760" alt="De downloadwachtrij, in de donkere modus"></p>

### Livestreams en taal van het geluid

- **Livestream**: plak de link en klik op **De livestream opnemen**. Klik op **Stoppen en bewaren** wanneer je wilt: de video blijft bewaard.
- **Taal van het geluid**: heeft een video er meerdere, dan verschijnt de regel **Taal van het geluid**. Standaard wordt de originele versie gekozen.

### Bestanden converteren

Sleep in **Converteren** bestanden of een hele map naar het venster, kies het formaat en klik op **Converteren**. Je originele bestanden veranderen niet.

Staat er in de doelmap al een bestand met dezelfde naam, dan blijft het bewaard: het nieuwe krijgt een nummer, bijvoorbeeld ‘titel (2)’. Je bestanden worden nooit overschreven.

<p align="center"><img src="images/nl/convert.webp" width="760" alt="Het tabblad Converteren met vier bestanden"></p>

### Geschiedenis

**Geschiedenis** bewaart de lijst van je downloads. Je kunt zoeken, filteren op type of site, de map openen, opnieuw downloaden, of alles exporteren als CSV-bestand voor Excel. De geschiedenis wissen verwijdert je bestanden niet.

<p align="center"><img src="images/nl/history.webp" width="760" alt="Het tabblad Geschiedenis"></p>

### Naar je telefoon sturen

Klik na een download op **Naar telefoon sturen** en scan de code met je telefoon. Beide apparaten moeten op dezelfde wifi zitten. Alleen de zojuist gedownloade bestanden zijn bereikbaar, op een adres dat moeilijk te raden is, tot je op **Stoppen met delen** klikt.

<p align="center"><img src="images/nl/phone.webp" width="760" alt="De QR-code na een download"></p>

### Sneltoetsen

| Actie | Hoe |
|---|---|
| Zoeken of bevestigen | Enter |
| De link wissen, een menu sluiten | Esc |
| Begin of einde van een fragment 1 seconde verschuiven | Pijl omhoog en omlaag, of het muiswiel |
| 10 seconden verschuiven | Shift met de pijlen |
| Links toevoegen | Sleep een link of een tekstbestand naar het venster |
| Bestanden converteren | Sleep video's, muziek of een map naar het venster |

## Browserextensie

De extensie is een kleine knop in je browser. Ze zit bij de app, vanaf versie 2.6.

Er verschijnt een knop als je met de muis over een video gaat op YouTube, Twitch, TikTok, X, Instagram, Facebook, Reddit, Vimeo, Dailymotion of Bilibili. Eén klik stuurt de video naar MediaGrabber, dat vanzelf opent als het gesloten is.

<p align="center"><img src="images/nl/extension.webp" width="760" alt="De knop van de extensie op een video"></p>

**Installeren** in Chrome, Edge of Brave:

1. Open in de app **Instellingen**, **Browserextensie** en klik op **Installeren**. Er opent een venster met een map "Extension MediaGrabber".
2. Typ `chrome://extensions` in de adresbalk van je browser.
3. Zet op die pagina "Ontwikkelaarsmodus" aan.
4. Sleep de map naar de pagina.
5. Open een video, bijvoorbeeld op YouTube, en ga er met de muis overheen: de knop verschijnt linksboven.

<p align="center"><img src="images/nl/extension-install.webp" width="760" alt="De extensie installeren: de knop in Instellingen, daarna de map die naar de pagina van de browser wordt gesleept"></p>

**Nog twee manieren:**

- Klik met rechts op een link of pagina, en dan op **Downloaden met MediaGrabber**.
- Klik op het MediaGrabber-pictogram in de browserbalk: met **Openen in MediaGrabber** kies je het formaat, **Meteen downloaden** gebruikt je laatste keuze. Daar kun je ook de knop op video's verbergen.

De extensie geeft de link alleen door aan de app op je computer. Ze verstuurt niets via internet.

## Spotify en Deezer

### Spotify

Spotify vraagt om een gratis sleutel. Je maakt die één keer aan, in 2 minuten:

1. Open de [ontwikkelaarspagina van Spotify](https://developer.spotify.com/dashboard) en log in.
2. Klik op "Create app" en geef een naam op, bijvoorbeeld MediaGrabber.
3. Vul bij "Redirect URI" `http://localhost:8888/callback` in
4. Kopieer de Client ID en het Client Secret naar **Instellingen**, **Spotify**.

Plak daarna een link naar een nummer, album of playlist. De muziek komt binnen als MP3, met hoes. Op een Mac werken Spotify-links alleen met een Apple-chip.

### Deezer

Niets in te stellen: plak een link naar een nummer, album of playlist. Worden sommige nummers niet gevonden, dan zet de app ze in een tekstbestand in dezelfde map.

## Instellingen

<p align="center"><img src="images/nl/settings.webp" width="760" alt="Het tabblad Instellingen"></p>

| Instelling | Wat het doet | In het begin |
|---|---|---|
| **Thema**, **Kleur** | Licht, donker of hetzelfde als je computer; blauw, groen of donkerblauw | Donker, blauw |
| **Taal** | Taal van de app | Die van de installatie |
| **Maximale snelheid** | Beperkt downloads, van 1 tot 20 MB/s | Onbeperkt |
| **Afspeellijsten: alleen nieuwe nummers** | Slaat nummers over die je al hebt | Aan |
| **Gekopieerde links voorstellen** | Stelt voor een link te downloaden zodra je hem kopieert | Aan (Mac: uit) |
| **Slaapstand voorkomen** | De computer blijft wakker tijdens het downloaden. Het scherm mag uitgaan | Uit |
| **Overal afspeelbaar** | Voor iPhones, tv's en oudere apparaten. Meestal hoogstens 1080p | Uit |
| **Ondertitels** | Alleen officiële of ook automatische | Geen |
| **Taal van de ondertitels** | 25 talen. Zichtbaar als ondertitels aanstaan | Die van de app |
| **Hoofdstukken behouden** | Om van deel naar deel te springen, als de video hoofdstukken heeft | Uit |
| **Gesponsorde stukken wegknippen** | Verwijdert de gesponsorde stukken die op SponsorBlock zijn gemeld | Uit |
| **Songteksten aan muziek toevoegen** | Zoekt de songtekst van elk nummer | Aan |
| **Zelfde volume voor alle nummers** | Te harde nummers gaan zachter, te zachte nummers harder | Uit |
| **Gegevens van nummers corrigeren** | Aan het eind kun je met een knop de titel, artiest en hoes wijzigen | Uit |
| **De aanmelding van de browser gebruiken** | Gebruikt je login voor video's die dat vereisen | Geen |
| **Nummers tegelijk downloaden** | Deezer-nummers die tegelijk worden gedownload, van 1 tot 10 | 3 |
| **Automatisch controleren** | Zoekt nieuwe versies van de app en van yt-dlp | Aan |

## Formaten

| Downloaden | Goed om te weten |
|---|---|
| MP4, beste kwaliteit | De hoogste kwaliteit van de video, tot 4K. Het bestand kan groot zijn |
| MP4 1440p, 1080p, 720p, 480p | Bestaat deze kwaliteit niet, dan neemt de app de dichtstbijzijnde lagere en meldt dat |
| MP3 320 of 192 kbps | Werkt overal |
| M4A | Lichter dan MP3 bij dezelfde kwaliteit |
| WAV | Groot bestand, om te bewerken. Het maakt het originele geluid niet beter |

| Converteren | Formaten |
|---|---|
| Van | MP4, MKV, WEBM, AVI, MOV, MP3, M4A, WAV, FLAC, OGG, OPUS |
| Naar | MP3, MP4, WAV, M4A, AVI, MKV, WEBM, OGG, FLAC |

## Problemen oplossen

| Probleem | Oplossing |
|---|---|
| YouTube vraagt om in te loggen, of denkt dat je een bot bent | Zet in **Instellingen**, **YouTube** **De aanmelding van de browser gebruiken** aan en kies de browser waarin je bent ingelogd. Firefox is het betrouwbaarst |
| De login van de browser kan niet worden gelezen | Sluit de browser helemaal, of kies Firefox of een cookies.txt-bestand |
| Een download mislukt | Probeer het opnieuw. Klik daarna in **Instellingen**, **Updates** op **Nu controleren** en start de app opnieuw |
| Een video speelt niet af of heeft geen geluid | Je speler kent het formaat niet. Open de video met [VLC](https://www.videolan.org), of converteer hem in de app naar MP4. Zet voor de volgende video's **Overal afspeelbaar** aan in de Instellingen |
| Spotify-links werken niet | Controleer je sleutel in **Instellingen**, **Spotify** |
| De knop van de extensie verschijnt niet | Laad de pagina opnieuw. Controleer daarna of de knop aanstaat, via het MediaGrabber-pictogram in de browser |
| De extensie meldt dat de app niet antwoordt | Open de app, dan **Instellingen**, **Browserextensie**, en klik nog eens op **Installeren** |
| De telefoon kan de pagina niet openen | Zet beide apparaten op dezelfde wifi, en sta MediaGrabber toe als Windows Firewall erom vraagt |

Blijft het probleem, [meld het dan](#een-probleem-melden).

## Privacy en veiligheid

MediaGrabber verzamelt niets: geen account, geen statistieken, geen reclame. Het maakt alleen contact met deze diensten:

| Dienst | Waarom | Wanneer |
|---|---|---|
| De site van de video | Om die te downloaden | Als je een link plakt |
| YouTube | Om te zoeken, en om muziek van Spotify en Deezer te vinden | Als je zoekt of downloadt |
| GitHub | Om updates te zoeken | Bij elke start van de app, kan uit |
| Spotify, Deezer | Om de titels van een album of playlist te lezen | Met hun links |
| [LRCLIB](https://lrclib.net) | Om songteksten te vinden, met de artiest en de titel | Bij muziek, kan uit |
| [SponsorBlock](https://sponsor.ajay.app) | Om de gesponsorde stukken te kennen | Alleen als je het aanzet |

### Waar alles wordt opgeslagen

| Computer | Instellingen, geschiedenis en logboeken |
|---|---|
| Windows | `%APPDATA%\MediaGrabber` |
| Mac | `~/Library/Application Support/MediaGrabber` |

Je Spotify-sleutel staat in deze map en wordt alleen voor Spotify gebruikt. In Windows is hij versleuteld, op een Mac niet.

## Vragen

<details>
<summary>Is het echt gratis?</summary>

Ja. Er is geen betaalde versie, geen reclame en geen verzoek om donaties in de app.

</details>

<details>
<summary>Is het legaal?</summary>

De app is een hulpmiddel. Het gaat erom wat je downloadt: je eigen video's, vrije inhoud of inhoud die je mag opslaan zijn geen probleem. Het auteursrecht en de voorwaarden van elke site blijven gelden, en die verschillen per land.

</details>

<details>
<summary>Waarom geeft mijn antivirus of Windows een waarschuwing?</summary>

Omdat de app niet ondertekend is en nog weinig mensen hem hebben gedownload. Je kunt hier alle code lezen, de app zelf bouwen, of de vingerafdruk van je bestand vergelijken met die op de releasepagina.

</details>

<details>
<summary>Is er een versie voor Android, iPhone of Linux?</summary>

Voor Linux wel: er is een [testversie (bèta)](https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta). Voor Android en iPhone niet.

</details>

<details>
<summary>Kan ik meerdere talen gebruiken, of later wisselen?</summary>

Ja. Klik op de twee letters linksonder in het venster, zelfs tijdens een download.

</details>

## Voor ontwikkelaars

De app is geschreven in Python. Het venster toont een lokale webpagina, via [pywebview](https://pywebview.flowrl.com), die met de motor praat.

```mermaid
flowchart LR
  E[Browserextensie] -->|link| M
  P[Interface<br>HTML, CSS, JavaScript] <--> M[Motor<br>Python]
  M --> Y[yt-dlp en Deno]
  M --> S[spotDL]
  M --> F[FFmpeg]
```

### Starten vanuit de broncode

Je hebt Windows 10 of 11 en Python 3.10 of nieuwer nodig.

```
git clone https://github.com/TGGSIO/MediaGrabber.git
cd MediaGrabber
python -m pip install -r requirements.txt
python download_ffmpeg.py
python download_spotdl.py
python download_deno.py
python mediagrabber.py
```

Gebruik op een Mac `python3`, en voer `download_mac.py` uit in plaats van de drie `download_`-scripts.

### De installatiebestanden bouwen

| Opdracht | Resultaat |
|---|---|
| `build.bat` | De Windows-app, in `dist\MediaGrabber\` |
| `build_installer.bat` | Het installatieprogramma voor Windows, in `installer_output\` ([Inno Setup](https://jrsoftware.org/isinfo.php) nodig) |
| `bash build_mac.sh` | De Mac-app en het `.dmg`-bestand, op een Mac |
| `python build_extension.py` | De bestanden van de extensie |

### Tests

`lancer_tests.bat` voert meer dan 500 controles uit: interface, wachtrij, talen, conversie, updates en echte YouTube-downloads. Er worden tijdelijke mappen gebruikt, dus je eigen instellingen en geschiedenis blijven onaangeroerd. Een internetverbinding is nodig.

De Mac-versie wordt gebouwd en getest op de Macs van GitHub, door `.github/workflows/mac.yml`.

### Indeling van het project

```
mediagrabber.py             startpunt
mediagrabber_app/           opslag, updates, songteksten, delen
mediagrabber_app/langues/   vertalingen
mediagrabber_app/engine/    downloads, conversie, geschiedenis, instellingen
mediagrabber_app/window/    het venster (Windows en Mac)
mediagrabber_app/web/       de interface
extension/                  de browserextensie
installateur/               installatieteksten voor talen die in Inno Setup ontbreken
tests/                      automatische tests
```

### Een taal toevoegen

1. Kopieer `mediagrabber_app/langues/es.py` en vertaal de teksten.
2. Voeg de taal toe aan `LANGUAGES` en `_MORE` in `mediagrabber_app/i18n.py`, aan `LOCALES` in `mediagrabber_app/web/js/base.js`, en aan `LANGUAGES` in `gen_build_files.py`.
3. Vertaal `extension/_locales/en/messages.json` in een nieuwe map.
4. Voer `python tests/test_app.py` uit: die wijst ontbrekende teksten aan.

## Een probleem melden

Open een [issue](https://github.com/TGGSIO/MediaGrabber/issues) en vermeld:

- je versie van MediaGrabber en van Windows of macOS;
- wat je deed, en de link als die niet privé is;
- het foutrapport: **Instellingen**, **Hulp**, **Foutrapport**, **Kopiëren**.

Lees het rapport voordat je het plaatst: het bevat de laatste activiteit van de app, ook links. Plaats nooit je Spotify-sleutel of een cookies.txt-bestand.

Verbeteringen van de vertalingen zijn ook welkom: ze zijn nog niet nagelezen door moedertaalsprekers.

## Dankwoord

| Project | Rol | Licentie |
|---|---|---|
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Downloads | Unlicense |
| [FFmpeg](https://ffmpeg.org) | Conversie en fragmenten | GPL |
| [spotDL](https://github.com/spotDL/spotify-downloader) | Spotify-links | MIT |
| [Deno](https://deno.com) | Helpt yt-dlp met YouTube | MIT |
| [pywebview](https://pywebview.flowrl.com) | Het venster | BSD |
| [LRCLIB](https://lrclib.net) | Songteksten | Gratis dienst |
| [SponsorBlock](https://sponsor.ajay.app) | Gesponsorde stukken | CC BY-NC-SA 4.0 |
| [Inter](https://rsms.me/inter/) | Lettertype | OFL |

## Licentie en juridische informatie

MediaGrabber wordt uitgebracht onder de [MIT-licentie](../LICENSE).

Download alleen inhoud waar je het recht toe hebt. Respecteer het auteursrecht en de gebruiksvoorwaarden van elke site. MediaGrabber is niet verbonden aan de sites en merken die hier worden genoemd. De video's in de afbeeldingen zijn verzonnen voorbeelden.
