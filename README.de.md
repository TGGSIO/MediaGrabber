<img src="docs/logo.png" alt="MediaGrabber-Logo" width="96">

# MediaGrabber

[English](README.md) | [Français](README.fr.md) | [Español](README.es.md) | **Deutsch** | [Italiano](README.it.md) | [Português](README.pt.md)

MediaGrabber ist eine Windows-App zum Herunterladen und Konvertieren von Videos und Audio.
Sie funktioniert mit YouTube, Spotify, Deezer, TikTok, Twitch und über 1000 weiteren Seiten, die yt-dlp unterstützt.

![Tab Download](docs/screenshots/01_download.png)

## Herunterladen

Lade den Windows-Installer von der [Releases-Seite](https://github.com/TGGSIO/MediaGrabber/releases/latest) herunter.
Starte `MediaGrabber_Setup_v2.6.exe` und folge den Schritten. Administratorrechte sind nicht nötig.

Der Installer ist nicht signiert. Windows kann beim ersten Start eine Warnung zeigen. Klicke auf "Weitere Informationen" und dann auf "Trotzdem ausführen".

Die App nutzt WebView2, eine kostenlose Microsoft-Komponente, die in Windows 11 und auf fast allen Windows-10-PCs schon vorhanden ist. Fehlt sie, öffnet die App die Download-Seite.

## Funktionen

- Videos (MP4, bis 2K) oder Audio (MP3, WAV, M4A) herunterladen.
- YouTube nach Namen durchsuchen oder einen Link einfügen.
- Playlists und Alben herunterladen. Bei einer YouTube-Playlist kannst du nur die gewünschten Titel ankreuzen.
- Warteschlange, die beim Schließen der App erhalten bleibt.
- Einen oder mehrere Ausschnitte aus einem Video schneiden: durch Ziehen über die Bilder, nach Kapitel oder durch Eingabe der Zeiten.
- Spotify- und Deezer-Links: Jeder Titel wird auf YouTube Music gesucht und von dort heruntergeladen.
- Lokale Dateien konvertieren, einzeln oder im Stapel.
- Download-Verlauf mit Suche und Filtern.
- Gesponserte Stellen aus YouTube-Videos herausschneiden (optional, mit [SponsorBlock](https://sponsor.ajay.app)).
- Einen Download anhalten und später fortsetzen, auch nach dem Schließen der App.
- Die Tonsprache wählen, wenn ein Video mehrere hat.
- Einen Livestream aufnehmen und jederzeit beenden: Das Video bleibt erhalten.
- Browser-Erweiterung: Eine Schaltfläche auf Videos schickt sie an die App.
- Synchronisierte Songtexte, Drag and Drop, Erkennung der Zwischenablage.
- Eine heruntergeladene Datei per QR-Code aufs Handy schicken (gleiches WLAN).
- Oberfläche auf Französisch und Englisch, dunkler und heller Modus.
- Die App und yt-dlp aktualisieren sich automatisch.

## Bedienung

1. Kopiere einen Videolink und füge ihn im Tab Download ein, oder gib einen Titel ein und drücke Enter. Die App zeigt Titel, Länge und verfügbare Qualitäten.
2. Wähle ein Format und einen Zielordner. Um nur einen Teil des Videos zu behalten, schalte "Keep only a clip" ein und gib Start und Ende an.
3. Klicke auf Download. Oder klicke auf "Add to queue", um mehrere Links hinzuzufügen und nacheinander herunterzuladen.
4. Danach klicke auf "Open folder" oder auf "Send to phone", um einen QR-Code zu erhalten.

![Ausschnitt wählen](docs/screenshots/07_clip.png)

![Download fertig](docs/screenshots/02_download_done.png)

Die anderen Tabs:

- **Convert**: Datei oder ganzen Ordner wählen, Ausgabeformat wählen, auf Convert klicken.
- **History**: frühere Downloads finden, erneut herunterladen oder die Liste als CSV exportieren.
- **Settings**: Spotify-Schlüssel, Browser-Cookies für YouTube, Geschwindigkeitslimit, Design und mehr.

| Verlauf | Einstellungen |
|---|---|
| ![Tab History](docs/screenshots/04_history.png) | ![Tab Settings](docs/screenshots/05_settings.png) |

| Konvertieren | Dunkler Modus |
|---|---|
| ![Tab Convert](docs/screenshots/03_convert.png) | ![Dunkler Modus](docs/screenshots/06_dark_mode.png) |

Die App-Oberfläche gibt es auf Englisch und Französisch.
Die Videos in den Screenshots sind erfundene Beispiele.

## Browser-Erweiterung

Für Chrome, Edge und Brave. Öffne in der App Settings, "Browser extension", klicke auf Install und folge den vier Schritten.
Danach erscheint eine Download-Schaltfläche, wenn du mit der Maus über ein Video auf YouTube, Twitch, TikTok, X, Instagram, Vimeo und anderen Seiten fährst. Auch der Rechtsklick auf einen Link funktioniert.
Die Erweiterung gibt nur den Link an die App auf deinem Computer weiter. Sie sendet nichts ins Internet und öffnet keinen Port.

## Aus dem Quellcode starten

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

Der Spotify-Schlüssel wird verschlüsselt auf deinem Computer gespeichert (Windows DPAPI), nie im Projektordner.

## Installer bauen

- `build.bat` erstellt die App in `dist\MediaGrabber\`.
- `build_installer.bat` erstellt den Installer in `installer_output\` (nutzt Inno Setup).

## Tests

Starte `lancer_tests.bat`. Es prüft die Oberfläche, die Warteschlange, die Verschlüsselung, das automatische Update von yt-dlp und echte YouTube-Downloads (über 400 Prüfungen). Es nutzt eine temporäre Konfiguration, deine echten Einstellungen und dein Verlauf bleiben unberührt. Eine Internetverbindung ist nötig.

## Projektstruktur

```
mediagrabber.py            Einstiegspunkt
mediagrabber_app/          App-Code (Deezer, Speicherung, Übersetzungen)
mediagrabber_app/engine/   Downloads, Konvertierung, Verlauf, Einstellungen
mediagrabber_app/window/   das Windows-Fenster
mediagrabber_app/web/      die Oberfläche (HTML, CSS, JavaScript)
extension/                 die Browser-Erweiterung
tests/                     automatische Tests
docs/screenshots/          Bilder für diese README
```

## Hinweis

Lade nur Inhalte herunter, zu deren Download du berechtigt bist. Beachte die Nutzungsbedingungen der Seiten und das Urheberrecht.

## Lizenz

MIT. Siehe [LICENSE](LICENSE).
