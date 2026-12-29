<p align="center"><img src="logo.png" width="120" alt=""></p>

<h1 align="center">MediaGrabber</h1>

<p align="center">Pobieraj filmy i muzykę z YouTube, Spotify, TikToka, Twitcha i ponad 1000 innych stron.<br>Darmowa aplikacja na Windows, Maca i Linuksa (beta). Bez reklam, bez konta.</p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/pl/button-windows.svg" height="46" alt="Pobierz na Windows"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/pl/button-mac.svg" height="46" alt="Pobierz na Maca"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta"><img src="images/pl/button-linux.svg" height="46" alt="Pobierz na Linuksa"></a>
</p>

<p align="center"><a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.0-rust-beta">Wersja w Ruście na Windows (beta)</a></p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="https://img.shields.io/github/v/release/TGGSIO/MediaGrabber?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=wersja" alt="wersja"></a>
  <a href="../LICENSE"><img src="https://img.shields.io/badge/_-MIT-0071e3?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=licencja" alt="licencja MIT"></a>
</p>

<p align="center"><a href="../README.md">English</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a> · <a href="README.de.md">Deutsch</a> · <a href="README.it.md">Italiano</a> · <a href="README.pt.md">Português</a> · <a href="README.nl.md">Nederlands</a> · <b>Polski</b> · <a href="README.tr.md">Türkçe</a> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <a href="README.ar.md">العربية</a>‎ · <a href="README.fa.md">فارسی</a>‎ · <a href="README.ur.md">اردو</a>‎ · <a href="README.hi.md">हिन्दी</a> · <a href="README.bn.md">বাংলা</a> · <a href="README.ta.md">தமிழ்</a> · <a href="README.zh.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.vi.md">Tiếng Việt</a> · <a href="README.th.md">ไทย</a> · <a href="README.id.md">Bahasa Indonesia</a> · <a href="README.tl.md">Filipino</a> · <a href="README.sw.md">Kiswahili</a></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/pl/demo-dark.webp">
    <img src="images/pl/demo-light.webp" width="820" alt="Wklejenie linku i pobranie filmu">
  </picture>
</p>

## Spis treści

