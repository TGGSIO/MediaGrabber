<p align="center"><img src="logo.png" width="120" alt=""></p>

<h1 align="center">MediaGrabber</h1>

<p align="center">YouTube, Spotify, TikTok, Twitch ve 1000'den fazla başka siteden video ve müzik indirin.<br>Windows, Mac ve Linux (beta) için ücretsiz uygulama. Reklam yok, hesap yok.</p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/tr/button-windows.svg" height="46" alt="Windows için indir"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/tr/button-mac.svg" height="46" alt="Mac için indir"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta"><img src="images/tr/button-linux.svg" height="46" alt="Linux için indir"></a>
</p>

<p align="center"><a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.0-rust-beta">Windows için Rust sürümü (beta)</a></p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="https://img.shields.io/github/v/release/TGGSIO/MediaGrabber?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=s%C3%BCr%C3%BCm" alt="sürüm"></a>
  <a href="../LICENSE"><img src="https://img.shields.io/badge/_-MIT-0071e3?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=lisans" alt="lisans MIT"></a>
</p>

<p align="center"><a href="../README.md">English</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a> · <a href="README.de.md">Deutsch</a> · <a href="README.it.md">Italiano</a> · <a href="README.pt.md">Português</a> · <a href="README.nl.md">Nederlands</a> · <a href="README.pl.md">Polski</a> · <b>Türkçe</b> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <a href="README.ar.md">العربية</a>‎ · <a href="README.fa.md">فارسی</a>‎ · <a href="README.ur.md">اردو</a>‎ · <a href="README.hi.md">हिन्दी</a> · <a href="README.bn.md">বাংলা</a> · <a href="README.ta.md">தமிழ்</a> · <a href="README.zh.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.vi.md">Tiếng Việt</a> · <a href="README.th.md">ไทย</a> · <a href="README.id.md">Bahasa Indonesia</a> · <a href="README.tl.md">Filipino</a> · <a href="README.sw.md">Kiswahili</a></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/tr/demo-dark.webp">
    <img src="images/tr/demo-light.webp" width="820" alt="Bağlantıyı yapıştırıp videoyu indirme">
  </picture>
</p>

## İçindekiler

