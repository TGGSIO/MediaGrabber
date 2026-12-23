<img src="docs/logo.png" alt="Logo di MediaGrabber" width="96">

# MediaGrabber

[English](README.md) | [Français](README.fr.md) | [Español](README.es.md) | [Deutsch](README.de.md) | **Italiano** | [Português](README.pt.md)

MediaGrabber è un'app per Windows per scaricare e convertire video e audio.
Funziona con YouTube, Spotify, Deezer, TikTok, Twitch e oltre 1000 altri siti supportati da yt-dlp.

![Scheda Download](docs/screenshots/01_download.png)

## Download

Scarica l'installer per Windows dalla [pagina Releases](https://github.com/TGGSIO/MediaGrabber/releases/latest).
Avvia `MediaGrabber_Setup_v2.4.exe` e segui i passaggi. Non servono i diritti di amministratore.

L'installer non è firmato, quindi Windows può mostrare un avviso la prima volta. Clicca su "Ulteriori informazioni" e poi su "Esegui comunque".

L'app usa WebView2, un componente gratuito di Microsoft già presente in Windows 11 e in quasi tutti i PC con Windows 10. Se manca, l'app apre la pagina per scaricarlo.

## Funzioni

- Scaricare video (MP4, fino a 2K) o audio (MP3, WAV, M4A).
- Scaricare playlist e album, con una coda di download.
- Tagliare una breve clip da un video.
- Link Spotify e Deezer: ogni brano viene cercato e scaricato da YouTube Music.
- Convertire file locali, uno alla volta o in blocco.
- Cronologia dei download con ricerca e filtri.
- Testi sincronizzati, trascinamento, rilevamento degli appunti.
- Inviare un file scaricato al telefono (stessa rete Wi-Fi) con un codice QR.
- Interfaccia in francese e inglese, modalità scura e chiara.
- L'app e yt-dlp si aggiornano da soli.

## Come si usa

1. Copia il link di un video e incollalo nella scheda Download. L'app mostra titolo, durata e qualità disponibili.
2. Scegli un formato e una cartella di destinazione. Per tenere solo una parte del video, attiva "Keep only a clip" e indica inizio e fine.
3. Clicca su Download. Oppure clicca su "Add to queue" per aggiungere più link e scaricarli uno dopo l'altro.
4. Alla fine, clicca su "Open folder", o su "Send to phone" per ottenere un codice QR.

![Download completato](docs/screenshots/02_download_done.png)

Le altre schede:

- **Convert**: scegli un file o un'intera cartella, il formato di uscita, poi clicca su Convert.
- **History**: ritrova i download passati, riscaricali o esporta l'elenco in CSV.
- **Settings**: chiave Spotify, cookie del browser per YouTube, limite di velocità, tema e altro.

| Cronologia | Impostazioni |
|---|---|
| ![Scheda History](docs/screenshots/04_history.png) | ![Scheda Settings](docs/screenshots/05_settings.png) |

| Converti | Modalità scura |
|---|---|
| ![Scheda Convert](docs/screenshots/03_convert.png) | ![Modalità scura](docs/screenshots/06_dark_mode.png) |

L'interfaccia dell'app è disponibile in inglese e francese.
I video mostrati nelle schermate sono esempi inventati.

## Avvio dal codice sorgente

Servono Windows 10 o 11 e Python 3.10 o successivo.

```
git clone https://github.com/TGGSIO/MediaGrabber.git
cd MediaGrabber
python -m pip install -r requirements.txt
python download_ffmpeg.py
python download_spotdl.py
python download_deno.py
python mediagrabber.py
```

La chiave Spotify è salvata cifrata sul tuo computer (Windows DPAPI), mai nella cartella del progetto.

## Creare l'installer

- `build.bat` crea l'app in `dist\MediaGrabber\`.
- `build_installer.bat` crea l'installer in `installer_output\` (usa Inno Setup).

## Test

Avvia `lancer_tests.bat`. Controlla l'interfaccia, la coda di download, la cifratura, l'aggiornamento automatico di yt-dlp e veri download da YouTube (oltre 300 controlli). Usa una configurazione temporanea, quindi le tue impostazioni e la tua cronologia reali non vengono toccate. Serve una connessione a internet.

## Struttura del progetto

```
mediagrabber.py            punto di ingresso
mediagrabber_app/          codice dell'app (Deezer, salvataggio, traduzioni)
mediagrabber_app/engine/   download, conversione, cronologia, impostazioni
mediagrabber_app/window/   la finestra di Windows
mediagrabber_app/web/      l'interfaccia (HTML, CSS, JavaScript)
tests/                     test automatici
docs/screenshots/          immagini di questo README
```

## Avvertenza

Scarica solo contenuti che hai il diritto di scaricare. Rispetta i termini di servizio di ogni sito e il diritto d'autore.

## Licenza

MIT. Vedi [LICENSE](LICENSE).
