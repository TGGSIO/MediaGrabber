<p align="center"><img src="logo.png" width="120" alt=""></p>

<h1 align="center">MediaGrabber</h1>

<p align="center">Scarica video e musica da YouTube, Spotify, TikTok, Twitch e oltre 1.000 altri siti.<br>Un'app gratuita per Windows, Mac e Linux (beta). Senza pubblicità e senza account.</p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/it/button-windows.svg" height="46" alt="Scarica per Windows"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/it/button-mac.svg" height="46" alt="Scarica per Mac"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta"><img src="images/it/button-linux.svg" height="46" alt="Scarica per Linux"></a>
</p>

<p align="center"><a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.0-rust-beta">Versione in Rust per Windows (beta)</a></p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="https://img.shields.io/github/v/release/TGGSIO/MediaGrabber?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=versione" alt="versione"></a>
  <a href="../LICENSE"><img src="https://img.shields.io/badge/_-MIT-0071e3?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=licenza" alt="licenza MIT"></a>
</p>

<p align="center"><a href="../README.md">English</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a> · <a href="README.de.md">Deutsch</a> · <b>Italiano</b> · <a href="README.pt.md">Português</a> · <a href="README.nl.md">Nederlands</a> · <a href="README.pl.md">Polski</a> · <a href="README.tr.md">Türkçe</a> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <a href="README.ar.md">العربية</a>‎ · <a href="README.fa.md">فارسی</a>‎ · <a href="README.ur.md">اردو</a>‎ · <a href="README.hi.md">हिन्दी</a> · <a href="README.bn.md">বাংলা</a> · <a href="README.ta.md">தமிழ்</a> · <a href="README.zh.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.vi.md">Tiếng Việt</a> · <a href="README.th.md">ไทย</a> · <a href="README.id.md">Bahasa Indonesia</a> · <a href="README.tl.md">Filipino</a> · <a href="README.sw.md">Kiswahili</a></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/it/demo-dark.webp">
    <img src="images/it/demo-light.webp" width="820" alt="Si incolla un link e si scarica il video">
  </picture>
</p>

## Indice

