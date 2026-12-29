<p align="center"><img src="logo.png" width="120" alt=""></p>

<h1 align="center">MediaGrabber</h1>

<p align="center">Lade Videos und Musik von YouTube, Spotify, TikTok, Twitch und über 1.000 weiteren Seiten herunter.<br>Eine kostenlose App für Windows, Mac und Linux (Beta). Ohne Werbung, ohne Konto.</p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/de/button-windows.svg" height="46" alt="Für Windows herunterladen"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/de/button-mac.svg" height="46" alt="Für Mac herunterladen"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta"><img src="images/de/button-linux.svg" height="46" alt="Für Linux herunterladen"></a>
</p>

<p align="center"><a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.0-rust-beta">Rust-Version für Windows (Beta)</a></p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="https://img.shields.io/github/v/release/TGGSIO/MediaGrabber?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=Version" alt="Version"></a>
  <a href="../LICENSE"><img src="https://img.shields.io/badge/_-MIT-0071e3?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=Lizenz" alt="Lizenz MIT"></a>
</p>

<p align="center"><a href="../README.md">English</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a> · <b>Deutsch</b> · <a href="README.it.md">Italiano</a> · <a href="README.pt.md">Português</a> · <a href="README.nl.md">Nederlands</a> · <a href="README.pl.md">Polski</a> · <a href="README.tr.md">Türkçe</a> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <a href="README.ar.md">العربية</a>‎ · <a href="README.fa.md">فارسی</a>‎ · <a href="README.ur.md">اردو</a>‎ · <a href="README.hi.md">हिन्दी</a> · <a href="README.bn.md">বাংলা</a> · <a href="README.ta.md">தமிழ்</a> · <a href="README.zh.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.vi.md">Tiếng Việt</a> · <a href="README.th.md">ไทย</a> · <a href="README.id.md">Bahasa Indonesia</a> · <a href="README.tl.md">Filipino</a> · <a href="README.sw.md">Kiswahili</a></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/de/demo-dark.webp">
    <img src="images/de/demo-light.webp" width="820" alt="Ein Link wird eingefügt und das Video heruntergeladen">
  </picture>
</p>

## Inhalt