- [O programie](#o-programie)
- [Funkcje](#funkcje)
- [Obsługiwane strony](#obsługiwane-strony)
- [Instalacja](#instalacja)
- [Poradnik](#poradnik)
- [Rozszerzenie przeglądarki](#rozszerzenie-przeglądarki)
- [Spotify i Deezer](#spotify-i-deezer)
- [Ustawienia](#ustawienia)
- [Formaty](#formaty)
- [Rozwiązywanie problemów](#rozwiązywanie-problemów)
- [Prywatność i bezpieczeństwo](#prywatność-i-bezpieczeństwo)
- [Pytania](#pytania)
- [Dla programistów](#dla-programistów)
- [Zgłaszanie problemu](#zgłaszanie-problemu)
- [Podziękowania](#podziękowania)
- [Licencja i informacje prawne](#licencja-i-informacje-prawne)

## O programie

MediaGrabber to program, który zapisuje filmy i muzykę na komputerze. Wklej link albo wpisz tytuł, wybierz format i kliknij Pobierz. Wszystko dzieje się w jednym oknie, bez wiersza poleceń i bez instalowania czegokolwiek więcej.

Opiera się na [yt-dlp](https://github.com/yt-dlp/yt-dlp), najważniejszym narzędziu do pobierania z sieci, i samo dba o jego aktualność. Dzięki temu działa z ponad 1000 stron.

- **Prosty**: link, przycisk, plik. Cała reszta jest opcjonalna.
- **Darmowy i otwarty**: bez reklam, bez konta, bez wersji płatnej. Cały kod jest tutaj.
- **Prywatny**: niczego nie zbiera. Historia i ustawienia zostają na twoim komputerze.
- **25 języków**: od polskiego i angielskiego po arabski, hindi, chiński i japoński. Pełna lista jest na górze tej strony.

### Nowości w wersji 2.7

- **Napisy** są teraz w filmie, a także w pliku obok.
- Możesz **posłuchać 10 sekund** przed pobraniem.
- **Miniatura** filmu jest widoczna w folderze.
- Aplikacja **ostrzega przed rozpoczęciem**, jeśli na dysku jest za mało miejsca.
- Komputer może się **wyłączyć**, gdy wszystko będzie gotowe.
- **Nowe opcje** w Ustawieniach: Działa wszędzie, Ta sama głośność wszystkich utworów, Zachowaj rozdziały, Popraw dane utworów, Nie usypiaj komputera oraz jasny lub ciemny motyw zgodny z komputerem.

Lista zmian w każdej wersji jest na [stronie wydań](https://github.com/TGGSIO/MediaGrabber/releases/latest).

## Funkcje

| Pobieranie | |
|---|---|
| Wideo | MP4, od 480p do najlepszej jakości filmu, maksymalnie 4K |
| Audio | MP3 (320 lub 192 kb/s), WAV lub M4A, z tytułem, wykonawcą i okładką |
| Wyszukiwanie | Wpisz tytuł i wybierz film z wyników YouTube |
| Playlisty i albumy | Wszystko naraz albo tylko zaznaczone utwory, w osobnym folderze |
| Fragmenty | Zachowaj jedną lub kilka części filmu, wybranych przeciąganiem, według rozdziału lub czasu |
| Transmisje na żywo | Nagrywaj i zatrzymaj, kiedy chcesz |
| Język dźwięku | Wybierz dubbing lub wersję oryginalną |
| Napisy | W wybranym języku, w filmie i w pliku obok |
| Teksty piosenek | Dodane do MP3 i zapisane w zsynchronizowanym pliku |
| Fragmenty sponsorowane | Wycięte z filmów z YouTube, jeśli chcesz |

| Porządek | |
|---|---|
| Kolejka | Zachowana po zamknięciu aplikacji, z pauzą, wznawianiem i ponawianiem |
| Historia | Wyszukiwanie, filtry, ponowne pobieranie, eksport |
| Konwersja | 11 typów plików, 9 formatów wyjściowych, cały folder naraz |
| Telefon | Wyślij plik na telefon za pomocą kodu QR |
| Rozszerzenie przeglądarki | Przycisk na filmach w Chrome, Edge i Brave |
| Wygląd | Jasny, ciemny lub automatyczny, trzy kolory |

## Obsługiwane strony

| Strona | Co działa |
|---|---|
| YouTube, YouTube Music | Filmy, Shorts, playlisty, albumy, transmisje, wyszukiwanie |
| Spotify | Utwory, albumy i playlisty, z darmowym kluczem ([instrukcja](#spotify)) |
| Deezer | Utwory, albumy i playlisty, bez konta |
| TikTok, Instagram, Facebook, X, Reddit | Publiczne filmy |
| Twitch | Transmisje na żywo, zapisy transmisji i klipy |
| Vimeo, Dailymotion, Bilibili | Filmy |
| Ponad 1000 innych | Zobacz [pełną listę](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) |

Muzyka ze Spotify i Deezera nie pochodzi z tych serwisów: każdy utwór jest wyszukiwany w YouTube Music i stamtąd pobierany.

Chronione serwisy, takie jak Netflix, Disney+ czy Prime Video, nie działają i nie będą działać. Strony często się zmieniają: gdy któraś przestanie działać, zwykle pomaga aktualizacja yt-dlp.

## Instalacja

| Komputer | Plik | Wymagania |
|---|---|---|
| Windows | `MediaGrabber_Setup_v2.7.1.exe` | Windows 10 lub 11 |
| Mac z układem Apple (M1 lub nowszy) | `MediaGrabber_v2.7.1_Mac_Apple.dmg` | macOS 13 lub nowszy |
| Mac z procesorem Intel | `MediaGrabber_v2.7.1_Mac_Intel.dmg` | macOS 12 lub nowszy |

Wszystkie pliki są na [stronie wydań](https://github.com/TGGSIO/MediaGrabber/releases/latest).

Linki Spotify nie działają na Macu z procesorem Intel.

### Windows

1. Pobierz plik i uruchom go.
2. Wybierz język: aplikacja użyje tego samego.
3. Postępuj zgodnie z krokami. Uprawnienia administratora nie są potrzebne.

> **"System Windows ochronił ten komputer"?** To normalne: instalator nie jest podpisany, bo certyfikat kosztuje co roku. Kliknij "Więcej informacji", a potem "Uruchom mimo to".

Aplikacja używa WebView2, darmowego składnika Microsoftu obecnego w Windows 11 i na większości komputerów z Windows 10. Jeśli go brakuje, aplikacja otworzy jego stronę pobierania.

### Mac

1. Sprawdź, jaki masz Mac: menu Apple, "Ten Mac".
2. Pobierz odpowiedni plik i otwórz go.
3. Przeciągnij MediaGrabber do folderu Aplikacje, a potem otwórz go stamtąd.
4. macOS zablokuje go za pierwszym razem, bo aplikacja nie jest podpisana przez Apple. Otwórz Ustawienia systemowe, "Prywatność i ochrona", przewiń w dół i kliknij "Otwórz mimo to".

Aplikacja uruchamia się po francusku. Aby to zmienić, kliknij **FR** w lewym dolnym rogu i wybierz język.

### Sprawdzanie pobranego pliku

Odcisk SHA-256 każdego pliku jest na stronie jego wydania. Aby porównać go ze swoim:

```powershell
Get-FileHash .\MediaGrabber_Setup_v2.7.1.exe
```

```bash
shasum -a 256 MediaGrabber_v2.7.1_Mac_Apple.dmg
```

### Aktualizacja

Aplikacja szuka nowej wersji przy każdym otwarciu. Po kliknięciu **Później** nie przypomina o tej wersji przez tydzień. W Windows kliknij **Zainstaluj**: aplikacja zamknie się, zaktualizuje i otworzy ponownie. Na Macu otworzy stronę pobierania. Ustawienia i historia zostają zachowane.

yt-dlp, silnik pobierania, aktualizuje się sam w tle.

### Odinstalowanie

- **Windows**: Ustawienia, "Aplikacje", "Zainstalowane aplikacje", MediaGrabber, "Odinstaluj".
- **Mac**: przeciągnij MediaGrabber z folderu Aplikacje do Kosza.

Pobrane pliki zostają na miejscu. Ustawienia i historia też: aby je usunąć, skasuj folder podany w sekcji [Gdzie co jest zapisane](#gdzie-co-jest-zapisane).

## Poradnik

### Pobieranie filmu lub muzyki

1. Skopiuj link do filmu w przeglądarce.
2. W zakładce **Pobieranie** kliknij **Wklej**. Aplikacja pokaże tytuł, długość i dostępne jakości.
3. Wybierz wideo lub audio, a potem jakość. Aplikacja zapamięta wybór.
4. Sprawdź folder w wierszu **Zapisz w**. Domyślnie to folder Pobrane.
5. Kliknij **Pobierz**. Po zakończeniu **Otwórz folder** zaprowadzi cię do pliku.

Jeśli ten link był już pobrany, aplikacja o tym powie i pokaże folder.

### Wyszukiwanie bez linku

Wpisz tytuł tam, gdzie wkleja się link, i naciśnij Enter. Kliknij wynik, aby wybrać format.

<p align="center"><img src="images/pl/search.webp" width="760" alt="Wyniki wyszukiwania tytułu"></p>

### Playlisty i albumy

Wklej link do playlisty. Domyślnie pobierane jest wszystko, do folderu o nazwie playlisty. Przy playliście z YouTube kliknij **Wybierz**, aby zaznaczyć tylko wybrane utwory.

Jeśli później pobierzesz tę samą playlistę, dodane zostaną tylko nowe utwory.

<p align="center"><img src="images/pl/playlist.webp" width="760" alt="Wybieranie utworów z playlisty"></p>

### Tylko fragment

1. Włącz **Zachowaj tylko fragment**.
2. Wpisz początek i koniec, na przykład `80`, `1:20` lub `1:02:03`. Możesz też kliknąć **Obrazy** i przeciągać po obrazach z filmu. Jeśli film ma rozdziały, możesz wybrać jeden z nich.
3. Aby dodać drugi fragment, kliknij **Dodaj kolejny fragment**. Każdy fragment to osobny plik.

<p align="center"><img src="images/pl/clip.webp" width="760" alt="Wybieranie fragmentu przez przeciąganie po obrazach z filmu"></p>

### Kolejka, pauza i wznawianie

Kliknij **Dodaj do kolejki**, aby przygotować kilka pobrań, a potem **Pobierz wszystko**. Przycisk **Importuj listę linków** dodaje plik tekstowy z jednym linkiem w wierszu.

Pauza zatrzymuje pobieranie bez utraty tego, co już dotarło. Kolejka zostaje po zamknięciu aplikacji, więc możesz dokończyć następnego dnia. **Ponów nieudane** uruchamia ponownie wszystko, co się nie udało.

Fragmentów i transmisji na żywo nie można wstrzymać.

Podczas pobierania możesz włączyć **Wyłącz komputer po zakończeniu**. Masz potem minutę, żeby zmienić zdanie. Aplikacja nigdy nie zapamiętuje tego wyboru.

<p align="center"><img src="images/pl/queue.webp" width="760" alt="Kolejka pobierania w trybie ciemnym"></p>

### Transmisje na żywo i język dźwięku

- **Transmisja na żywo**: wklej link i kliknij **Nagraj transmisję**. Kliknij **Zatrzymaj i zachowaj**, kiedy chcesz: film zostanie zachowany.
- **Język dźwięku**: gdy film ma ich kilka, pojawia się wiersz **Język dźwięku**. Domyślnie wybrana jest wersja oryginalna.

### Konwertowanie plików

W zakładce **Konwersja** upuść pliki lub cały folder, wybierz format i kliknij **Konwertuj**. Oryginalne pliki nie są zmieniane.

Jeśli w folderze docelowym jest już plik o takiej samej nazwie, zostaje zachowany: nowy dostaje numer, na przykład „tytuł (2)”. Twoje pliki nigdy nie są nadpisywane.

<p align="center"><img src="images/pl/convert.webp" width="760" alt="Zakładka Konwersja z czterema plikami"></p>

### Historia

**Historia** przechowuje listę pobrań. Możesz szukać, filtrować według typu lub strony, otworzyć folder, pobrać ponownie albo wyeksportować wszystko do pliku CSV dla Excela. Wyczyszczenie historii nie usuwa plików.

<p align="center"><img src="images/pl/history.webp" width="760" alt="Zakładka Historia"></p>

### Wysyłanie na telefon

Po pobraniu kliknij **Wyślij na telefon** i zeskanuj kod telefonem. Oba urządzenia muszą być w tej samej sieci Wi-Fi. Dostępne są tylko właśnie pobrane pliki, pod trudnym do odgadnięcia adresem, dopóki nie klikniesz **Zakończ udostępnianie**.

<p align="center"><img src="images/pl/phone.webp" width="760" alt="Kod QR wyświetlany po pobraniu"></p>

### Skróty

| Działanie | Jak |
|---|---|
| Szukaj lub potwierdź | Enter |
| Wyczyść link, zamknij menu | Esc |
| Przesuń początek lub koniec fragmentu o 1 sekundę | Strzałki w górę i w dół lub kółko myszy |
| Przesuń o 10 sekund | Shift ze strzałkami |
| Dodaj linki | Upuść link lub plik tekstowy na okno |
| Konwertowanie plików | Upuść filmy, muzykę lub folder na okno |

## Rozszerzenie przeglądarki

Rozszerzenie to mały przycisk dodany do przeglądarki. Jest dołączone do aplikacji od wersji 2.6.

Przycisk pojawia się po najechaniu myszą na film w YouTube, Twitch, TikTok, X, Instagram, Facebook, Reddit, Vimeo, Dailymotion lub Bilibili. Jedno kliknięcie wysyła film do MediaGrabber, który sam się otworzy, jeśli jest zamknięty.

<p align="center"><img src="images/pl/extension.webp" width="760" alt="Przycisk rozszerzenia na filmie"></p>

**Aby je zainstalować** w Chrome, Edge lub Brave:

1. W aplikacji otwórz **Ustawienia**, **Rozszerzenie przeglądarki** i kliknij **Zainstaluj**. Otworzy się okno z folderem "Extension MediaGrabber".
2. W przeglądarce wpisz `chrome://extensions` w pasku adresu.
3. Włącz na tej stronie "Tryb dewelopera".
4. Przeciągnij folder na stronę.
5. Otwórz film, na przykład w YouTube, i najedź na niego myszą: przycisk pojawi się w lewym górnym rogu.

<p align="center"><img src="images/pl/extension-install.webp" width="760" alt="Instalacja rozszerzenia: przycisk w Ustawieniach, a potem folder przeciągnięty na stronę przeglądarki"></p>

**Dwa inne sposoby:**

- Kliknij prawym przyciskiem link lub stronę, a potem **Pobierz przez MediaGrabber**.
- Kliknij ikonę MediaGrabber na pasku przeglądarki: **Otwórz w MediaGrabber** pozwala wybrać format, **Pobierz od razu** używa ostatniego. Można tam też ukryć przycisk na filmach.

Rozszerzenie przekazuje link tylko aplikacji na twoim komputerze. Niczego nie wysyła przez internet.

## Spotify i Deezer

### Spotify

Spotify wymaga darmowego klucza. Tworzy się go raz, w 2 minuty:

1. Otwórz [stronę Spotify dla deweloperów](https://developer.spotify.com/dashboard) i zaloguj się.
2. Kliknij "Create app" i podaj nazwę, na przykład MediaGrabber.
3. W polu "Redirect URI" wpisz `http://localhost:8888/callback`
4. Skopiuj Client ID i Client Secret do **Ustawienia**, **Spotify**.

Potem wklej link do utworu, albumu lub playlisty. Muzyka przychodzi jako MP3, z okładką. Na Macu linki Spotify wymagają układu Apple.

### Deezer

Nie trzeba niczego ustawiać: wklej link do utworu, albumu lub playlisty. Jeśli niektórych utworów nie da się znaleźć, aplikacja wypisze je w pliku tekstowym w tym samym folderze.

## Ustawienia

<p align="center"><img src="images/pl/settings.webp" width="760" alt="Zakładka Ustawienia"></p>

| Ustawienie | Co robi | Na początku |
|---|---|---|
| **Motyw**, **Kolor** | Jasny, ciemny lub taki jak w komputerze; niebieski, zielony lub granatowy | Ciemny, niebieski |
| **Język** | Język aplikacji | Ten z instalatora |
| **Maksymalna prędkość** | Ogranicza pobieranie, od 1 do 20 MB/s | Bez limitu |
| **Playlisty: pobieraj tylko nowości** | Pomija utwory, które już masz | Włączone |
| **Proponuj skopiowane linki** | Proponuje pobranie linku zaraz po skopiowaniu | Włączone (Mac: wyłączone) |
| **Nie usypiaj komputera** | Komputer nie zasypia podczas pobierania. Ekran może się wyłączyć | Wyłączone |
| **Działa wszędzie** | Dla iPhone'ów, telewizorów i starszych urządzeń. Najczęściej najwyżej 1080p | Wyłączone |
| **Napisy** | Tylko oficjalne lub także automatyczne | Brak |
| **Język napisów** | 25 języków. Widoczne, gdy napisy są włączone | Język aplikacji |
| **Zachowaj rozdziały** | Aby przechodzić między częściami filmu, jeśli ma rozdziały | Wyłączone |
| **Wycinaj fragmenty sponsorowane** | Usuwa fragmenty sponsorowane zgłoszone w SponsorBlock | Wyłączone |
| **Dodawaj tekst do muzyki** | Szuka tekstu każdej piosenki | Włączone |
| **Ta sama głośność wszystkich utworów** | Zbyt głośne utwory są ściszane, a zbyt ciche pogłaśniane | Wyłączone |
| **Popraw dane utworów** | Na koniec przycisk pozwala zmienić tytuł, wykonawcę i okładkę | Wyłączone |
| **Używaj logowania z przeglądarki** | Używa twojego logowania przy filmach, które tego wymagają | Brak |
| **Utwory pobierane jednocześnie** | Utwory z Deezera pobierane jednocześnie, od 1 do 10 | 3 |
| **Sprawdzaj automatycznie** | Szuka nowych wersji aplikacji i yt-dlp | Włączone |

## Formaty

| Pobieranie | Warto wiedzieć |
|---|---|
| MP4, najlepsza jakość | Najwyższa jakość filmu, do 4K. Plik może być duży |
| MP4 1440p, 1080p, 720p, 480p | Jeśli ta jakość nie istnieje, aplikacja weźmie najbliższą niższą i o tym powie |
| MP3 320 lub 192 kb/s | Działa wszędzie |
| M4A | Lżejszy niż MP3 przy tej samej jakości |
| WAV | Duży plik, do montażu. Nie poprawia oryginalnego dźwięku |

| Konwersja | Formaty |
|---|---|
| Z | MP4, MKV, WEBM, AVI, MOV, MP3, M4A, WAV, FLAC, OGG, OPUS |
| Na | MP3, MP4, WAV, M4A, AVI, MKV, WEBM, OGG, FLAC |

## Rozwiązywanie problemów

| Problem | Rozwiązanie |
|---|---|
| YouTube prosi o zalogowanie albo bierze cię za bota | W **Ustawienia**, **YouTube** włącz **Używaj logowania z przeglądarki** i wybierz przeglądarkę, w której jesteś na swoim koncie. Firefox jest najpewniejszy |
| Nie można odczytać logowania z przeglądarki | Zamknij całkowicie przeglądarkę albo wybierz Firefoksa lub plik cookies.txt |
| Pobieranie się nie udaje | Spróbuj ponownie. Potem w **Ustawienia**, **Aktualizacje** kliknij **Sprawdź teraz** i uruchom aplikację ponownie |
| Film się nie odtwarza lub nie ma dźwięku | Odtwarzacz nie zna tego formatu. Otwórz film w [VLC](https://www.videolan.org) albo przekonwertuj go w aplikacji na MP4. Przy następnych filmach włącz **Działa wszędzie** w Ustawieniach |
| Linki Spotify nie działają | Sprawdź klucz w **Ustawienia**, **Spotify** |
| Przycisk rozszerzenia się nie pojawia | Odśwież stronę. Potem sprawdź, czy jest włączony, klikając ikonę MediaGrabber w przeglądarce |
| Rozszerzenie informuje, że aplikacja nie odpowiada | Otwórz aplikację, potem **Ustawienia**, **Rozszerzenie przeglądarki** i kliknij ponownie **Zainstaluj** |
| Telefon nie może otworzyć strony | Podłącz oba urządzenia do tej samej sieci Wi-Fi i zezwól na MediaGrabber, jeśli Zapora systemu Windows o to zapyta |

Jeśli problem pozostaje, [zgłoś go](#zgłaszanie-problemu).

## Prywatność i bezpieczeństwo

MediaGrabber niczego nie zbiera: bez konta, bez statystyk, bez reklam. Łączy się tylko z tymi usługami:

| Usługa | Po co | Kiedy |
|---|---|---|
| Strona z filmem | Aby go pobrać | Gdy wklejasz link |
| YouTube | Aby szukać i znaleźć muzykę ze Spotify i Deezera | Gdy szukasz lub pobierasz |
| GitHub | Aby szukać aktualizacji | Przy każdym otwarciu aplikacji, można wyłączyć |
| Spotify, Deezer | Aby odczytać tytuły albumu lub playlisty | Przy ich linkach |
| [LRCLIB](https://lrclib.net) | Aby znaleźć teksty piosenek po wykonawcy i tytule | Przy muzyce, można wyłączyć |
| [SponsorBlock](https://sponsor.ajay.app) | Aby poznać fragmenty sponsorowane | Tylko po włączeniu |

### Gdzie co jest zapisane

| Komputer | Ustawienia, historia i dzienniki |
|---|---|
| Windows | `%APPDATA%\MediaGrabber` |
| Mac | `~/Library/Application Support/MediaGrabber` |

Klucz Spotify jest przechowywany w tym folderze i używany tylko do Spotify. W Windows jest zaszyfrowany, na Macu nie.

## Pytania

<details>
<summary>Czy to naprawdę darmowe?</summary>

Tak. Nie ma wersji płatnej, reklam ani próśb o datki w aplikacji.

</details>

<details>
<summary>Czy to legalne?</summary>

Aplikacja to narzędzie. Liczy się to, co pobierasz: własne filmy, wolne treści lub takie, które wolno ci zapisać, są w porządku. Prawo autorskie i regulamin każdej strony nadal obowiązują i różnią się w zależności od kraju.

</details>

<details>
<summary>Dlaczego antywirus lub Windows pokazuje ostrzeżenie?</summary>

Bo aplikacja nie jest podpisana i na razie pobrało ją niewiele osób. Możesz przeczytać tu cały kod, zbudować aplikację samodzielnie albo porównać odcisk pliku z tym na stronie wydania.

</details>

<details>
<summary>Czy jest wersja na Androida, iPhone'a lub Linuksa?</summary>

Na Linuksa tak: dostępna jest [wersja testowa (beta)](https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta). Na Androida i iPhone'a nie.

</details>

<details>
<summary>Czy można używać kilku języków albo zmienić język później?</summary>

Tak. Kliknij dwie litery w lewym dolnym rogu okna, nawet podczas pobierania.

</details>

## Dla programistów

Aplikacja jest napisana w Pythonie. Jej okno wyświetla lokalną stronę internetową przez [pywebview](https://pywebview.flowrl.com), która rozmawia z silnikiem.

```mermaid
flowchart LR
  E[Rozszerzenie przeglądarki] -->|link| M
  P[Interfejs<br>HTML, CSS, JavaScript] <--> M[Silnik<br>Python]
  M --> Y[yt-dlp i Deno]
  M --> S[spotDL]
  M --> F[FFmpeg]
```

### Uruchamianie ze źródeł

Potrzebujesz Windows 10 lub 11 oraz Pythona 3.10 lub nowszego.

```
git clone https://github.com/TGGSIO/MediaGrabber.git
cd MediaGrabber
python -m pip install -r requirements.txt
python download_ffmpeg.py
python download_spotdl.py
python download_deno.py
python mediagrabber.py
```

Na Macu użyj `python3` i uruchom `download_mac.py` zamiast trzech skryptów `download_`.

### Budowanie instalatorów

| Polecenie | Wynik |
|---|---|
| `build.bat` | Aplikacja dla Windows, w `dist\MediaGrabber\` |
| `build_installer.bat` | Instalator dla Windows, w `installer_output\` (wymaga [Inno Setup](https://jrsoftware.org/isinfo.php)) |
| `bash build_mac.sh` | Aplikacja dla Maca i jej plik `.dmg`, na Macu |
| `python build_extension.py` | Pliki rozszerzenia |

### Testy

`lancer_tests.bat` wykonuje ponad 500 sprawdzeń: interfejs, kolejka, języki, konwersja, aktualizacje i prawdziwe pobieranie z YouTube. Używa folderów tymczasowych, więc twoje ustawienia i historia pozostają nietknięte. Wymaga połączenia z internetem.

Wersja na Maca jest budowana i testowana na Macach GitHuba przez `.github/workflows/mac.yml`.

### Układ projektu

```
mediagrabber.py             punkt startowy
mediagrabber_app/           zapis, aktualizacje, teksty piosenek, udostępnianie
mediagrabber_app/langues/   tłumaczenia
mediagrabber_app/engine/    pobieranie, konwersja, historia, ustawienia
mediagrabber_app/window/    okno (Windows i Mac)
mediagrabber_app/web/       interfejs
extension/                  rozszerzenie przeglądarki
installateur/               teksty instalatora dla języków, których nie ma w Inno Setup
tests/                      testy automatyczne
```

### Dodawanie języka

1. Skopiuj `mediagrabber_app/langues/es.py` i przetłumacz teksty.
2. Dodaj język do `LANGUAGES` i `_MORE` w `mediagrabber_app/i18n.py`, do `LOCALES` w `mediagrabber_app/web/js/base.js` oraz do `LANGUAGES` w `gen_build_files.py`.
3. Przetłumacz `extension/_locales/en/messages.json` w nowym folderze.
4. Uruchom `python tests/test_app.py`: wskaże brakujące teksty.

## Zgłaszanie problemu

Otwórz [zgłoszenie](https://github.com/TGGSIO/MediaGrabber/issues) i podaj:

- wersję MediaGrabber oraz Windows lub macOS;
- co się robiło, i link, jeśli nie jest prywatny;
- raport błędu: **Ustawienia**, **Pomoc**, **Raport o błędzie**, **Kopiuj**.

Przeczytaj raport przed opublikowaniem: zawiera ostatnią aktywność aplikacji, w tym linki. Nigdy nie publikuj klucza Spotify ani pliku cookies.txt.

Poprawki tłumaczeń też są mile widziane: nie sprawdzili ich jeszcze rodzimi użytkownicy języka.

## Podziękowania

| Projekt | Rola | Licencja |
|---|---|---|
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Pobieranie | Unlicense |
| [FFmpeg](https://ffmpeg.org) | Konwersja i fragmenty | GPL |
| [spotDL](https://github.com/spotDL/spotify-downloader) | Linki Spotify | MIT |
| [Deno](https://deno.com) | Pomaga yt-dlp z YouTube | MIT |
| [pywebview](https://pywebview.flowrl.com) | Okno | BSD |
| [LRCLIB](https://lrclib.net) | Teksty piosenek | Darmowa usługa |
| [SponsorBlock](https://sponsor.ajay.app) | Fragmenty sponsorowane | CC BY-NC-SA 4.0 |
| [Inter](https://rsms.me/inter/) | Czcionka | OFL |

## Licencja i informacje prawne

MediaGrabber jest udostępniany na [licencji MIT](../LICENSE).

Pobieraj tylko treści, do których masz prawo. Szanuj prawo autorskie i regulamin każdej strony. MediaGrabber nie jest powiązany z wymienionymi tu stronami i markami. Filmy na obrazach to wymyślone przykłady.
