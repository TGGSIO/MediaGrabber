<p align="center"><img src="logo.png" width="120" alt=""></p>

<h1 align="center">MediaGrabber</h1>

<p align="center">Unduh video dan musik dari YouTube, Spotify, TikTok, Twitch, dan lebih dari 1.000 situs lain.<br>Aplikasi gratis untuk Windows, Mac, dan Linux (beta). Tanpa iklan, tanpa akun.</p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/id/button-windows.svg" height="46" alt="Unduh untuk Windows"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/id/button-mac.svg" height="46" alt="Unduh untuk Mac"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta"><img src="images/id/button-linux.svg" height="46" alt="Unduh untuk Linux"></a>
</p>

<p align="center"><a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.0-rust-beta">Versi Rust untuk Windows (beta)</a></p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="https://img.shields.io/github/v/release/TGGSIO/MediaGrabber?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=versi" alt="versi"></a>
  <a href="../LICENSE"><img src="https://img.shields.io/badge/_-MIT-0071e3?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=lisensi" alt="lisensi MIT"></a>
</p>

<p align="center"><a href="../README.md">English</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a> · <a href="README.de.md">Deutsch</a> · <a href="README.it.md">Italiano</a> · <a href="README.pt.md">Português</a> · <a href="README.nl.md">Nederlands</a> · <a href="README.pl.md">Polski</a> · <a href="README.tr.md">Türkçe</a> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <a href="README.ar.md">العربية</a>‎ · <a href="README.fa.md">فارسی</a>‎ · <a href="README.ur.md">اردو</a>‎ · <a href="README.hi.md">हिन्दी</a> · <a href="README.bn.md">বাংলা</a> · <a href="README.ta.md">தமிழ்</a> · <a href="README.zh.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.vi.md">Tiếng Việt</a> · <a href="README.th.md">ไทย</a> · <b>Bahasa Indonesia</b> · <a href="README.tl.md">Filipino</a> · <a href="README.sw.md">Kiswahili</a></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/id/demo-dark.webp">
    <img src="images/id/demo-light.webp" width="820" alt="Menempelkan tautan, lalu mengunduh videonya">
  </picture>
</p>

## Daftar isi