- [Überblick](#überblick)
- [Funktionen](#funktionen)
- [Unterstützte Websites](#unterstützte-websites)
- [Installation](#installation)
- [Anleitung](#anleitung)
- [Browser-Erweiterung](#browser-erweiterung)
- [Spotify und Deezer](#spotify-und-deezer)
- [Einstellungen](#einstellungen)
- [Formate](#formate)
- [Problemlösung](#problemlösung)
- [Datenschutz und Sicherheit](#datenschutz-und-sicherheit)
- [Fragen](#fragen)
- [Für Entwickler](#für-entwickler)
- [Ein Problem melden](#ein-problem-melden)
- [Danksagung](#danksagung)
- [Lizenz und rechtlicher Hinweis](#lizenz-und-rechtlicher-hinweis)

## Überblick

MediaGrabber ist eine Desktop-App, die Videos und Musik auf deinem Computer speichert. Füge einen Link ein oder gib einen Titel ein, wähle das Format und klicke auf Herunterladen. Alles passiert in einem einzigen Fenster, ohne Befehlszeile und ohne weitere Installation.

Die App nutzt [yt-dlp](https://github.com/yt-dlp/yt-dlp), das Standardwerkzeug zum Herunterladen aus dem Web, und hält es von selbst aktuell. Deshalb funktioniert sie mit mehr als 1.000 Websites.

- **Einfach**: ein Link, eine Schaltfläche, eine Datei. Alles andere ist optional.
- **Kostenlos und offen**: keine Werbung, kein Konto, keine Bezahlversion. Der gesamte Code ist hier.
- **Privat**: Es wird nichts gesammelt. Dein Verlauf und deine Einstellungen bleiben auf deinem Computer.
- **25 Sprachen**: von Deutsch und Englisch bis Arabisch, Hindi, Chinesisch und Japanisch. Die ganze Liste steht oben auf dieser Seite.

### Neu in Version 2.7

- **Untertitel** sind jetzt im Video, zusätzlich zur Datei daneben.
- Du kannst **10 Sekunden anhören**, bevor du herunterlädst.
- Das **Vorschaubild** des Videos erscheint in deinem Ordner.
- Die App **warnt dich vor dem Start**, wenn auf der Festplatte zu wenig Platz ist.
- Dein Computer kann sich **ausschalten**, wenn alles fertig ist.
- **Neue Optionen** in den Einstellungen: Überall abspielbar, Gleiche Lautstärke für alle Songs, Kapitel behalten, Song-Infos korrigieren, Ruhezustand verhindern und ein helles oder dunkles Design, das deinem Computer folgt.

Die Änderungen jeder Version stehen auf der [Seite der Versionen](https://github.com/TGGSIO/MediaGrabber/releases/latest).

## Funktionen

| Herunterladen | |
|---|---|
| Video | MP4, von 480p bis zur besten Qualität des Videos, bis zu 4K |
| Ton | MP3 (320 oder 192 kbit/s), WAV oder M4A, mit Titel, Künstler und Cover |
| Suche | Gib einen Titel ein und wähle das Video aus den YouTube-Ergebnissen |
| Playlists und Alben | Alles auf einmal oder nur die ausgewählten Titel, in einem eigenen Ordner |
| Ausschnitte | Behalte einen oder mehrere Teile, gewählt durch Ziehen, nach Kapitel oder Zeit |
| Livestreams | Nimm sie auf und stoppe, wann du willst |
| Tonsprache | Wähle die synchronisierte oder die Originalfassung |
| Untertitel | In der Sprache deiner Wahl, im Video und in einer Datei daneben |
| Songtexte | In die MP3 eingefügt und in einer synchronisierten Datei gespeichert |
| Gesponserte Stellen | Aus YouTube-Videos herausgeschnitten, wenn du willst |

| Organisieren | |
|---|---|
| Warteschlange | Bleibt beim Schließen der App erhalten, mit Pause, Fortsetzen und neuem Versuch |
| Verlauf | Suche, Filter, erneut herunterladen, exportieren |
| Konvertierung | 11 Dateitypen, 9 Ausgabeformate, ein ganzer Ordner auf einmal |
| Handy | Sende die Datei per QR-Code an dein Handy |
| Browser-Erweiterung | Eine Schaltfläche auf Videos in Chrome, Edge und Brave |
| Aussehen | Hell, dunkel oder automatisch, drei Farben |

## Unterstützte Websites

| Website | Was funktioniert |
|---|---|
| YouTube, YouTube Music | Videos, Shorts, Playlists, Alben, Livestreams, Suche |
| Spotify | Titel, Alben und Playlists, mit einem kostenlosen Schlüssel ([so geht es](#spotify)) |
| Deezer | Titel, Alben und Playlists, ohne Konto |
| TikTok, Instagram, Facebook, X, Reddit | Öffentliche Videos |
| Twitch | Livestreams, frühere Übertragungen und Clips |
| Vimeo, Dailymotion, Bilibili | Videos |
| Mehr als 1.000 weitere | Siehe [vollständige Liste](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) |

Musik von Spotify und Deezer stammt nicht aus diesen Diensten: Jeder Titel wird auf YouTube Music gesucht und von dort heruntergeladen.

Geschützte Dienste wie Netflix, Disney+ oder Prime Video funktionieren nicht und werden es auch nicht. Websites ändern sich außerdem oft: Wenn eine nicht mehr geht, hilft meist ein Update von yt-dlp.

## Installation

| Computer | Datei | Du brauchst |
|---|---|---|
| Windows | `MediaGrabber_Setup_v2.7.1.exe` | Windows 10 oder 11 |
| Mac mit Apple-Chip (M1 oder neuer) | `MediaGrabber_v2.7.1_Mac_Apple.dmg` | macOS 13 oder neuer |
| Mac mit Intel-Prozessor | `MediaGrabber_v2.7.1_Mac_Intel.dmg` | macOS 12 oder neuer |

Alle Dateien sind auf der [Seite der Versionen](https://github.com/TGGSIO/MediaGrabber/releases/latest).

Spotify-Links funktionieren nicht auf einem Mac mit Intel-Prozessor.

### Windows

1. Lade die Datei herunter und starte sie.
2. Wähle deine Sprache: Die App nimmt dieselbe.
3. Folge den Schritten. Administratorrechte sind nicht nötig.

> **„Der Computer wurde durch Windows geschützt“?** Das ist normal: Das Installationsprogramm ist nicht signiert, weil ein Zertifikat jedes Jahr Geld kostet. Klicke auf „Weitere Informationen“ und dann auf „Trotzdem ausführen“.

Die App nutzt WebView2, eine kostenlose Komponente von Microsoft, die auf Windows 11 und den meisten PCs mit Windows 10 schon vorhanden ist. Fehlt sie, öffnet die App die Downloadseite.

### Mac

1. Sieh nach, welchen Mac du hast: Apple-Menü, „Über diesen Mac“.
2. Lade die passende Datei herunter und öffne sie.
3. Ziehe MediaGrabber in den Ordner Programme und öffne die App von dort.
4. macOS blockiert sie beim ersten Mal, weil sie nicht von Apple signiert ist. Öffne die Systemeinstellungen, „Datenschutz & Sicherheit“, scrolle nach unten und klicke auf „Dennoch öffnen“.

Die App startet auf Französisch. Zum Ändern klicke unten links auf **FR** und wähle deine Sprache.

### Heruntergeladene Datei prüfen

Die SHA-256-Prüfsumme jeder Datei steht auf der Seite ihrer Version. So vergleichst du sie mit deiner:

```powershell
Get-FileHash .\MediaGrabber_Setup_v2.7.1.exe
```

```bash
shasum -a 256 MediaGrabber_v2.7.1_Mac_Apple.dmg
```

### Aktualisieren

Die App sucht bei jedem Öffnen nach einer neuen Version. Wenn du auf **Später** klickst, meldet sie diese Version eine Woche lang nicht mehr. Klicke unter Windows auf **Installieren**: Sie schließt sich, aktualisiert sich und öffnet sich wieder. Auf dem Mac öffnet sie die Downloadseite. Deine Einstellungen und dein Verlauf bleiben erhalten.

yt-dlp, das Werkzeug hinter den Downloads, aktualisiert sich von selbst im Hintergrund.

### Deinstallieren

- **Windows**: Einstellungen, „Apps“, „Installierte Apps“, MediaGrabber, „Deinstallieren“.
- **Mac**: Ziehe MediaGrabber aus dem Ordner Programme in den Papierkorb.

Deine heruntergeladenen Dateien bleiben, wo sie sind. Deine Einstellungen und dein Verlauf ebenfalls: Um sie zu löschen, entferne den Ordner, der unter [Wo deine Daten liegen](#wo-deine-daten-liegen) steht.

## Anleitung

### Ein Video oder Musik herunterladen

1. Kopiere den Link des Videos in deinem Browser.
2. Klicke in **Herunterladen** auf **Einfügen**. Die App zeigt den Titel, die Dauer und die verfügbaren Qualitäten.
3. Wähle Video oder Audio, dann die Qualität. Die App merkt sich deine Wahl.
4. Prüfe den Ordner in der Zeile **Speichern in**. Am Anfang ist es dein Ordner Downloads.
5. Klicke auf **Herunterladen**. Am Ende bringt dich **Ordner öffnen** zur Datei.

Wenn du diesen Link schon heruntergeladen hast, sagt dir die App Bescheid und zeigt dir den Ordner.

### Ohne Link suchen

Gib anstelle des Links einen Titel ein und drücke die Eingabetaste. Klicke auf ein Ergebnis, um das Format zu wählen.

<p align="center"><img src="images/de/search.webp" width="760" alt="Suchergebnisse für einen Titel"></p>

### Playlists und Alben

Füge den Link der Playlist ein. Am Anfang wird alles heruntergeladen, in einen Ordner mit dem Namen der Playlist. Klicke bei einer YouTube-Playlist auf **Auswählen**, um nur die gewünschten Titel anzukreuzen.

Wenn du dieselbe Playlist später noch einmal herunterlädst, kommen nur die neuen Titel dazu.

<p align="center"><img src="images/de/playlist.webp" width="760" alt="Auswahl der Titel einer Playlist"></p>

### Nur einen Ausschnitt behalten

1. Schalte **Nur einen Ausschnitt behalten** ein.
2. Gib Anfang und Ende ein, zum Beispiel `80`, `1:20` oder `1:02:03`. Oder klicke auf **Bilder** und ziehe über die Bilder des Videos. Hat das Video Kapitel, kannst du auch eines davon wählen.
3. Klicke für einen zweiten Ausschnitt auf **Weiteren Ausschnitt hinzufügen**. Jeder Ausschnitt wird eine eigene Datei.

<p align="center"><img src="images/de/clip.webp" width="760" alt="Auswahl eines Ausschnitts durch Ziehen über die Bilder des Videos"></p>

### Warteschlange, Pause und Fortsetzen

Klicke auf **Zur Warteschlange**, um mehrere Downloads vorzubereiten, dann auf **Alle herunterladen**. Du kannst auch auf **Liste mit Links importieren** klicken, um eine Textdatei mit einem Link pro Zeile hinzuzufügen.

Die Pause-Schaltfläche hält einen Download an, ohne das bereits Geladene zu verlieren. Die Warteschlange bleibt beim Schließen der App erhalten: Du kannst am nächsten Tag weitermachen. **Fehlgeschlagene wiederholen** startet alles neu, was fehlgeschlagen ist.

Ausschnitte und Livestreams lassen sich nicht anhalten.

Während eines Downloads kannst du **Computer danach ausschalten** einschalten. Danach hast du eine Minute, um es dir anders zu überlegen. Die App merkt sich diese Wahl nie.

<p align="center"><img src="images/de/queue.webp" width="760" alt="Die Warteschlange im dunklen Modus"></p>

### Livestreams und Tonsprache

- **Livestream**: Füge den Link ein und klicke auf **Livestream aufnehmen**. Klicke auf **Beenden und behalten**, wann du willst: Das Video bleibt erhalten.
- **Tonsprache**: Wenn ein Video mehrere hat, erscheint eine Zeile **Tonsprache**. Am Anfang ist die Originalfassung gewählt.

### Dateien konvertieren

Lege in **Konvertieren** Dateien oder einen ganzen Ordner ab, wähle das Format und klicke auf **Konvertieren**. Deine Originaldateien werden nicht verändert.

Liegt im Zielordner schon eine Datei mit demselben Namen, bleibt sie erhalten: Die neue bekommt eine Nummer, zum Beispiel „Titel (2)“. Deine Dateien werden nie überschrieben.

<p align="center"><img src="images/de/convert.webp" width="760" alt="Der Bereich Konvertieren mit vier Dateien"></p>

### Verlauf

**Verlauf** behält die Liste deiner Downloads. Du kannst suchen, nach Art oder Website filtern, den Ordner öffnen, erneut herunterladen oder alles als CSV-Datei exportieren, die sich in Excel öffnen lässt. Das Leeren des Verlaufs löscht deine Dateien nicht.

<p align="center"><img src="images/de/history.webp" width="760" alt="Der Bereich Verlauf"></p>

### Ans Handy senden

Klicke nach einem Download auf **Ans Handy senden** und scanne den Code mit deinem Handy. Beide Geräte müssen im selben WLAN sein. Nur die gerade heruntergeladenen Dateien sind erreichbar, unter einer schwer zu erratenden Adresse, bis du auf **Teilen beenden** klickst.

<p align="center"><img src="images/de/phone.webp" width="760" alt="Der QR-Code nach einem Download"></p>

### Tastenkürzel

| Aktion | So geht es |
|---|---|
| Suchen oder bestätigen | Eingabetaste |
| Link löschen, Menü schließen | Esc |
| Anfang oder Ende eines Ausschnitts um 1 Sekunde verschieben | Pfeiltasten nach oben und unten oder das Mausrad |
| Um 10 Sekunden verschieben | Umschalttaste mit den Pfeiltasten |
| Links hinzufügen | Lege einen Link oder eine Textdatei im Fenster ab |
| Dateien konvertieren | Lege Videos, Musik oder einen Ordner im Fenster ab |

## Browser-Erweiterung

Die Erweiterung ist eine kleine Schaltfläche für deinen Browser. Sie gehört ab Version 2.6 zur App.

Eine Schaltfläche erscheint, wenn du mit der Maus über ein Video auf YouTube, Twitch, TikTok, X, Instagram, Facebook, Reddit, Vimeo, Dailymotion oder Bilibili fährst. Ein Klick sendet das Video an MediaGrabber. Ist die App geschlossen, öffnet sie sich von selbst.

<p align="center"><img src="images/de/extension.webp" width="760" alt="Die Schaltfläche der Erweiterung auf einem Video"></p>

**So installierst du sie** in Chrome, Edge oder Brave:

1. Öffne in der App **Einstellungen**, **Browser-Erweiterung**, und klicke auf **Installieren**. Ein Fenster mit einem Ordner namens „Extension MediaGrabber“ öffnet sich.
2. Gib in deinem Browser `chrome://extensions` in die Adressleiste ein.
3. Schalte auf dieser Seite den „Entwicklermodus“ ein.
4. Ziehe den Ordner auf die Seite.
5. Öffne ein Video, zum Beispiel auf YouTube, und fahre mit der Maus darüber: Die Schaltfläche erscheint oben links.

<p align="center"><img src="images/de/extension-install.webp" width="760" alt="Installation der Erweiterung: die Schaltfläche Installieren in den Einstellungen, dann der Ordner, der auf die Seite des Browsers gezogen wird"></p>

**Zwei weitere Möglichkeiten:**

- Rechtsklick auf einen Link oder eine Seite, dann **Mit MediaGrabber herunterladen**.
- Klicke auf das Symbol von MediaGrabber in der Browserleiste: Mit **In MediaGrabber öffnen** wählst du das Format, **Sofort herunterladen** nimmt das letzte. Dort kannst du auch die Schaltfläche auf Videos ausblenden.

Die Erweiterung gibt nur den Link an die App auf deinem Computer weiter. Sie sendet nichts über das Internet.

## Spotify und Deezer

### Spotify

Spotify verlangt einen kostenlosen Schlüssel. Du erstellst ihn nur einmal, in 2 Minuten:

1. Öffne die [Spotify-Seite für Entwickler](https://developer.spotify.com/dashboard) und melde dich an.
2. Klicke auf „Create app“ und gib einen Namen ein, zum Beispiel MediaGrabber.
3. Schreibe bei „Redirect URI“ `http://localhost:8888/callback`
4. Kopiere die Client ID und das Client Secret in **Einstellungen**, **Spotify**.

Füge dann den Link eines Titels, eines Albums oder einer Playlist ein. Die Musik kommt als MP3, mit Cover. Auf dem Mac brauchen Spotify-Links einen Apple-Chip.

### Deezer

Nichts einzurichten: Füge den Link eines Titels, eines Albums oder einer Playlist ein. Werden Titel nicht gefunden, schreibt die App sie in eine Textdatei im selben Ordner.

## Einstellungen

<p align="center"><img src="images/de/settings.webp" width="760" alt="Der Bereich Einstellungen"></p>

| Einstellung | Wozu sie dient | Am Anfang |
|---|---|---|
| **Design**, **Farbe** | Hell, dunkel oder wie dein Computer; Blau, Grün oder Dunkelblau | Dunkel, Blau |
| **Sprache** | Sprache der App | Die der Installation |
| **Höchstgeschwindigkeit** | Begrenzt Downloads, von 1 bis 20 MB/s | Unbegrenzt |
| **Playlists: nur Neues laden** | Überspringt Titel, die du schon hast | Ein |
| **Kopierte Links vorschlagen** | Bietet an, einen Link herunterzuladen, sobald du ihn kopierst | Ein (Mac: aus) |
| **Ruhezustand verhindern** | Der Computer bleibt beim Herunterladen wach. Der Bildschirm darf ausgehen | Aus |
| **Überall abspielbar** | Für iPhones, Fernseher und ältere Geräte. Meistens höchstens 1080p | Aus |
| **Untertitel** | Nur offizielle oder auch automatische | Keine |
| **Sprache der Untertitel** | 25 Sprachen. Sichtbar, wenn Untertitel eingeschaltet sind | Die der App |
| **Kapitel behalten** | Damit du im Video von Teil zu Teil springen kannst, wenn es Kapitel hat | Aus |
| **Gesponserte Stellen herausschneiden** | Entfernt die auf SponsorBlock gemeldeten Stellen | Aus |
| **Songtexte zur Musik hinzufügen** | Sucht den Text jedes Songs | Ein |
| **Gleiche Lautstärke für alle Songs** | Zu laute Songs werden leiser, zu leise Songs lauter | Aus |
| **Song-Infos korrigieren** | Am Ende kannst du über eine Taste Titel, Künstler und Cover ändern | Aus |
| **Anmeldung des Browsers nutzen** | Nutzt deine Anmeldung für Videos, die sie verlangen | Keine |
| **Gleichzeitig geladene Titel** | Deezer-Titel, die gleichzeitig geladen werden, von 1 bis 10 | 3 |
| **Automatisch prüfen** | Sucht nach neuen Versionen der App und von yt-dlp | Ein |

## Formate

| Herunterladen | Gut zu wissen |
|---|---|
| MP4, beste Qualität | Die höchste Qualität des Videos, bis zu 4K. Die Datei kann groß sein |
| MP4 1440p, 1080p, 720p, 480p | Gibt es diese Qualität nicht, nimmt die App die nächstniedrigere und sagt es dir |
| MP3 320 oder 192 kbit/s | Läuft überall |
| M4A | Kleiner als MP3 bei gleicher Qualität |
| WAV | Große Datei, zum Bearbeiten. Der Originalton wird dadurch nicht besser |

| Konvertieren | Formate |
|---|---|
| Von | MP4, MKV, WEBM, AVI, MOV, MP3, M4A, WAV, FLAC, OGG, OPUS |
| Nach | MP3, MP4, WAV, M4A, AVI, MKV, WEBM, OGG, FLAC |

## Problemlösung

| Problem | Lösung |
|---|---|
| YouTube verlangt eine Anmeldung oder hält dich für einen Bot | Schalte in **Einstellungen**, **YouTube**, **Anmeldung des Browsers nutzen** ein und wähle den Browser, in dem du angemeldet bist. Firefox ist am zuverlässigsten |
| Die Anmeldung des Browsers kann nicht gelesen werden | Schließe den Browser vollständig oder wähle Firefox oder eine Datei cookies.txt |
| Ein Download schlägt fehl | Versuche es noch einmal. Klicke dann in **Einstellungen**, **Updates**, auf **Jetzt prüfen** und starte die App neu |
| Ein Video lässt sich nicht abspielen oder hat keinen Ton | Dein Player kennt das Format nicht. Öffne es mit [VLC](https://www.videolan.org) oder konvertiere es in der App in MP4. Schalte für die nächsten Videos **Überall abspielbar** in den Einstellungen ein |
| Spotify-Links funktionieren nicht | Prüfe deinen Schlüssel in **Einstellungen**, **Spotify** |
| Die Schaltfläche der Erweiterung erscheint nicht | Lade die Seite neu. Prüfe dann, ob sie eingeschaltet ist, mit einem Klick auf das Symbol von MediaGrabber im Browser |
| Die Erweiterung meldet, dass die App nicht antwortet | Öffne die App, dann **Einstellungen**, **Browser-Erweiterung**, und klicke noch einmal auf **Installieren** |
| Das Handy kann die Seite nicht öffnen | Verbinde beide Geräte mit demselben WLAN und erlaube MediaGrabber, falls die Windows-Firewall fragt |

Besteht das Problem weiter, [melde es](#ein-problem-melden).

## Datenschutz und Sicherheit

MediaGrabber sammelt nichts: kein Konto, keine Statistiken, keine Werbung. Die App kontaktiert nur diese Dienste:

| Dienst | Warum | Wann |
|---|---|---|
| Die Website des Videos | Um es herunterzuladen | Wenn du einen Link einfügst |
| YouTube | Zum Suchen und um Musik von Spotify und Deezer zu finden | Wenn du suchst oder herunterlädst |
| GitHub | Um nach Updates zu suchen | Bei jedem Öffnen der App, abschaltbar |
| Spotify, Deezer | Um die Titel eines Albums oder einer Playlist zu lesen | Bei deren Links |
| [LRCLIB](https://lrclib.net) | Um Songtexte zu finden, mit Künstler und Titel | Bei Musik, abschaltbar |
| [SponsorBlock](https://sponsor.ajay.app) | Um die gesponserten Stellen zu kennen | Nur wenn du es einschaltest |

### Wo deine Daten liegen

| Computer | Einstellungen, Verlauf und Protokolle |
|---|---|
| Windows | `%APPDATA%\MediaGrabber` |
| Mac | `~/Library/Application Support/MediaGrabber` |

Dein Spotify-Schlüssel liegt in diesem Ordner und wird nur bei Spotify benutzt. Unter Windows ist er verschlüsselt, auf dem Mac nicht.

## Fragen

<details>
<summary>Ist die App wirklich kostenlos?</summary>

Ja. Es gibt keine Bezahlversion, keine Werbung und keine Spendenaufrufe in der App.

</details>

<details>
<summary>Ist das legal?</summary>

Die App ist ein Werkzeug. Entscheidend ist, was du herunterlädst: Deine eigenen Videos, freie Inhalte oder Inhalte, die du speichern darfst, sind kein Problem. Das Urheberrecht und die Bedingungen jeder Website gelten weiterhin, und sie unterscheiden sich von Land zu Land.

</details>

<details>
<summary>Warum zeigt mein Virenschutz oder Windows eine Warnung?</summary>

Weil die App nicht signiert ist und sie bisher nur wenige Leute heruntergeladen haben. Du kannst hier den gesamten Code lesen, die App selbst bauen oder die Prüfsumme deiner Datei mit der auf der Seite der Version vergleichen.

</details>

<details>
<summary>Gibt es eine Version für Android, iPhone oder Linux?</summary>

Für Linux ja: Es gibt eine [Testversion (Beta)](https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta). Für Android und iPhone nicht.

</details>

<details>
<summary>Kann ich die Sprache später ändern?</summary>

Ja. Klicke auf die zwei Buchstaben unten links im Fenster, auch während eines Downloads.

</details>

## Für Entwickler

Die App ist in Python geschrieben. Ihr Fenster zeigt dank [pywebview](https://pywebview.flowrl.com) eine lokale Webseite, die mit dem Kern der App spricht.

```mermaid
flowchart LR
  E[Browser-Erweiterung] -->|Link| M
  P[Oberfläche<br>HTML, CSS, JavaScript] <--> M[Kern<br>Python]
  M --> Y[yt-dlp und Deno]
  M --> S[spotDL]
  M --> F[FFmpeg]
```

### Aus dem Quellcode starten

Du brauchst Windows 10 oder 11 und Python 3.10 oder neuer.

```
git clone https://github.com/TGGSIO/MediaGrabber.git
cd MediaGrabber
python -m pip install -r requirements.txt
python download_ffmpeg.py
python download_spotdl.py
python download_deno.py
python mediagrabber.py
```

Nutze auf dem Mac `python3`, und starte `download_mac.py` statt der drei Skripte `download_`.

### Installationsdateien bauen

| Befehl | Ergebnis |
|---|---|
| `build.bat` | Die Windows-App, in `dist\MediaGrabber\` |
| `build_installer.bat` | Das Windows-Installationsprogramm, in `installer_output\` (braucht [Inno Setup](https://jrsoftware.org/isinfo.php)) |
| `bash build_mac.sh` | Die Mac-App und ihre Datei `.dmg`, auf einem Mac |
| `python build_extension.py` | Die Dateien der Erweiterung |

### Tests

`lancer_tests.bat` führt mehr als 500 Prüfungen aus: Oberfläche, Warteschlange, Sprachen, Konvertierung, Updates und echte YouTube-Downloads. Es nutzt temporäre Ordner, deine eigenen Einstellungen und dein Verlauf bleiben also unberührt. Eine Internetverbindung ist nötig.

Die Mac-Version wird auf den Macs von GitHub gebaut und getestet, mit `.github/workflows/mac.yml`.

### Aufbau des Projekts

```
mediagrabber.py             Einstiegspunkt
mediagrabber_app/           Speicherung, Updates, Songtexte, Teilen
mediagrabber_app/langues/   Übersetzungen
mediagrabber_app/engine/    Downloads, Konvertierung, Verlauf, Einstellungen
mediagrabber_app/window/    das Fenster (Windows und Mac)
mediagrabber_app/web/       die Oberfläche
extension/                  die Browser-Erweiterung
installateur/               Texte des Installers für Sprachen, die Inno Setup fehlen
tests/                      automatische Tests
```

### Eine Sprache hinzufügen

1. Kopiere `mediagrabber_app/langues/es.py` und übersetze die Texte.
2. Ergänze die Sprache in `LANGUAGES` und `_MORE` in `mediagrabber_app/i18n.py`, in `LOCALES` in `mediagrabber_app/web/js/base.js` und in `LANGUAGES` in `gen_build_files.py`.
3. Übersetze `extension/_locales/en/messages.json` in einem neuen Ordner.
4. Starte `python tests/test_app.py`: Es zeigt fehlende Texte an.

## Ein Problem melden

Öffne ein [Issue](https://github.com/TGGSIO/MediaGrabber/issues) und nenne:

- deine Version von MediaGrabber und von Windows oder macOS;
- was du gemacht hast, und den Link, falls er nicht privat ist;
- den Fehlerbericht: **Einstellungen**, **Hilfe**, **Fehlerbericht**, **Kopieren**.

Lies den Bericht, bevor du ihn veröffentlichst: Er enthält die letzten Vorgänge der App, auch Links. Veröffentliche nie deinen Spotify-Schlüssel oder eine Datei cookies.txt.

Korrekturen an den Übersetzungen sind ebenfalls willkommen: Sie wurden noch nicht von Muttersprachlern geprüft.

## Danksagung

| Projekt | Aufgabe | Lizenz |
|---|---|---|
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Downloads | Unlicense |
| [FFmpeg](https://ffmpeg.org) | Konvertierung und Ausschnitte | GPL |
| [spotDL](https://github.com/spotDL/spotify-downloader) | Spotify-Links | MIT |
| [Deno](https://deno.com) | Hilft yt-dlp bei YouTube | MIT |
| [pywebview](https://pywebview.flowrl.com) | Das Fenster | BSD |
| [LRCLIB](https://lrclib.net) | Songtexte | Kostenloser Dienst |
| [SponsorBlock](https://sponsor.ajay.app) | Gesponserte Stellen | CC BY-NC-SA 4.0 |
| [Inter](https://rsms.me/inter/) | Schrift | OFL |

## Lizenz und rechtlicher Hinweis

MediaGrabber steht unter der [MIT-Lizenz](../LICENSE).

Lade nur herunter, was du herunterladen darfst. Beachte das Urheberrecht und die Nutzungsbedingungen jeder Website. MediaGrabber ist mit den hier genannten Websites und Marken nicht verbunden. Die Videos auf den Bildern sind erfundene Beispiele.