- [Genel bakış](#genel-bakış)
- [Özellikler](#özellikler)
- [Desteklenen siteler](#desteklenen-siteler)
- [Kurulum](#kurulum)
- [Kullanım kılavuzu](#kullanım-kılavuzu)
- [Tarayıcı uzantısı](#tarayıcı-uzantısı)
- [Spotify ve Deezer](#spotify-ve-deezer)
- [Ayarlar](#ayarlar)
- [Biçimler](#biçimler)
- [Sorun giderme](#sorun-giderme)
- [Gizlilik ve güvenlik](#gizlilik-ve-güvenlik)
- [Sorular](#sorular)
- [Geliştiriciler için](#geliştiriciler-için)
- [Sorun bildirme](#sorun-bildirme)
- [Teşekkürler](#teşekkürler)
- [Lisans ve yasal bilgi](#lisans-ve-yasal-bilgi)

## Genel bakış

MediaGrabber, videoları ve müzikleri bilgisayarınıza kaydeden bir masaüstü uygulamasıdır. Bir bağlantı yapıştırın veya bir başlık yazın, biçimi seçin ve İndir'e tıklayın. Her şey tek bir pencerede olur; komut satırı yoktur, başka bir şey kurmanız gerekmez.

İnternetten indirmenin başvuru aracı olan [yt-dlp](https://github.com/yt-dlp/yt-dlp) ile çalışır ve onu kendiliğinden güncel tutar. 1.000'den fazla siteyle çalışması bu sayededir.

- **Basit**: bir bağlantı, bir düğme, bir dosya. Gerisi isteğe bağlıdır.
- **Ücretsiz ve açık**: reklam yok, hesap yok, ücretli sürüm yok. Kodun tamamı burada.
- **Gizli**: hiçbir şey toplanmaz. Geçmişiniz ve ayarlarınız bilgisayarınızda kalır.
- **25 dil**: Türkçe ve İngilizceden Arapça, Hintçe, Çince ve Japoncaya. Tam liste bu sayfanın başındadır.

### Sürüm 2.7'daki yenilikler

- **Altyazılar** artık yandaki dosyanın yanı sıra videonun içinde de var.
- İndirmeden önce **10 saniye dinleyebilirsin**.
- Videonun **küçük resmi** klasöründe görünür.
- Diskte yeterli yer yoksa uygulama **başlamadan önce uyarır**.
- Her şey bitince bilgisayarın **kapanabilir**.
- Ayarlar'da **yeni seçenekler**: Her yerde oynar, Tüm şarkılar için aynı ses düzeyi, Bölümleri koru, Şarkı bilgilerini düzelt, Uyku modunu engelle ve bilgisayarını izleyen açık veya koyu tema.

Her sürümdeki değişikliklerin listesi [sürümler sayfasında](https://github.com/TGGSIO/MediaGrabber/releases/latest).

## Özellikler

| İndirme | |
|---|---|
| Video | MP4, 480p'den videonun en iyi kalitesine kadar, en fazla 4K |
| Ses | MP3 (320 veya 192 kbps), WAV veya M4A; başlık, sanatçı ve kapakla birlikte |
| Arama | Bir başlık yazın ve videoyu YouTube sonuçlarından seçin |
| Oynatma listeleri ve albümler | Hepsi birden ya da yalnızca işaretledikleriniz, kendi klasöründe |
| Kesitler | Videonun bir veya birkaç bölümünü saklayın; sürükleyerek, bölüme veya süreye göre seçin |
| Canlı yayınlar | Kaydedin ve istediğiniz zaman durdurun |
| Ses dili | Dublajlı veya özgün sürümü seçin |
| Altyazılar | Seçtiğin dilde, videonun içinde ve yanındaki bir dosyada |
| Şarkı sözleri | MP3'e eklenir ve eşzamanlı bir dosyaya kaydedilir |
| Sponsorlu bölümler | İsterseniz YouTube videolarından çıkarılır |

| Düzen | |
|---|---|
| Sıra | Uygulamayı kapatınca korunur; duraklatma, sürdürme ve yeniden deneme vardır |
| Geçmiş | Arama, filtreler, yeniden indirme, dışa aktarma |
| Dönüştürme | 11 dosya türü, 9 çıktı biçimi, tek seferde bütün bir klasör |
| Telefon | Dosyayı QR koduyla telefonunuza gönderin |
| Tarayıcı uzantısı | Chrome, Edge ve Brave'de videoların üzerinde bir düğme |
| Görünüm | Açık, koyu veya otomatik, üç renk |

## Desteklenen siteler

| Site | Çalışanlar |
|---|---|
| YouTube, YouTube Music | Videolar, Shorts, oynatma listeleri, albümler, canlı yayınlar, arama |
| Spotify | Parçalar, albümler ve oynatma listeleri, ücretsiz bir anahtarla ([nasıl yapılır](#spotify)) |
| Deezer | Parçalar, albümler ve oynatma listeleri, hesap gerekmez |
| TikTok, Instagram, Facebook, X, Reddit | Herkese açık videolar |
| Twitch | Canlı yayınlar, geçmiş yayınlar ve klipler |
| Vimeo, Dailymotion, Bilibili | Videolar |
| 1.000'den fazla diğer site | [Tam listeye](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) bakın |

Spotify ve Deezer müzikleri bu hizmetlerden alınmaz: her parça YouTube Music'te bulunur ve oradan indirilir.

Netflix, Disney+ veya Prime Video gibi korumalı hizmetler çalışmaz, çalışmayacak da. Siteler de sık değişir: biri çalışmaz olursa genellikle yt-dlp güncellemesi sorunu çözer.

## Kurulum

| Bilgisayar | Dosya | Gerekenler |
|---|---|---|
| Windows | `MediaGrabber_Setup_v2.7.1.exe` | Windows 10 veya 11 |
| Apple çipli Mac (M1 veya sonrası) | `MediaGrabber_v2.7.1_Mac_Apple.dmg` | macOS 13 veya sonrası |
| Intel işlemcili Mac | `MediaGrabber_v2.7.1_Mac_Intel.dmg` | macOS 12 veya sonrası |

Bütün dosyalar [sürümler sayfasında](https://github.com/TGGSIO/MediaGrabber/releases/latest).

Spotify bağlantıları Intel işlemcili Mac'lerde çalışmaz.

### Windows

1. Dosyayı indirip çalıştırın.
2. Dilinizi seçin: uygulama aynı dili kullanır.
3. Adımları izleyin. Yönetici izni gerekmez.

> **"Windows bilgisayarınızı korudu" mu?** Bu normaldir: sertifika her yıl para tuttuğu için kurulum dosyası imzalı değildir. "Ek bilgi"ye, ardından "Yine de çalıştır"a tıklayın.

Uygulama, Windows 11'de ve çoğu Windows 10 bilgisayarda zaten bulunan ücretsiz Microsoft bileşeni WebView2'yi kullanır. Yoksa uygulama indirme sayfasını açar.

### Mac

1. Hangi Mac'e sahip olduğunuza bakın: Apple menüsü, "Bu Mac Hakkında".
2. Uygun dosyayı indirip açın.
3. MediaGrabber'ı Uygulamalar'a sürükleyin, ardından oradan açın.
4. Uygulama Apple tarafından imzalanmadığı için macOS ilk seferde engeller. Sistem Ayarları'nı, "Gizlilik ve Güvenlik"i açın, aşağı kaydırın ve "Yine de Aç"a tıklayın.

Uygulama Fransızca başlar. Değiştirmek için sol alttaki **FR** düğmesine tıklayıp dilinizi seçin.

### İndirdiğiniz dosyayı doğrulama

Her dosyanın SHA-256 parmak izi sürüm sayfasındadır. Sizinkiyle karşılaştırmak için:

```powershell
Get-FileHash .\MediaGrabber_Setup_v2.7.1.exe
```

```bash
shasum -a 256 MediaGrabber_v2.7.1_Mac_Apple.dmg
```

### Güncelleme

Uygulama her açılışta yeni sürüm arar. **Daha sonra** düğmesine tıklarsanız o sürümü bir hafta boyunca yeniden bildirmez. Windows'ta **Yükle** düğmesine tıklayın: kapanır, güncellenir ve yeniden açılır. Mac'te indirme sayfası açılır. Ayarlarınız ve geçmişiniz korunur.

İndirme motoru yt-dlp arka planda kendiliğinden güncellenir.

### Kaldırma

- **Windows**: Ayarlar, "Uygulamalar", "Yüklü uygulamalar", MediaGrabber, "Kaldır".
- **Mac**: MediaGrabber'ı Uygulamalar'dan Çöp Sepeti'ne sürükleyin.

İndirdiğiniz dosyalar yerinde kalır. Ayarlarınız ve geçmişiniz de kalır: silmek için [Kayıt yerleri](#kayıt-yerleri) bölümündeki klasörü silin.

## Kullanım kılavuzu

### Video veya müzik indirme

1. Tarayıcınızda videonun bağlantısını kopyalayın.
2. **İndir** sekmesinde **Yapıştır** düğmesine tıklayın. Uygulama başlığı, süreyi ve mevcut kaliteleri gösterir.
3. Video veya sesi, ardından kaliteyi seçin. Uygulama seçiminizi hatırlar.
4. **Kayıt yeri** satırındaki klasörü kontrol edin. Varsayılan olarak İndirilenler klasörünüzdür.
5. **İndir** düğmesine tıklayın. Bitince **Klasörü aç** sizi dosyaya götürür.

Bu bağlantıyı daha önce indirdiyseniz uygulama bunu söyler ve klasörü gösterir.

### Bağlantısız arama

Bağlantı yapıştırdığınız yere bir başlık yazıp Enter'a basın. Biçimini seçmek için bir sonuca tıklayın.

<p align="center"><img src="images/tr/search.webp" width="760" alt="Bir başlığın arama sonuçları"></p>

### Oynatma listeleri ve albümler

Oynatma listesinin bağlantısını yapıştırın. Varsayılan olarak her şey, listenin adını taşıyan bir klasöre indirilir. YouTube listelerinde yalnızca istediğiniz parçaları işaretlemek için **Seç** düğmesine tıklayın.

Aynı listeyi daha sonra yeniden indirirseniz yalnızca yeni parçalar eklenir.

<p align="center"><img src="images/tr/playlist.webp" width="760" alt="Oynatma listesinden parça seçme"></p>

### Yalnızca bir kesit saklama

1. **Yalnızca bir bölümü tut** seçeneğini açın.
2. Başlangıcı ve bitişi yazın, örneğin `80`, `1:20` veya `1:02:03`. Ya da **Görüntüler** düğmesine tıklayıp videonun görüntüleri üzerinde sürükleyin. Videoda bölümler varsa birini de seçebilirsiniz.
3. İkinci bir kesit için **Bir bölüm daha ekle** düğmesine tıklayın. Her kesit ayrı bir dosya olur.

<p align="center"><img src="images/tr/clip.webp" width="760" alt="Videonun görüntüleri üzerinde sürükleyerek kesit seçme"></p>

### Sıra, duraklatma ve sürdürme

Birkaç indirme hazırlamak için **Sıraya ekle**, ardından **Tümünü indir** düğmesine tıklayın. Her satırında bir bağlantı olan bir metin dosyası eklemek için **Bağlantı listesini içe aktar** düğmesini de kullanabilirsiniz.

Duraklatma düğmesi, gelen kısmı kaybetmeden indirmeyi durdurur. Uygulamayı kapattığınızda sıra korunur, ertesi gün devam edebilirsiniz. **Başarısızları yeniden dene** başarısız olan her şeyi yeniden başlatır.

Kesitler ve canlı yayınlar duraklatılamaz.

İndirme sırasında **Bitince bilgisayarı kapat** seçeneğini açabilirsin. Sonra fikrini değiştirmek için bir dakikan olur. Uygulama bu seçimi asla hatırlamaz.

<p align="center"><img src="images/tr/queue.webp" width="760" alt="Koyu modda indirme sırası"></p>

### Canlı yayınlar ve ses dili

- **Canlı yayın**: bağlantısını yapıştırın ve **Canlı yayını kaydet** düğmesine tıklayın. İstediğiniz zaman **Durdur ve sakla** düğmesine tıklayın: video saklanır.
- **Ses dili**: videoda birden fazla dil varsa bir **Ses dili** satırı görünür. Varsayılan olarak özgün sürüm seçilidir.

### Dosya dönüştürme

**Dönüştür** sekmesine dosyaları veya bütün bir klasörü bırakın, biçimi seçin ve **Dönüştür** düğmesine tıklayın. Özgün dosyalarınız değişmez.

Hedef klasörde aynı adda bir dosya varsa korunur: yeni dosya bir numara alır, örneğin “başlık (2)”. Dosyalarının üzerine asla yazılmaz.

<p align="center"><img src="images/tr/convert.webp" width="760" alt="Dört dosyayla Dönüştür sekmesi"></p>

### Geçmiş

**Geçmiş** indirmelerinizin listesini tutar. Arama yapabilir, türe veya siteye göre süzebilir, klasörü açabilir, yeniden indirebilir ya da her şeyi Excel'de açılan bir CSV dosyası olarak dışa aktarabilirsiniz. Geçmişi temizlemek dosyalarınızı silmez.

<p align="center"><img src="images/tr/history.webp" width="760" alt="Geçmiş sekmesi"></p>

### Telefona gönderme

İndirme bitince **Telefona gönder** düğmesine tıklayın ve kodu telefonunuzla okutun. İki cihaz da aynı Wi-Fi ağında olmalıdır. Siz **Paylaşımı durdur** düğmesine tıklayana kadar yalnızca az önce indirdiğiniz dosyalara, tahmin edilmesi zor bir adresten ulaşılabilir.

<p align="center"><img src="images/tr/phone.webp" width="760" alt="İndirmeden sonra gösterilen QR kodu"></p>

### Kısayollar

| İşlem | Nasıl |
|---|---|
| Ara veya onayla | Enter |
| Bağlantıyı temizle, menüyü kapat | Esc |
| Kesitin başını veya sonunu 1 saniye kaydır | Yukarı ve aşağı ok tuşları ya da fare tekerleği |
| 10 saniye kaydır | Ok tuşlarıyla birlikte Shift |
| Bağlantı ekle | Pencereye bir bağlantı veya metin dosyası bırakın |
| Dosya dönüştürme | Pencereye video, müzik veya klasör bırakın |

## Tarayıcı uzantısı

Uzantı, tarayıcınıza eklenen küçük bir düğmedir. Sürüm 2.6'dan itibaren uygulamayla birlikte gelir.

YouTube, Twitch, TikTok, X, Instagram, Facebook, Reddit, Vimeo, Dailymotion veya Bilibili'de fareyi bir videonun üzerine getirdiğinizde bir düğme görünür. Tek tıklama videoyu MediaGrabber'a gönderir; kapalıysa kendiliğinden açılır.

<p align="center"><img src="images/tr/extension.webp" width="760" alt="Bir videonun üzerinde uzantının düğmesi"></p>

Chrome, Edge veya Brave'e **kurmak için**:

1. Uygulamada **Ayarlar**, **Tarayıcı uzantısı** bölümünü açın ve **Yükle** düğmesine tıklayın. "Extension MediaGrabber" adlı klasörün bulunduğu bir pencere açılır.
2. Tarayıcınızın adres çubuğuna `chrome://extensions` yazın.
3. O sayfada "Geliştirici modu"nu açın.
4. Klasörü sayfanın üzerine sürükleyin.
5. Örneğin YouTube'da bir video açın ve fareyi üzerine getirin: düğme sol üstte görünür.

<p align="center"><img src="images/tr/extension-install.webp" width="760" alt="Uzantıyı kurma: Ayarlar'daki düğme, ardından tarayıcının sayfasına sürüklenen klasör"></p>

**Kullanmanın iki yolu daha:**

- Bir bağlantıya veya sayfaya sağ tıklayın, ardından **MediaGrabber ile indir**.
- Tarayıcı çubuğundaki MediaGrabber simgesine tıklayın: **MediaGrabber'da aç** biçimi seçmenizi sağlar, **Hemen indir** son kullandığınızı kullanır. Videolardaki düğmeyi de oradan gizleyebilirsiniz.

Uzantı bağlantıyı yalnızca bilgisayarınızdaki uygulamaya verir. İnternet üzerinden hiçbir şey göndermez.

## Spotify ve Deezer

### Spotify

Spotify ücretsiz bir anahtar ister. Bir kez, 2 dakikada oluşturursunuz:

1. [Spotify geliştirici sayfasını](https://developer.spotify.com/dashboard) açın ve oturum açın.
2. "Create app"e tıklayın ve bir ad verin, örneğin MediaGrabber.
3. "Redirect URI" alanına şunu yazın: `http://localhost:8888/callback`
4. Client ID ve Client Secret değerlerini **Ayarlar**, **Spotify** bölümüne kopyalayın.

Sonra bir parça, albüm veya oynatma listesi bağlantısı yapıştırın. Müzik, kapağıyla birlikte MP3 olarak gelir. Mac'te Spotify bağlantıları için Apple çip gerekir.

### Deezer

Ayarlanacak bir şey yok: bir parça, albüm veya oynatma listesi bağlantısı yapıştırın. Bulunamayan parçalar olursa uygulama bunları aynı klasördeki bir metin dosyasına yazar.

## Ayarlar

<p align="center"><img src="images/tr/settings.webp" width="760" alt="Ayarlar sekmesi"></p>

| Ayar | Ne yapar | Başlangıçta |
|---|---|---|
| **Tema**, **Renk** | Açık, koyu veya bilgisayarınla aynı; mavi, yeşil veya lacivert | Koyu, mavi |
| **Dil** | Uygulamanın dili | Kurulumdaki |
| **En yüksek hız** | İndirmeleri sınırlar, 1 ile 20 MB/s arası | Sınırsız |
| **Oynatma listeleri: yalnızca yeniler** | Zaten sahip olduğunuz parçaları atlar | Açık |
| **Kopyalanan bağlantıları öner** | Bir bağlantı kopyaladığınız anda indirmeyi önerir | Açık (Mac: kapalı) |
| **Uyku modunu engelle** | İndirme sırasında bilgisayar uyumaz. Ekran kapanabilir | Kapalı |
| **Her yerde oynar** | iPhone, televizyon ve eski cihazlar için. Çoğu zaman en fazla 1080p | Kapalı |
| **Altyazılar** | Yalnızca resmî veya otomatik de | Yok |
| **Altyazı dili** | 25 dil. Altyazılar açıkken görünür | Uygulamanın dili |
| **Bölümleri koru** | Bölümleri varsa videonun bir kısmından diğerine geçmek için | Kapalı |
| **Sponsorlu kısımları kes** | SponsorBlock'ta bildirilen sponsorlu bölümleri çıkarır | Kapalı |
| **Müziğe şarkı sözü ekle** | Her şarkının sözlerini arar | Açık |
| **Tüm şarkılar için aynı ses düzeyi** | Çok yüksek şarkılar kısılır, çok kısık olanlar yükseltilir | Kapalı |
| **Şarkı bilgilerini düzelt** | Sonunda bir düğmeyle başlığı, sanatçıyı ve kapağı değiştirebilirsin | Kapalı |
| **Tarayıcıdaki oturumu kullan** | Gerektiren videolarda oturumunuzu kullanır | Yok |
| **Aynı anda indirilen şarkı** | Aynı anda indirilen Deezer parçaları, 1 ile 10 arası | 3 |
| **Otomatik denetle** | Uygulamanın ve yt-dlp'nin yeni sürümlerini arar | Açık |

## Biçimler

| İndirme | Bilmekte fayda var |
|---|---|
| MP4, en iyi kalite | Videonun en yüksek kalitesi, en fazla 4K. Dosya büyük olabilir |
| MP4 1440p, 1080p, 720p, 480p | Bu kalite yoksa uygulama altındaki en yakın kaliteyi alır ve size söyler |
| MP3 320 veya 192 kbps | Her yerde çalışır |
| M4A | Aynı kalitede MP3'ten daha küçük |
| WAV | Büyük dosya, düzenleme için. Özgün sesi iyileştirmez |

| Dönüştürme | Biçimler |
|---|---|
| Kaynak | MP4, MKV, WEBM, AVI, MOV, MP3, M4A, WAV, FLAC, OGG, OPUS |
| Hedef | MP3, MP4, WAV, M4A, AVI, MKV, WEBM, OGG, FLAC |

## Sorun giderme

| Sorun | Çözüm |
|---|---|
| YouTube oturum açmanızı istiyor veya sizi bot sanıyor | **Ayarlar**, **YouTube** bölümünde **Tarayıcıdaki oturumu kullan** seçeneğini açın ve oturumunuzun açık olduğu tarayıcıyı seçin. En güveniliri Firefox'tur |
| Tarayıcının oturumu okunamıyor | Tarayıcıyı tamamen kapatın ya da Firefox'u veya bir cookies.txt dosyasını seçin |
| Bir indirme başarısız oluyor | Yeniden deneyin. Ardından **Ayarlar**, **Güncellemeler** bölümünde **Şimdi denetle** düğmesine tıklayın ve uygulamayı yeniden başlatın |
| Bir video oynamıyor veya sesi yok | Oynatıcınız bu biçimi tanımıyor. [VLC](https://www.videolan.org) ile açın ya da uygulamada MP4'e dönüştürün. Sonraki videolar için Ayarlar'da **Her yerde oynar** seçeneğini aç |
| Spotify bağlantıları çalışmıyor | **Ayarlar**, **Spotify** bölümünde anahtarınızı kontrol edin |
| Uzantının düğmesi görünmüyor | Sayfayı yenileyin. Ardından tarayıcıdaki MediaGrabber simgesine tıklayıp açık olduğunu kontrol edin |
| Uzantı, uygulamanın yanıt vermediğini söylüyor | Uygulamayı, ardından **Ayarlar**, **Tarayıcı uzantısı** bölümünü açın ve **Yükle** düğmesine yeniden tıklayın |
| Telefon sayfayı açamıyor | İki cihazı da aynı Wi-Fi ağına bağlayın ve Windows Güvenlik Duvarı sorarsa MediaGrabber'a izin verin |

Sorun sürerse [bildirin](#sorun-bildirme).

## Gizlilik ve güvenlik

MediaGrabber hiçbir şey toplamaz: hesap yok, istatistik yok, reklam yok. Yalnızca şu hizmetlere bağlanır:

| Hizmet | Neden | Ne zaman |
|---|---|---|
| Videonun sitesi | Onu indirmek için | Bir bağlantı yapıştırdığınızda |
| YouTube | Aramak ve Spotify ile Deezer müziklerini bulmak için | Arama yaptığınızda veya indirdiğinizde |
| GitHub | Güncellemeleri aramak için | Uygulama her açıldığında, kapatılabilir |
| Spotify, Deezer | Bir albümün veya oynatma listesinin başlıklarını okumak için | Onların bağlantılarıyla |
| [LRCLIB](https://lrclib.net) | Sanatçı ve başlıkla şarkı sözlerini bulmak için | Müzikte, kapatılabilir |
| [SponsorBlock](https://sponsor.ajay.app) | Sponsorlu bölümleri öğrenmek için | Yalnızca açarsanız |

### Kayıt yerleri

| Bilgisayar | Ayarlar, geçmiş ve günlükler |
|---|---|
| Windows | `%APPDATA%\MediaGrabber` |
| Mac | `~/Library/Application Support/MediaGrabber` |

Spotify anahtarınız bu klasörde tutulur ve yalnızca Spotify ile kullanılır. Windows'ta şifrelidir, Mac'te değildir.

## Sorular

<details>
<summary>Gerçekten ücretsiz mi?</summary>

Evet. Ücretli sürüm, reklam veya uygulama içinde bağış isteği yoktur.

</details>

<details>
<summary>Yasal mı?</summary>

Uygulama bir araçtır. Önemli olan ne indirdiğinizdir: kendi videolarınız, serbest içerikler veya kaydetme izniniz olan içerikler sorun değildir. Telif hakkı yasası ve her sitenin koşulları geçerliliğini korur ve ülkeden ülkeye değişir.

</details>

<details>
<summary>Antivirüsüm veya Windows neden uyarı gösteriyor?</summary>

Çünkü uygulama imzalı değil ve henüz az kişi indirdi. Kodun tamamını burada okuyabilir, uygulamayı kendiniz derleyebilir veya dosyanızın parmak izini sürüm sayfasındakiyle karşılaştırabilirsiniz.

</details>

<details>
<summary>Android, iPhone veya Linux sürümü var mı?</summary>

Linux için evet: bir [deneme sürümü (beta)](https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta) var. Android ve iPhone için yok.

</details>

<details>
<summary>Birden fazla dil kullanabilir veya sonra değiştirebilir miyim?</summary>

Evet. İndirme sırasında bile pencerenin sol altındaki iki harfe tıklayın.

</details>

## Geliştiriciler için

Uygulama Python ile yazılmıştır. Penceresi, motorla konuşan yerel bir web sayfasını [pywebview](https://pywebview.flowrl.com) aracılığıyla gösterir.

```mermaid
flowchart LR
  E[Tarayıcı uzantısı] -->|bağlantı| M
  P[Arayüz<br>HTML, CSS, JavaScript] <--> M[Motor<br>Python]
  M --> Y[yt-dlp ve Deno]
  M --> S[spotDL]
  M --> F[FFmpeg]
```

### Kaynak koddan çalıştırma

Windows 10 veya 11 ile Python 3.10 veya sonrası gerekir.

```
git clone https://github.com/TGGSIO/MediaGrabber.git
cd MediaGrabber
python -m pip install -r requirements.txt
python download_ffmpeg.py
python download_spotdl.py
python download_deno.py
python mediagrabber.py
```

Mac'te `python3` kullanın ve üç `download_` betiği yerine `download_mac.py` çalıştırın.

### Kurulum dosyalarını derleme

| Komut | Sonuç |
|---|---|
| `build.bat` | Windows uygulaması, `dist\MediaGrabber\` içinde |
| `build_installer.bat` | Windows kurulum dosyası, `installer_output\` içinde ([Inno Setup](https://jrsoftware.org/isinfo.php) gerekir) |
| `bash build_mac.sh` | Mac uygulaması ve `.dmg` dosyası, bir Mac'te |
| `python build_extension.py` | Uzantının dosyaları |

### Testler

`lancer_tests.bat` 500'den fazla kontrol yapar: arayüz, sıra, diller, dönüştürme, güncellemeler ve gerçek YouTube indirmeleri. Geçici klasörler kullanır, bu yüzden kendi ayarlarınıza ve geçmişinize dokunulmaz. İnternet bağlantısı gerekir.

Mac sürümü GitHub'ın Mac'lerinde `.github/workflows/mac.yml` ile derlenir ve test edilir.

### Proje yapısı

```
mediagrabber.py             başlangıç noktası
mediagrabber_app/           kayıt, güncellemeler, şarkı sözleri, paylaşım
mediagrabber_app/langues/   çeviriler
mediagrabber_app/engine/    indirmeler, dönüştürme, geçmiş, ayarlar
mediagrabber_app/window/    pencere (Windows ve Mac)
mediagrabber_app/web/       arayüz
extension/                  tarayıcı uzantısı
installateur/               Inno Setup'ta olmayan diller için kurulum metinleri
tests/                      otomatik testler
```

### Dil ekleme

1. `mediagrabber_app/langues/es.py` dosyasını kopyalayın ve metinlerini çevirin.
2. Dili `mediagrabber_app/i18n.py` içindeki `LANGUAGES` ve `_MORE`, `mediagrabber_app/web/js/base.js` içindeki `LOCALES` ve `gen_build_files.py` içindeki `LANGUAGES` listelerine ekleyin.
3. `extension/_locales/en/messages.json` dosyasını yeni bir klasörde çevirin.
4. `python tests/test_app.py` çalıştırın: eksik metinleri gösterir.

## Sorun bildirme

Bir [sorun kaydı](https://github.com/TGGSIO/MediaGrabber/issues) açın ve şunları yazın:

- MediaGrabber sürümünüz ve Windows veya macOS sürümünüz;
- ne yaptığınız ve özel değilse bağlantı;
- hata raporu: **Ayarlar**, **Yardım**, **Hata raporu**, **Kopyala**.

Göndermeden önce raporu okuyun: bağlantılar dahil uygulamanın son etkinliğini içerir. Spotify anahtarınızı veya bir cookies.txt dosyasını asla paylaşmayın.

Çeviri düzeltmeleri de memnuniyetle karşılanır: ana dili konuşanlar henüz gözden geçirmedi.

## Teşekkürler

| Proje | Rolü | Lisans |
|---|---|---|
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | İndirmeler | Unlicense |
| [FFmpeg](https://ffmpeg.org) | Dönüştürme ve kesitler | GPL |
| [spotDL](https://github.com/spotDL/spotify-downloader) | Spotify bağlantıları | MIT |
| [Deno](https://deno.com) | YouTube'da yt-dlp'ye yardım eder | MIT |
| [pywebview](https://pywebview.flowrl.com) | Pencere | BSD |
| [LRCLIB](https://lrclib.net) | Şarkı sözleri | Ücretsiz hizmet |
| [SponsorBlock](https://sponsor.ajay.app) | Sponsorlu bölümler | CC BY-NC-SA 4.0 |
| [Inter](https://rsms.me/inter/) | Yazı tipi | OFL |

## Lisans ve yasal bilgi

MediaGrabber [MIT lisansı](../LICENSE) ile yayımlanır.

Yalnızca indirme hakkınız olan içerikleri indirin. Telif hakkı yasasına ve her sitenin kullanım koşullarına uyun. MediaGrabber'ın burada adı geçen siteler ve markalarla bağlantısı yoktur. Görsellerdeki videolar uydurma örneklerdir.