- [Ringkasan](#ringkasan)
- [Fitur](#fitur)
- [Situs yang didukung](#situs-yang-didukung)
- [Pemasangan](#pemasangan)
- [Panduan](#panduan)
- [Ekstensi browser](#ekstensi-browser)
- [Spotify dan Deezer](#spotify-dan-deezer)
- [Pengaturan](#pengaturan)
- [Format](#format)
- [Mengatasi masalah](#mengatasi-masalah)
- [Privasi dan keamanan](#privasi-dan-keamanan)
- [Pertanyaan](#pertanyaan)
- [Untuk pengembang](#untuk-pengembang)
- [Melaporkan masalah](#melaporkan-masalah)
- [Kredit](#kredit)
- [Lisensi dan informasi hukum](#lisensi-dan-informasi-hukum)

## Ringkasan

MediaGrabber adalah aplikasi komputer yang menyimpan video dan musik di komputer Anda. Tempel tautan atau ketik judul, pilih format, lalu klik Unduh. Semuanya terjadi di satu jendela, tanpa baris perintah dan tanpa memasang apa pun lagi.

Aplikasi ini memakai [yt-dlp](https://github.com/yt-dlp/yt-dlp), alat rujukan untuk mengunduh dari web, dan memperbaruinya sendiri. Itulah sebabnya aplikasi ini bekerja dengan lebih dari 1.000 situs.

- **Sederhana**: satu tautan, satu tombol, satu berkas. Sisanya opsional.
- **Gratis dan terbuka**: tanpa iklan, tanpa akun, tanpa versi berbayar. Semua kodenya ada di sini.
- **Pribadi**: tidak ada yang dikumpulkan. Riwayat dan pengaturan tetap di komputer Anda.
- **25 bahasa**: dari Indonesia dan Inggris hingga Arab, Hindi, Tionghoa, dan Jepang. Daftar lengkapnya ada di bagian atas halaman ini.

### Yang baru di versi 2.7

- **Subtitle** kini ada di dalam video, selain di berkas di sampingnya.
- Kamu bisa **mendengarkan 10 detik** sebelum mengunduh.
- **Gambar mini** video terlihat di foldermu.
- Aplikasi **memberi tahu sebelum mulai** jika ruang disk tidak cukup.
- Komputermu bisa **mati sendiri** setelah semuanya selesai.
- **Opsi baru** di Pengaturan: Bisa diputar di mana saja, Volume sama untuk semua lagu, Simpan bab, Perbaiki info lagu, Cegah mode tidur, serta tema terang atau gelap yang mengikuti komputermu.

Daftar perubahan setiap versi ada di [halaman rilis](https://github.com/TGGSIO/MediaGrabber/releases/latest).

## Fitur

| Unduhan | |
|---|---|
| Video | MP4, dari 480p hingga kualitas terbaik video, maksimal 4K |
| Audio | MP3 (320 atau 192 kbps), WAV atau M4A, dengan judul, artis, dan sampul |
| Pencarian | Ketik judul dan pilih video dari hasil YouTube |
| Playlist dan album | Semua sekaligus, atau hanya lagu yang Anda centang, di folder sendiri |
| Klip | Simpan satu atau beberapa bagian video, dipilih dengan menyeret, per bab, atau berdasarkan waktu |
| Siaran langsung | Rekam dan hentikan kapan saja |
| Bahasa suara | Pilih versi sulih suara atau versi asli |
| Subtitle | Dalam bahasa pilihanmu, di dalam video dan di berkas di sampingnya |
| Lirik | Ditambahkan ke MP3 dan disimpan dalam berkas tersinkron |
| Bagian sponsor | Dipotong dari video YouTube, jika Anda mau |

| Pengelolaan | |
|---|---|
| Antrean | Tetap tersimpan saat aplikasi ditutup, dengan jeda, lanjut, dan coba lagi |
| Riwayat | Cari, filter, unduh lagi, ekspor |
| Konversi | 11 jenis berkas, 9 format hasil, satu folder penuh sekaligus |
| Ponsel | Kirim berkas ke ponsel dengan kode QR |
| Ekstensi browser | Tombol di atas video di Chrome, Edge, dan Brave |
| Tampilan | Terang, gelap, atau otomatis, tiga warna |

## Situs yang didukung

| Situs | Yang berfungsi |
|---|---|
| YouTube, YouTube Music | Video, Shorts, playlist, album, siaran langsung, pencarian |
| Spotify | Lagu, album, dan playlist, dengan kunci gratis ([caranya](#spotify)) |
| Deezer | Lagu, album, dan playlist, tanpa akun |
| TikTok, Instagram, Facebook, X, Reddit | Video publik |
| Twitch | Siaran langsung, siaran lampau, dan klip |
| Vimeo, Dailymotion, Bilibili | Video |
| Lebih dari 1.000 lainnya | Lihat [daftar lengkap](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) |

Musik Spotify dan Deezer tidak diambil dari layanan itu: setiap lagu dicari di YouTube Music lalu diunduh dari sana.

Layanan terlindungi seperti Netflix, Disney+, atau Prime Video tidak berfungsi, dan tidak akan. Situs juga sering berubah: jika salah satunya berhenti berfungsi, pembaruan yt-dlp biasanya memperbaikinya.

## Pemasangan

| Komputer | Berkas | Yang dibutuhkan |
|---|---|---|
| Windows | `MediaGrabber_Setup_v2.7.1.exe` | Windows 10 atau 11 |
| Mac dengan chip Apple (M1 atau lebih baru) | `MediaGrabber_v2.7.1_Mac_Apple.dmg` | macOS 13 atau lebih baru |
| Mac dengan prosesor Intel | `MediaGrabber_v2.7.1_Mac_Intel.dmg` | macOS 12 atau lebih baru |

Semua berkas ada di [halaman rilis](https://github.com/TGGSIO/MediaGrabber/releases/latest).

Tautan Spotify tidak berfungsi di Mac dengan prosesor Intel.

### Windows

1. Unduh dan jalankan berkasnya.
2. Pilih bahasa Anda: aplikasi akan memakai bahasa yang sama.
3. Ikuti langkahnya. Hak administrator tidak diperlukan.

> **"Windows melindungi PC Anda"?** Itu wajar: penginstal tidak ditandatangani, karena sertifikat harus dibayar setiap tahun. Klik "Info selengkapnya", lalu "Tetap jalankan".

Aplikasi memakai WebView2, komponen gratis Microsoft yang sudah ada di Windows 11 dan sebagian besar PC Windows 10. Jika tidak ada, aplikasi membuka halaman unduhannya.

### Mac

1. Periksa Mac Anda: menu Apple, "Mengenai Mac Ini".
2. Unduh berkas yang sesuai dan buka.
3. Seret MediaGrabber ke Aplikasi, lalu buka dari sana.
4. macOS memblokirnya pada kali pertama, karena aplikasi tidak ditandatangani oleh Apple. Buka Pengaturan Sistem, "Privasi & Keamanan", gulir ke bawah, lalu klik "Tetap Buka".

Aplikasi dimulai dalam bahasa Prancis. Untuk mengubahnya, klik **FR** di kiri bawah dan pilih bahasa Anda.

### Memeriksa berkas yang diunduh

Sidik SHA-256 setiap berkas ada di halaman rilisnya. Untuk membandingkannya dengan milik Anda:

```powershell
Get-FileHash .\MediaGrabber_Setup_v2.7.1.exe
```

```bash
shasum -a 256 MediaGrabber_v2.7.1_Mac_Apple.dmg
```

### Pembaruan

Aplikasi mencari versi baru setiap kali dibuka. Jika Anda mengeklik **Nanti**, versi itu tidak diingatkan lagi selama seminggu. Di Windows, klik **Instal**: aplikasi menutup, memperbarui diri, dan terbuka lagi. Di Mac, halaman unduhan akan terbuka. Pengaturan dan riwayat Anda tetap ada.

yt-dlp, mesin pengunduh, memperbarui dirinya sendiri di latar belakang.

### Menghapus aplikasi

- **Windows**: Pengaturan, "Aplikasi", "Aplikasi yang terinstal", MediaGrabber, "Hapus instalan".
- **Mac**: seret MediaGrabber dari Aplikasi ke Tong Sampah.

Berkas yang sudah diunduh tetap di tempatnya. Pengaturan dan riwayat juga tetap: untuk menghapusnya, hapus folder yang ditunjukkan di [Tempat penyimpanan](#tempat-penyimpanan).

## Panduan

### Mengunduh video atau musik

1. Salin tautan video di browser Anda.
2. Di **Unduh**, klik **Tempel**. Aplikasi menampilkan judul, durasi, dan kualitas yang tersedia.
3. Pilih video atau audio, lalu kualitasnya. Aplikasi mengingat pilihan Anda.
4. Periksa folder di baris **Simpan di**. Secara bawaan, itu folder Unduhan Anda.
5. Klik **Unduh**. Setelah selesai, **Buka folder** membawa Anda ke berkasnya.

Jika tautan ini pernah diunduh, aplikasi memberi tahu dan menunjukkan foldernya.

### Mencari tanpa tautan

Ketik judul di tempat menempel tautan, lalu tekan Enter. Klik hasilnya untuk memilih format.

<p align="center"><img src="images/id/search.webp" width="760" alt="Hasil pencarian judul"></p>

### Playlist dan album

Tempel tautan playlist. Secara bawaan, semuanya diunduh ke folder dengan nama playlist itu. Untuk playlist YouTube, klik **Pilih** untuk mencentang hanya lagu yang Anda inginkan.

Jika nanti Anda mengunduh playlist yang sama lagi, hanya lagu baru yang ditambahkan.

<p align="center"><img src="images/id/playlist.webp" width="760" alt="Memilih lagu dari playlist"></p>

### Menyimpan satu klip saja

1. Aktifkan **Simpan satu klip saja**.
2. Ketik awal dan akhirnya, misalnya `80`, `1:20`, atau `1:02:03`. Atau klik **Gambar** dan seret di atas gambar video. Jika video memiliki bab, Anda juga bisa memilih salah satunya.
3. Untuk klip kedua, klik **Tambah klip lain**. Setiap klip menjadi berkas sendiri.

<p align="center"><img src="images/id/clip.webp" width="760" alt="Memilih klip dengan menyeret di atas gambar video"></p>

### Antrean, jeda, dan lanjut

Klik **Tambah ke antrean** untuk menyiapkan beberapa unduhan, lalu **Unduh semua**. Anda juga bisa mengklik **Impor daftar tautan** untuk menambahkan berkas teks berisi satu tautan per baris.

Tombol jeda menghentikan unduhan tanpa kehilangan yang sudah masuk. Antrean tetap tersimpan saat aplikasi ditutup, jadi Anda bisa melanjutkan besok. **Coba lagi yang gagal** mengulang semua yang gagal.

Klip dan siaran langsung tidak bisa dijeda.

Saat mengunduh, kamu bisa mengaktifkan **Matikan komputer setelah selesai**. Setelah itu ada waktu satu menit untuk berubah pikiran. Aplikasi tidak pernah mengingat pilihan ini.

<p align="center"><img src="images/id/queue.webp" width="760" alt="Antrean unduhan dalam mode gelap"></p>

### Siaran langsung dan bahasa suara

- **Siaran langsung**: tempel tautannya dan klik **Rekam siaran langsung**. Klik **Berhenti dan simpan** kapan saja: videonya tetap disimpan.
- **Bahasa suara**: jika video memiliki beberapa, baris **Bahasa suara** muncul. Versi asli dipilih secara bawaan.

### Mengonversi berkas

Di **Konversi**, lepaskan berkas atau satu folder penuh, pilih format, lalu klik **Konversi**. Berkas asli Anda tidak berubah.

Jika di folder tujuan sudah ada berkas dengan nama yang sama, berkas itu tetap disimpan: yang baru diberi nomor, misalnya “judul (2)”. Berkasmu tidak pernah ditimpa.

<p align="center"><img src="images/id/convert.webp" width="760" alt="Tab Konversi dengan empat berkas"></p>

### Riwayat

**Riwayat** menyimpan daftar unduhan Anda. Anda bisa mencari, menyaring menurut jenis atau situs, membuka folder, mengunduh lagi, atau mengekspor semuanya sebagai berkas CSV untuk Excel. Menghapus riwayat tidak menghapus berkas Anda.

<p align="center"><img src="images/id/history.webp" width="760" alt="Tab Riwayat"></p>

### Mengirim ke ponsel

Setelah unduhan selesai, klik **Kirim ke ponsel** dan pindai kodenya dengan ponsel. Kedua perangkat harus berada di Wi-Fi yang sama. Hanya berkas yang baru diunduh yang bisa diakses, di alamat yang sulit ditebak, sampai Anda mengklik **Berhenti berbagi**.

<p align="center"><img src="images/id/phone.webp" width="760" alt="Kode QR yang muncul setelah unduhan"></p>

### Pintasan

| Tindakan | Caranya |
|---|---|
| Cari atau konfirmasi | Enter |
| Hapus tautan, tutup menu | Esc |
| Geser awal atau akhir klip 1 detik | Panah atas dan bawah, atau roda mouse |
| Geser 10 detik | Shift dengan panah |
| Tambah tautan | Lepaskan tautan atau berkas teks ke jendela |
| Mengonversi berkas | Lepaskan video, musik, atau folder ke jendela |

## Ekstensi browser

Ekstensi ini adalah tombol kecil di browser Anda. Sudah disertakan dengan aplikasi, mulai versi 2.6.

Tombol muncul saat mouse berada di atas video di YouTube, Twitch, TikTok, X, Instagram, Facebook, Reddit, Vimeo, Dailymotion, atau Bilibili. Satu klik mengirim video ke MediaGrabber, yang terbuka sendiri jika sedang tertutup.

<p align="center"><img src="images/id/extension.webp" width="760" alt="Tombol ekstensi di atas video"></p>

**Untuk memasangnya** di Chrome, Edge, atau Brave:

1. Di aplikasi, buka **Pengaturan**, **Ekstensi browser**, lalu klik **Instal**. Jendela terbuka dengan folder bernama "Extension MediaGrabber".
2. Di browser, ketik `chrome://extensions` di bilah alamat.
3. Aktifkan "Mode developer" di halaman itu.
4. Seret folder ke halaman itu.
5. Buka video, misalnya di YouTube, dan arahkan mouse ke atasnya: tombol muncul di kiri atas.

<p align="center"><img src="images/id/extension-install.webp" width="760" alt="Memasang ekstensi: tombol di Pengaturan, lalu folder diseret ke halaman browser"></p>

**Dua cara lain:**

- Klik kanan tautan atau halaman, lalu **Unduh dengan MediaGrabber**.
- Klik ikon MediaGrabber di bilah browser: **Buka di MediaGrabber** untuk memilih format, **Unduh sekarang** memakai format terakhir. Di sana Anda juga bisa menyembunyikan tombol di atas video.

Ekstensi hanya memberikan tautan ke aplikasi di komputer Anda. Tidak ada yang dikirim lewat internet.

## Spotify dan Deezer

### Spotify

Spotify meminta kunci gratis. Cukup dibuat sekali, dalam 2 menit:

1. Buka [halaman pengembang Spotify](https://developer.spotify.com/dashboard) dan masuk.
2. Klik "Create app" dan beri nama, misalnya MediaGrabber.
3. Di "Redirect URI", tulis `http://localhost:8888/callback`
4. Salin Client ID dan Client Secret ke **Pengaturan**, **Spotify**.

Lalu tempel tautan lagu, album, atau playlist. Musik disimpan sebagai MP3, lengkap dengan sampulnya. Di Mac, tautan Spotify memerlukan chip Apple.

### Deezer

Tidak perlu diatur: tempel tautan lagu, album, atau playlist. Jika ada lagu yang tidak ditemukan, aplikasi mencatatnya di berkas teks dalam folder yang sama.

## Pengaturan

<p align="center"><img src="images/id/settings.webp" width="760" alt="Tab Pengaturan"></p>

| Pengaturan | Fungsinya | Awalnya |
|---|---|---|
| **Tema**, **Warna** | Terang, gelap, atau sama seperti komputermu; biru, hijau, atau biru tua | Gelap, biru |
| **Bahasa** | Bahasa aplikasi | Dari penginstal |
| **Kecepatan maksimum** | Membatasi unduhan, dari 1 hingga 20 MB/s | Tanpa batas |
| **Playlist: ambil yang baru saja** | Melewati lagu yang sudah Anda punya | Aktif |
| **Tawarkan tautan yang disalin** | Menawarkan unduhan begitu Anda menyalin tautan | Aktif (Mac: nonaktif) |
| **Cegah mode tidur** | Komputer tetap menyala selama mengunduh. Layar boleh mati | Nonaktif |
| **Bisa diputar di mana saja** | Untuk iPhone, TV, dan perangkat lama. Biasanya paling tinggi 1080p | Nonaktif |
| **Subtitle** | Hanya yang resmi atau juga yang otomatis | Tidak ada |
| **Bahasa subtitle** | 25 bahasa. Terlihat saat subtitle aktif | Bahasa aplikasi |
| **Simpan bab** | Untuk berpindah antarbagian video, jika ada babnya | Nonaktif |
| **Potong bagian bersponsor** | Membuang bagian sponsor yang dilaporkan di SponsorBlock | Nonaktif |
| **Tambahkan lirik ke musik** | Mencari lirik setiap lagu | Aktif |
| **Volume sama untuk semua lagu** | Lagu yang terlalu keras dikecilkan, yang terlalu pelan dikeraskan | Nonaktif |
| **Perbaiki info lagu** | Setelah selesai, sebuah tombol bisa mengganti judul, artis, dan sampul | Nonaktif |
| **Gunakan login dari browser** | Memakai login Anda untuk video yang memerlukannya | Tidak ada |
| **Lagu yang diunduh bersamaan** | Lagu Deezer yang diunduh bersamaan, dari 1 hingga 10 | 3 |
| **Periksa otomatis** | Mencari versi baru aplikasi dan yt-dlp | Aktif |

## Format

| Unduhan | Perlu diketahui |
|---|---|
| MP4, kualitas terbaik | Kualitas tertinggi video, hingga 4K. Berkasnya bisa besar |
| MP4 1440p, 1080p, 720p, 480p | Jika kualitas ini tidak ada, aplikasi mengambil yang terdekat di bawahnya dan memberi tahu Anda |
| MP3 320 atau 192 kbps | Bisa diputar di mana saja |
| M4A | Lebih ringan daripada MP3 dengan kualitas yang sama |
| WAV | Berkas besar, untuk penyuntingan. Tidak memperbaiki suara aslinya |

| Konversi | Format |
|---|---|
| Dari | MP4, MKV, WEBM, AVI, MOV, MP3, M4A, WAV, FLAC, OGG, OPUS |
| Ke | MP3, MP4, WAV, M4A, AVI, MKV, WEBM, OGG, FLAC |

## Mengatasi masalah

| Masalah | Solusi |
|---|---|
| YouTube meminta login, atau mengira Anda bot | Di **Pengaturan**, **YouTube**, aktifkan **Gunakan login dari browser** dan pilih browser tempat Anda sudah login. Firefox paling andal |
| Login browser tidak bisa dibaca | Tutup browser sepenuhnya, atau pilih Firefox atau berkas cookies.txt |
| Unduhan gagal | Coba lagi. Lalu di **Pengaturan**, **Pembaruan**, klik **Periksa sekarang** dan mulai ulang aplikasi |
| Video tidak bisa diputar atau tidak bersuara | Pemutar Anda tidak mengenal formatnya. Buka dengan [VLC](https://www.videolan.org), atau konversi ke MP4 di aplikasi. Untuk video berikutnya, aktifkan **Bisa diputar di mana saja** di Pengaturan |
| Tautan Spotify tidak berfungsi | Periksa kunci Anda di **Pengaturan**, **Spotify** |
| Tombol ekstensi tidak muncul | Muat ulang halaman. Lalu pastikan tombolnya aktif dengan mengklik ikon MediaGrabber di browser |
| Ekstensi mengatakan aplikasi tidak menjawab | Buka aplikasi, lalu **Pengaturan**, **Ekstensi browser**, dan klik **Instal** lagi |
| Ponsel tidak bisa membuka halaman | Hubungkan kedua perangkat ke Wi-Fi yang sama, dan izinkan MediaGrabber jika Windows Firewall bertanya |

Jika masalah tetap ada, [laporkan](#melaporkan-masalah).

## Privasi dan keamanan

MediaGrabber tidak mengumpulkan apa pun: tanpa akun, tanpa statistik, tanpa iklan. Aplikasi hanya menghubungi layanan ini:

| Layanan | Untuk apa | Kapan |
|---|---|---|
| Situs videonya | Untuk mengunduhnya | Saat Anda menempel tautan |
| YouTube | Untuk mencari, dan menemukan musik Spotify dan Deezer | Saat Anda mencari atau mengunduh |
| GitHub | Untuk mencari pembaruan | Setiap kali aplikasi dibuka, bisa dimatikan |
| Spotify, Deezer | Untuk membaca judul album atau playlist | Dengan tautan mereka |
| [LRCLIB](https://lrclib.net) | Untuk menemukan lirik, dengan artis dan judulnya | Untuk musik, bisa dimatikan |
| [SponsorBlock](https://sponsor.ajay.app) | Untuk mengetahui bagian sponsor | Hanya jika Anda mengaktifkannya |

### Tempat penyimpanan

| Komputer | Pengaturan, riwayat, dan log |
|---|---|
| Windows | `%APPDATA%\MediaGrabber` |
| Mac | `~/Library/Application Support/MediaGrabber` |

Kunci Spotify Anda disimpan di folder ini dan hanya dipakai untuk Spotify. Di Windows kunci itu dienkripsi, tetapi di Mac tidak.

## Pertanyaan

<details>
<summary>Apakah benar-benar gratis?</summary>

Ya. Tidak ada versi berbayar, iklan, atau permintaan donasi di aplikasi.

</details>

<details>
<summary>Apakah legal?</summary>

Aplikasi ini hanyalah alat. Yang penting adalah apa yang Anda unduh: video Anda sendiri, konten bebas, atau konten yang boleh Anda simpan tidak masalah. Hak cipta dan ketentuan setiap situs tetap berlaku, dan berbeda di setiap negara.

</details>

<details>
<summary>Mengapa antivirus atau Windows menampilkan peringatan?</summary>

Karena aplikasi tidak ditandatangani dan belum banyak yang mengunduhnya. Anda bisa membaca semua kodenya di sini, membuat aplikasinya sendiri, atau membandingkan sidik berkas Anda dengan yang ada di halaman rilis.

</details>

<details>
<summary>Apakah ada versi untuk Android, iPhone, atau Linux?</summary>

Untuk Linux, ya: tersedia [versi uji coba (beta)](https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta). Untuk Android dan iPhone, tidak.

</details>

<details>
<summary>Bisakah memakai beberapa bahasa, atau menggantinya nanti?</summary>

Ya. Klik dua huruf di kiri bawah jendela, bahkan saat sedang mengunduh.

</details>

## Untuk pengembang

Aplikasi ini ditulis dalam Python. Jendelanya menampilkan halaman web lokal melalui [pywebview](https://pywebview.flowrl.com), yang berkomunikasi dengan mesin.

```mermaid
flowchart LR
  E[Ekstensi browser] -->|tautan| M
  P[Antarmuka<br>HTML, CSS, JavaScript] <--> M[Mesin<br>Python]
  M --> Y[yt-dlp dan Deno]
  M --> S[spotDL]
  M --> F[FFmpeg]
```

### Menjalankan dari kode sumber

Anda memerlukan Windows 10 atau 11 dan Python 3.10 atau lebih baru.

```
git clone https://github.com/TGGSIO/MediaGrabber.git
cd MediaGrabber
python -m pip install -r requirements.txt
python download_ffmpeg.py
python download_spotdl.py
python download_deno.py
python mediagrabber.py
```

Di Mac, pakai `python3`, dan jalankan `download_mac.py` sebagai ganti ketiga skrip `download_`.

### Membuat penginstal

| Perintah | Hasil |
|---|---|
| `build.bat` | Aplikasi Windows, di `dist\MediaGrabber\` |
| `build_installer.bat` | Penginstal Windows, di `installer_output\` (perlu [Inno Setup](https://jrsoftware.org/isinfo.php)) |
| `bash build_mac.sh` | Aplikasi Mac dan berkas `.dmg`-nya, di Mac |
| `python build_extension.py` | Berkas ekstensi |

### Pengujian

`lancer_tests.bat` menjalankan lebih dari 500 pemeriksaan: antarmuka, antrean, bahasa, konversi, pembaruan, dan unduhan YouTube sungguhan. Pengujian memakai folder sementara, jadi pengaturan dan riwayat Anda tidak tersentuh. Koneksi internet diperlukan.

Versi Mac dibuat dan diuji di Mac milik GitHub, oleh `.github/workflows/mac.yml`.

### Susunan proyek

```
mediagrabber.py             titik masuk
mediagrabber_app/           penyimpanan, pembaruan, lirik, berbagi
mediagrabber_app/langues/   terjemahan
mediagrabber_app/engine/    unduhan, konversi, riwayat, pengaturan
mediagrabber_app/window/    jendela (Windows dan Mac)
mediagrabber_app/web/       antarmuka
extension/                  ekstensi browser
installateur/               teks penginstal untuk bahasa yang tidak ada di Inno Setup
tests/                      pengujian otomatis
```

### Menambah bahasa

1. Salin `mediagrabber_app/langues/es.py` dan terjemahkan teksnya.
2. Tambahkan bahasa ke `LANGUAGES` dan `_MORE` di `mediagrabber_app/i18n.py`, ke `LOCALES` di `mediagrabber_app/web/js/base.js`, dan ke `LANGUAGES` di `gen_build_files.py`.
3. Terjemahkan `extension/_locales/en/messages.json` di folder baru.
4. Jalankan `python tests/test_app.py`: skrip ini menunjukkan teks yang kurang.

## Melaporkan masalah

Buka [laporan](https://github.com/TGGSIO/MediaGrabber/issues) dan sertakan:

- versi MediaGrabber dan versi Windows atau macOS Anda;
- apa yang Anda lakukan, dan tautannya jika tidak pribadi;
- laporan kesalahan: **Pengaturan**, **Bantuan**, **Laporan kesalahan**, **Salin**.

Baca laporan sebelum mengirimnya: isinya mencakup aktivitas terakhir aplikasi, termasuk tautan. Jangan pernah memublikasikan kunci Spotify atau berkas cookies.txt.

Perbaikan terjemahan juga diterima: teksnya belum diperiksa oleh penutur asli.

## Kredit

| Proyek | Peran | Lisensi |
|---|---|---|
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Unduhan | Unlicense |
| [FFmpeg](https://ffmpeg.org) | Konversi dan klip | GPL |
| [spotDL](https://github.com/spotDL/spotify-downloader) | Tautan Spotify | MIT |
| [Deno](https://deno.com) | Membantu yt-dlp dengan YouTube | MIT |
| [pywebview](https://pywebview.flowrl.com) | Jendela | BSD |
| [LRCLIB](https://lrclib.net) | Lirik | Layanan gratis |
| [SponsorBlock](https://sponsor.ajay.app) | Bagian sponsor | CC BY-NC-SA 4.0 |
| [Inter](https://rsms.me/inter/) | Fon | OFL |

## Lisensi dan informasi hukum

MediaGrabber dirilis di bawah [lisensi MIT](../LICENSE).

Unduhlah hanya konten yang berhak Anda unduh. Hormati hak cipta dan ketentuan layanan setiap situs. MediaGrabber tidak berafiliasi dengan situs dan merek yang disebut di sini. Video dalam gambar adalah contoh rekaan.
