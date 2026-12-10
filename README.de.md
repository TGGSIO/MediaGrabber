# MediaGrabber

[English](README.md) | [Français](README.fr.md) | [Español](README.es.md) | **Deutsch** | [Italiano](README.it.md) | [Português](README.pt.md)

MediaGrabber ist eine Windows-App zum Herunterladen und Konvertieren von Videos und Audio.
Sie funktioniert mit YouTube, Spotify, Deezer, TikTok, Twitch und über 1000 weiteren Seiten, die yt-dlp unterstützt.

![Tab Download](docs/screenshots/01_download.png)

## Herunterladen

Lade den Windows-Installer von der [Releases-Seite](https://github.com/TGGSIO/MediaGrabber/releases/latest) herunter.
Starte `MediaGrabber_Setup_v2.3.exe` und folge den Schritten. Administratorrechte sind nicht nötig.

Der Installer ist nicht signiert. Windows kann beim ersten Start eine Warnung zeigen. Klicke auf "Weitere Informationen" und dann auf "Trotzdem ausführen".

## Funktionen

- Videos (MP4, bis 2K) oder Audio (MP3, WAV, M4A) herunterladen.
- Playlists und Alben herunterladen, mit einer Warteschlange.
- Einen kurzen Ausschnitt aus einem Video schneiden.
- Spotify-Downloads über spotDL, Deezer-Downloads mit YouTube Music als Ersatz.
- Lokale Dateien konvertieren, einzeln oder im Stapel.
- Download-Verlauf mit Suche und Filtern.
- Synchronisierte Songtexte, Drag and Drop, Erkennung der Zwischenablage.
- Eine heruntergeladene Datei per QR-Code aufs Handy schicken (gleiches WLAN).
- Oberfläche auf Französisch und Englisch, dunkler und heller Modus.
- Die App und yt-dlp aktualisieren sich automatisch.

## Bedienung

1. Kopiere einen Videolink und füge ihn im Tab Download ein. Die App zeigt Titel, Länge und verfügbare Qualitäten.
2. Wähle ein Format und einen Zielordner. Um nur einen Teil des Videos zu behalten, gib Start und Ende beim Ausschnitt (Clip) ein.
3. Klicke auf Download. Oder klicke auf "+ Queue", um mehrere Links hinzuzufügen und nacheinander herunterzuladen.
4. Danach klicke auf "Open folder" oder auf "Send to phone", um einen QR-Code zu erhalten.

![Download fertig](docs/screenshots/02_download_done.png)

Die anderen Tabs:

- **Convert**: Datei oder ganzen Ordner wählen, Ausgabeformat wählen, auf Convert klicken.
- **History**: frühere Downloads finden, erneut herunterladen oder die Liste als CSV exportieren.
- **Settings**: Spotify-Schlüssel, Deezer-Konto, Browser-Cookies für YouTube, Geschwindigkeitslimit, Design und mehr.

| Verlauf | Einstellungen |
|---|---|
| ![Tab History](docs/screenshots/04_history.png) | ![Tab Settings](docs/screenshots/05_settings.png) |

| Konvertieren | Heller Modus |
|---|---|
| ![Tab Convert](docs/screenshots/03_convert.png) | ![Heller Modus](docs/screenshots/06_light_mode.png) |

Die App-Oberfläche gibt es auf Englisch und Französisch.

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

Spotify- und Deezer-Zugangsdaten werden verschlüsselt auf deinem Computer gespeichert (Windows DPAPI), nie im Projektordner.

## Installer bauen

- `build.bat` erstellt die App in `dist\MediaGrabber\`.
- `build_installer.bat` erstellt den Installer in `installer_output\` (nutzt Inno Setup).

## Tests

Starte `lancer_tests.bat`. Es prüft die Oberfläche, die Warteschlange, die Verschlüsselung, das automatische Update von yt-dlp und echte YouTube-Downloads (138 Prüfungen). Es nutzt eine temporäre Konfiguration, deine echten Einstellungen und dein Verlauf bleiben unberührt. Eine Internetverbindung ist nötig.

## Projektstruktur

```
mediagrabber.py        Einstiegspunkt
mediagrabber_app/      App-Code (Downloads, Deezer, Speicherung, Übersetzungen)
mediagrabber_app/ui/   Oberfläche (eine Datei pro Tab, Downloads)
tests/                 automatische Tests
docs/screenshots/      Bilder für diese README
```

## Hinweis

Lade nur Inhalte herunter, zu deren Download du berechtigt bist. Beachte die Nutzungsbedingungen der Seiten und das Urheberrecht.

## Lizenz

MIT. Siehe [LICENSE](LICENSE).