- [Presentazione](#presentazione)
- [Funzioni](#funzioni)
- [Siti supportati](#siti-supportati)
- [Installazione](#installazione)
- [Guida all'uso](#guida-alluso)
- [Estensione per il browser](#estensione-per-il-browser)
- [Spotify e Deezer](#spotify-e-deezer)
- [Impostazioni](#impostazioni)
- [Formati](#formati)
- [Risoluzione dei problemi](#risoluzione-dei-problemi)
- [Privacy e sicurezza](#privacy-e-sicurezza)
- [Domande](#domande)
- [Per gli sviluppatori](#per-gli-sviluppatori)
- [Segnalare un problema](#segnalare-un-problema)
- [Ringraziamenti](#ringraziamenti)
- [Licenza e note legali](#licenza-e-note-legali)

## Presentazione

MediaGrabber è un'applicazione per computer che salva video e musica. Incolla un link, o scrivi un titolo, scegli il formato e fai clic su Scarica. Tutto avviene in una sola finestra, senza riga di comando e senza altro da installare.

Si basa su [yt-dlp](https://github.com/yt-dlp/yt-dlp), lo strumento di riferimento per scaricare dal web, e lo tiene aggiornato da sola. È per questo che funziona con più di 1.000 siti.

- **Semplice**: un link, un pulsante, un file. Tutto il resto è facoltativo.
- **Gratuita e aperta**: niente pubblicità, niente account, nessuna versione a pagamento. Tutto il codice è qui.
- **Privata**: non viene raccolto nulla. La cronologia e le impostazioni restano sul tuo computer.
- **25 lingue**: dall'italiano e dall'inglese all'arabo, all'hindi, al cinese e al giapponese. L'elenco completo è in cima a questa pagina.

### Novità della versione 2.7

- I **sottotitoli** ora sono dentro il video, oltre che nel file accanto.
- Puoi **ascoltare 10 secondi** prima di scaricare.
- La **miniatura** del video si vede nella tua cartella.
- L'app **ti avvisa prima di iniziare** se non c'è abbastanza spazio sul disco.
- Il computer può **spegnersi** quando tutto è finito.
- **Nuove opzioni** nelle Impostazioni: Compatibile ovunque, Stesso volume per tutti i brani, Mantieni i capitoli, Correggi i dati dei brani, Impedisci la sospensione, e un tema chiaro o scuro che segue il tuo computer.

L'elenco delle modifiche di ogni versione è nella [pagina delle versioni](https://github.com/TGGSIO/MediaGrabber/releases/latest).

## Funzioni

| Scaricare | |
|---|---|
| Video | MP4, da 480p alla migliore qualità offerta dal video, fino al 4K |
| Audio | MP3 (320 o 192 kbps), WAV o M4A, con titolo, artista e copertina |
| Ricerca | Scrivi un titolo e scegli il video tra i risultati di YouTube |
| Playlist e album | Tutto insieme, o solo i brani che selezioni, in una cartella dedicata |
| Estratti | Conserva una o più parti, scelte trascinando, per capitolo o per tempo |
| Dirette | Registrale e fermati quando vuoi |
| Lingua dell'audio | Scegli la versione doppiata o quella originale |
| Sottotitoli | Nella lingua che preferisci, dentro il video e in un file accanto |
| Testi | Aggiunti all'MP3 e salvati in un file sincronizzato |
| Parti sponsorizzate | Tagliate dai video di YouTube, se vuoi |

| Organizzare | |
|---|---|
| Coda | Conservata quando chiudi l'app, con pausa, ripresa e nuovo tentativo |
| Cronologia | Ricerca, filtri, nuovo download, esportazione |
| Conversione | 11 tipi di file accettati, 9 formati di uscita, una cartella intera in una volta |
| Telefono | Invia il file al telefono con un codice QR |
| Estensione per il browser | Un pulsante sui video in Chrome, Edge e Brave |
| Aspetto | Chiaro, scuro o automatico, tre colori |

## Siti supportati

| Sito | Che cosa funziona |
|---|---|
| YouTube, YouTube Music | Video, Shorts, playlist, album, dirette, ricerca |
| Spotify | Brani, album e playlist, con una chiave gratuita ([come fare](#spotify)) |
| Deezer | Brani, album e playlist, senza account |
| TikTok, Instagram, Facebook, X, Reddit | Video pubblici |
| Twitch | Dirette, trasmissioni passate e clip |
| Vimeo, Dailymotion, Bilibili | Video |
| Più di 1.000 altri | Vedi l'[elenco completo](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) |

La musica di Spotify e Deezer non viene presa da questi servizi: ogni brano viene cercato su YouTube Music e scaricato da lì.

I servizi protetti come Netflix, Disney+ o Prime Video non funzionano, e non funzioneranno. Inoltre i siti cambiano spesso: se uno smette di funzionare, di solito basta un aggiornamento di yt-dlp.

## Installazione

| Computer | File | Ti serve |
|---|---|---|
| Windows | `MediaGrabber_Setup_v2.7.1.exe` | Windows 10 o 11 |
| Mac con chip Apple (M1 o successivo) | `MediaGrabber_v2.7.1_Mac_Apple.dmg` | macOS 13 o successivo |
| Mac con processore Intel | `MediaGrabber_v2.7.1_Mac_Intel.dmg` | macOS 12 o successivo |

Tutti i file sono nella [pagina delle versioni](https://github.com/TGGSIO/MediaGrabber/releases/latest).

I link di Spotify non funzionano su un Mac con processore Intel.

### Windows

1. Scarica il file e aprilo.
2. Scegli la tua lingua: l'app userà la stessa.
3. Segui i passaggi. Non servono i diritti di amministratore.

> **"PC protetto da Windows"?** È normale: il programma di installazione non è firmato, perché un certificato si paga ogni anno. Fai clic su "Ulteriori informazioni" e poi su "Esegui comunque".

L'app usa WebView2, un componente gratuito di Microsoft già presente su Windows 11 e sulla maggior parte dei PC con Windows 10. Se manca, l'app apre la sua pagina di download.

### Mac

1. Guarda quale Mac hai: menu Apple, "Informazioni su questo Mac".
2. Scarica il file corrispondente e aprilo.
3. Trascina MediaGrabber in Applicazioni e aprilo da quella cartella.
4. macOS lo blocca la prima volta, perché l'app non è firmata da Apple. Apri Impostazioni di Sistema, "Privacy e sicurezza", scorri in basso e fai clic su "Apri comunque".

L'app si avvia in francese. Per cambiare, fai clic su **FR** in basso a sinistra e scegli la tua lingua.

### Verificare il file scaricato

L'impronta SHA-256 di ogni file è nella pagina della sua versione. Per confrontarla con la tua:

```powershell
Get-FileHash .\MediaGrabber_Setup_v2.7.1.exe
```

```bash
shasum -a 256 MediaGrabber_v2.7.1_Mac_Apple.dmg
```

### Aggiornare

L'app cerca una nuova versione a ogni apertura. Se fai clic su **Più tardi**, non segnala più quella versione per una settimana. Su Windows, fai clic su **Installa**: si chiude, si aggiorna e si riapre. Su Mac, apre la pagina di download. Le impostazioni e la cronologia vengono conservate.

yt-dlp, il motore di download, si aggiorna da solo in background.

### Disinstallare

- **Windows**: Impostazioni, "App", "App installate", MediaGrabber, "Disinstalla".
- **Mac**: trascina MediaGrabber da Applicazioni al Cestino.

I file scaricati restano dove sono. Anche le impostazioni e la cronologia: per cancellarle, elimina la cartella indicata in [Dove si trovano i tuoi dati](#dove-si-trovano-i-tuoi-dati).

## Guida all'uso

### Scaricare un video o un brano

1. Copia il link del video nel tuo browser.
2. In **Scarica**, fai clic su **Incolla**. L'app mostra il titolo, la durata e le qualità disponibili.
3. Scegli video o audio, poi la qualità. L'app ricorda la tua scelta.
4. Controlla la cartella nella riga **Salva in**. All'inizio è la cartella Download.
5. Fai clic su **Scarica**. Alla fine, **Apri la cartella** ti porta al file.

Se hai già scaricato questo link, l'app te lo dice e ti mostra la cartella.

### Cercare senza link

Scrivi un titolo al posto del link, poi premi Invio. Fai clic su un risultato per scegliere il formato.

<p align="center"><img src="images/it/search.webp" width="760" alt="Risultati di ricerca per un titolo"></p>

### Playlist e album

Incolla il link della playlist. All'inizio viene scaricato tutto, in una cartella con il nome della playlist. Per una playlist di YouTube, fai clic su **Scegli** per selezionare solo i brani che vuoi.

Se scarichi di nuovo la stessa playlist più tardi, vengono aggiunti solo i brani nuovi.

<p align="center"><img src="images/it/playlist.webp" width="760" alt="Scelta dei brani di una playlist"></p>

### Conservare solo un estratto

1. Attiva **Tieni solo una clip**.
2. Scrivi l'inizio e la fine, per esempio `80`, `1:20` o `1:02:03`. Oppure fai clic su **Immagini** e trascina sulle immagini del video. Se il video ha dei capitoli, puoi anche sceglierne uno.
3. Per un secondo estratto, fai clic su **Aggiungi un'altra clip**. Ogni estratto diventa un file.

<p align="center"><img src="images/it/clip.webp" width="760" alt="Scelta di un estratto trascinando sulle immagini del video"></p>

### Coda, pausa e ripresa

Fai clic su **Aggiungi alla coda** per preparare più download, poi su **Scarica tutto**. Puoi anche fare clic su **Importa un elenco di link** per aggiungere un file di testo con un link per riga.

Il pulsante di pausa ferma un download senza perdere ciò che è già arrivato. La coda viene conservata quando chiudi l'app: puoi finire il giorno dopo. **Riprova quelli falliti** rilancia tutto ciò che non è riuscito.

Gli estratti e le dirette non si possono mettere in pausa.

Durante un download puoi attivare **Spegni il computer alla fine**. Hai poi un minuto per cambiare idea. L'app non ricorda mai questa scelta.

<p align="center"><img src="images/it/queue.webp" width="760" alt="La coda dei download, in modalità scura"></p>

### Dirette e lingua dell'audio

- **Diretta**: incolla il suo link e fai clic su **Registra la diretta**. Fai clic su **Ferma e conserva** quando vuoi: il video viene conservato.
- **Lingua dell'audio**: quando un video ne ha più di una, compare una riga **Lingua dell'audio**. All'inizio è scelta la versione originale.

### Convertire file

In **Converti**, trascina dei file o una cartella intera, scegli il formato e fai clic su **Converti**. I file di partenza non vengono modificati.

Se nella cartella di destinazione c'è già un file con lo stesso nome, viene conservato: il nuovo prende un numero, per esempio «titolo (2)». I tuoi file non vengono mai sovrascritti.

<p align="center"><img src="images/it/convert.webp" width="760" alt="La scheda Converti con quattro file"></p>

### Cronologia

**Cronologia** conserva l'elenco dei tuoi download. Puoi cercare, filtrare per tipo o per sito, aprire la cartella, scaricare di nuovo, o esportare tutto in un file CSV che si apre con Excel. Cancellare la cronologia non elimina i tuoi file.

<p align="center"><img src="images/it/history.webp" width="760" alt="La scheda Cronologia"></p>

### Inviare al telefono

Alla fine di un download, fai clic su **Invia al telefono** e scansiona il codice con il telefono. I due dispositivi devono essere sulla stessa rete Wi-Fi. Sono accessibili solo i file appena scaricati, a un indirizzo difficile da indovinare, finché non fai clic su **Interrompi la condivisione**.

<p align="center"><img src="images/it/phone.webp" width="760" alt="Il codice QR mostrato dopo un download"></p>

### Scorciatoie

| Azione | Come |
|---|---|
| Cercare, o confermare | Invio |
| Cancellare il link, chiudere un menu | Esc |
| Spostare l'inizio o la fine di un estratto di 1 secondo | Frecce su e giù, o la rotellina del mouse |
| Spostarlo di 10 secondi | Maiusc con le frecce |
| Aggiungere link | Trascina un link o un file di testo sulla finestra |
| Convertire file | Trascina video, musica o una cartella sulla finestra |

## Estensione per il browser

L'estensione è un piccolo pulsante aggiunto al tuo browser. È inclusa nell'app, a partire dalla versione 2.6.

Un pulsante compare quando passi il mouse su un video di YouTube, Twitch, TikTok, X, Instagram, Facebook, Reddit, Vimeo, Dailymotion o Bilibili. Un clic invia il video a MediaGrabber, che si apre da solo se è chiuso.

<p align="center"><img src="images/it/extension.webp" width="760" alt="Il pulsante dell'estensione su un video"></p>

**Per installarla** in Chrome, Edge o Brave:

1. Nell'app, apri **Impostazioni**, **Estensione per il browser**, e fai clic su **Installa**. Si apre una finestra con una cartella chiamata "Extension MediaGrabber".
2. Nel tuo browser, scrivi `chrome://extensions` nella barra degli indirizzi.
3. Attiva la "Modalità sviluppatore" in quella pagina.
4. Trascina la cartella sulla pagina.
5. Apri un video, per esempio su YouTube, e passaci sopra il mouse: il pulsante compare in alto a sinistra.

<p align="center"><img src="images/it/extension-install.webp" width="760" alt="Installazione dell'estensione: il pulsante Installa nelle Impostazioni, poi la cartella trascinata sulla pagina del browser"></p>

**Altri due modi di usarla:**

- Clic destro su un link o una pagina, poi **Scarica con MediaGrabber**.
- Fai clic sull'icona di MediaGrabber nella barra del browser: **Apri in MediaGrabber** ti lascia scegliere il formato, **Scarica subito** usa l'ultimo. Lì puoi anche nascondere il pulsante sui video.

L'estensione passa solo il link all'app sul tuo computer. Non invia nulla su internet.

## Spotify e Deezer

### Spotify

Spotify richiede una chiave gratuita. Si crea una sola volta, in 2 minuti:

1. Apri la [pagina di Spotify per sviluppatori](https://developer.spotify.com/dashboard) e accedi.
2. Fai clic su "Create app" e dai un nome, per esempio MediaGrabber.
3. In "Redirect URI", scrivi `http://localhost:8888/callback`
4. Copia il Client ID e il Client Secret in **Impostazioni**, **Spotify**.

Poi incolla il link di un brano, un album o una playlist. La musica arriva in MP3, con la copertina. Su Mac, i link di Spotify richiedono un chip Apple.

### Deezer

Niente da configurare: incolla il link di un brano, un album o una playlist. Se alcuni brani non si trovano, l'app li elenca in un file di testo, nella stessa cartella.

## Impostazioni

<p align="center"><img src="images/it/settings.webp" width="760" alt="La scheda Impostazioni"></p>

| Impostazione | A che cosa serve | All'inizio |
|---|---|---|
| **Tema**, **Colore** | Chiaro, scuro o come il tuo computer; blu, verde o blu scuro | Scuro, blu |
| **Lingua** | Lingua dell'app | Quella dell'installazione |
| **Velocità massima** | Limita i download, da 1 a 20 MB/s | Illimitata |
| **Playlist: scarica solo le novità** | Salta i brani che hai già | Attivo |
| **Proponi i link copiati** | Propone di scaricare un link appena lo copi | Attivo (Mac: disattivato) |
| **Impedisci la sospensione** | Il computer resta attivo durante i download. Lo schermo può spegnersi | Disattivato |
| **Compatibile ovunque** | Per iPhone, TV e dispositivi meno recenti. Quasi sempre, al massimo 1080p | Disattivato |
| **Sottotitoli** | Solo ufficiali o anche automatici | Nessuno |
| **Lingua dei sottotitoli** | 25 lingue. Visibile quando i sottotitoli sono attivi | Quella dell'app |
| **Mantieni i capitoli** | Per passare da una parte all'altra del video, se ha dei capitoli | Disattivato |
| **Togli le parti sponsorizzate** | Toglie le parti segnalate su SponsorBlock | Disattivato |
| **Aggiungi i testi alla musica** | Cerca il testo di ogni canzone | Attivo |
| **Stesso volume per tutti i brani** | I brani troppo forti vengono abbassati, quelli troppo deboli alzati | Disattivato |
| **Correggi i dati dei brani** | Alla fine, un pulsante permette di cambiare titolo, artista e copertina | Disattivato |
| **Usa l'accesso del browser** | Usa il tuo accesso per i video che lo richiedono | Nessuno |
| **Brani scaricati insieme** | Brani di Deezer scaricati insieme, da 1 a 10 | 3 |
| **Controlla automaticamente** | Cerca nuove versioni dell'app e di yt-dlp | Attivo |

## Formati

| Scaricare | Da sapere |
|---|---|
| MP4, qualità migliore | La qualità più alta del video, fino al 4K. Il file può essere pesante |
| MP4 1440p, 1080p, 720p, 480p | Se questa qualità non esiste, l'app prende la più vicina al di sotto e te lo dice |
| MP3 320 o 192 kbps | Funziona ovunque |
| M4A | Più leggero dell'MP3 a parità di qualità |
| WAV | File pesante, per il montaggio. Non migliora l'audio originale |

| Convertire | Formati |
|---|---|
| Da | MP4, MKV, WEBM, AVI, MOV, MP3, M4A, WAV, FLAC, OGG, OPUS |
| A | MP3, MP4, WAV, M4A, AVI, MKV, WEBM, OGG, FLAC |

## Risoluzione dei problemi

| Problema | Soluzione |
|---|---|
| YouTube chiede l'accesso, o ti scambia per un bot | In **Impostazioni**, **YouTube**, attiva **Usa l'accesso del browser** e scegli il browser in cui hai effettuato l'accesso. Firefox è il più affidabile |
| L'accesso del browser non può essere letto | Chiudi del tutto il browser, o scegli Firefox o un file cookies.txt |
| Un download non riesce | Riprova. Poi, in **Impostazioni**, **Aggiornamenti**, fai clic su **Controlla ora** e riavvia l'app |
| Un video non si apre, o non ha l'audio | Il tuo lettore non conosce il suo formato. Aprilo con [VLC](https://www.videolan.org), o convertilo in MP4 nell'app. Per i prossimi video, attiva **Compatibile ovunque** nelle Impostazioni |
| I link di Spotify non funzionano | Controlla la chiave in **Impostazioni**, **Spotify** |
| Il pulsante dell'estensione non compare | Ricarica la pagina. Poi controlla che sia attivo, facendo clic sull'icona di MediaGrabber nel browser |
| L'estensione dice che l'app non risponde | Apri l'app, poi **Impostazioni**, **Estensione per il browser**, e fai di nuovo clic su **Installa** |
| Il telefono non apre la pagina | Collega i due dispositivi alla stessa rete Wi-Fi, e consenti MediaGrabber se il firewall di Windows lo chiede |

Se il problema continua, [segnalalo](#segnalare-un-problema).

## Privacy e sicurezza

MediaGrabber non raccoglie nulla: niente account, niente statistiche, niente pubblicità. Contatta solo questi servizi:

| Servizio | Perché | Quando |
|---|---|---|
| Il sito del video | Per scaricarlo | Quando incolli un link |
| YouTube | Per cercare, e trovare la musica di Spotify e Deezer | Quando cerchi o scarichi |
| GitHub | Per cercare gli aggiornamenti | A ogni apertura dell'app, si può disattivare |
| Spotify, Deezer | Per leggere i titoli di un album o di una playlist | Con i loro link |
| [LRCLIB](https://lrclib.net) | Per trovare i testi, con l'artista e il titolo | Con la musica, si può disattivare |
| [SponsorBlock](https://sponsor.ajay.app) | Per conoscere le parti sponsorizzate | Solo se lo attivi |

### Dove si trovano i tuoi dati

| Computer | Impostazioni, cronologia e registri |
|---|---|
| Windows | `%APPDATA%\MediaGrabber` |
| Mac | `~/Library/Application Support/MediaGrabber` |

La tua chiave Spotify è conservata in questa cartella e serve solo con Spotify. È cifrata su Windows, ma non su Mac.

## Domande

<details>
<summary>È davvero gratuita?</summary>

Sì. Non ci sono versioni a pagamento, pubblicità o richieste di donazioni nell'app.

</details>

<details>
<summary>È legale?</summary>

L'app è uno strumento. Conta ciò che scarichi: i tuoi video, contenuti liberi o contenuti che hai il permesso di salvare non sono un problema. Il diritto d'autore e le condizioni di ogni sito restano validi, e cambiano da un paese all'altro.

</details>

<details>
<summary>Perché il mio antivirus o Windows mostra un avviso?</summary>

Perché l'app non è firmata e finora l'hanno scaricata in pochi. Puoi leggere tutto il codice qui, creare l'app da te, o confrontare l'impronta del tuo file con quella della pagina della versione.

</details>

<details>
<summary>Esiste una versione per Android, iPhone o Linux?</summary>

Per Linux sì: è disponibile una [versione di prova (beta)](https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta). Per Android e iPhone no.

</details>

<details>
<summary>Posso cambiare lingua più tardi?</summary>

Sì. Fai clic sulle due lettere in basso a sinistra nella finestra, anche durante un download.

</details>

## Per gli sviluppatori

L'app è scritta in Python. La sua finestra mostra una pagina web locale, grazie a [pywebview](https://pywebview.flowrl.com), che parla con il motore.

```mermaid
flowchart LR
  E[Estensione per il browser] -->|link| M
  P[Interfaccia<br>HTML, CSS, JavaScript] <--> M[Motore<br>Python]
  M --> Y[yt-dlp e Deno]
  M --> S[spotDL]
  M --> F[FFmpeg]
```

### Avviare dal codice sorgente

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

Su Mac, usa `python3`, e avvia `download_mac.py` al posto dei tre script `download_`.

### Creare i programmi di installazione

| Comando | Risultato |
|---|---|
| `build.bat` | L'app per Windows, in `dist\MediaGrabber\` |
| `build_installer.bat` | Il programma di installazione per Windows, in `installer_output\` (richiede [Inno Setup](https://jrsoftware.org/isinfo.php)) |
| `bash build_mac.sh` | L'app per Mac e il suo file `.dmg`, su un Mac |
| `python build_extension.py` | I file dell'estensione |

### Test

`lancer_tests.bat` esegue più di 500 controlli: interfaccia, coda, lingue, conversione, aggiornamenti e veri download da YouTube. Usa cartelle temporanee, quindi le tue impostazioni e la tua cronologia non vengono toccate. Serve una connessione a internet.

La versione per Mac viene creata e provata sui Mac di GitHub, con `.github/workflows/mac.yml`.

### Organizzazione del progetto

```
mediagrabber.py             punto di ingresso
mediagrabber_app/           salvataggio, aggiornamenti, testi, condivisione
mediagrabber_app/langues/   traduzioni
mediagrabber_app/engine/    download, conversione, cronologia, impostazioni
mediagrabber_app/window/    la finestra (Windows e Mac)
mediagrabber_app/web/       l'interfaccia
extension/                  l'estensione per il browser
installateur/               testi dell'installer per le lingue che mancano a Inno Setup
tests/                      test automatici
```

### Aggiungere una lingua

1. Copia `mediagrabber_app/langues/es.py` e traduci i suoi testi.
2. Aggiungi la lingua a `LANGUAGES` e `_MORE` in `mediagrabber_app/i18n.py`, a `LOCALES` in `mediagrabber_app/web/js/base.js`, e a `LANGUAGES` in `gen_build_files.py`.
3. Traduci `extension/_locales/en/messages.json` in una nuova cartella.
4. Avvia `python tests/test_app.py`: segnala i testi mancanti.

## Segnalare un problema

Apri una [segnalazione](https://github.com/TGGSIO/MediaGrabber/issues) e indica:

- la tua versione di MediaGrabber e di Windows o macOS;
- che cosa hai fatto, e il link se non è privato;
- il rapporto di errore: **Impostazioni**, **Aiuto**, **Rapporto di errore**, **Copia**.

Leggi il rapporto prima di pubblicarlo: contiene l'attività recente dell'app, link compresi. Non pubblicare mai la tua chiave Spotify o un file cookies.txt.

Anche le correzioni alle traduzioni sono benvenute: nessun madrelingua le ha ancora rilette.

## Ringraziamenti

| Progetto | Ruolo | Licenza |
|---|---|---|
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Download | Unlicense |
| [FFmpeg](https://ffmpeg.org) | Conversione ed estratti | GPL |
| [spotDL](https://github.com/spotDL/spotify-downloader) | Link di Spotify | MIT |
| [Deno](https://deno.com) | Aiuta yt-dlp con YouTube | MIT |
| [pywebview](https://pywebview.flowrl.com) | La finestra | BSD |
| [LRCLIB](https://lrclib.net) | Testi | Servizio gratuito |
| [SponsorBlock](https://sponsor.ajay.app) | Parti sponsorizzate | CC BY-NC-SA 4.0 |
| [Inter](https://rsms.me/inter/) | Carattere | OFL |

## Licenza e note legali

MediaGrabber è distribuito con [licenza MIT](../LICENSE).

Scarica solo ciò che hai il diritto di scaricare. Rispetta il diritto d'autore e le condizioni d'uso di ogni sito. MediaGrabber non è collegato ai siti e ai marchi citati qui. I video mostrati nelle immagini sono esempi inventati.
