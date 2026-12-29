<p align="center"><img src="logo.png" width="120" alt=""></p>

<h1 align="center">MediaGrabber</h1>

<p align="center">Tải video và nhạc từ YouTube, Spotify, TikTok, Twitch và hơn 1.000 trang web khác.<br>Ứng dụng miễn phí cho Windows, Mac và Linux (beta). Không quảng cáo, không cần tài khoản.</p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/vi/button-windows.svg" height="46" alt="Tải cho Windows"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/vi/button-mac.svg" height="46" alt="Tải cho Mac"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta"><img src="images/vi/button-linux.svg" height="46" alt="Tải cho Linux"></a>
</p>

<p align="center"><a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.0-rust-beta">Phiên bản Rust cho Windows (beta)</a></p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="https://img.shields.io/github/v/release/TGGSIO/MediaGrabber?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=phi%C3%AAn%20b%E1%BA%A3n" alt="phiên bản"></a>
  <a href="../LICENSE"><img src="https://img.shields.io/badge/_-MIT-0071e3?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=gi%E1%BA%A5y%20ph%C3%A9p" alt="giấy phép MIT"></a>
</p>

<p align="center"><a href="../README.md">English</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a> · <a href="README.de.md">Deutsch</a> · <a href="README.it.md">Italiano</a> · <a href="README.pt.md">Português</a> · <a href="README.nl.md">Nederlands</a> · <a href="README.pl.md">Polski</a> · <a href="README.tr.md">Türkçe</a> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <a href="README.ar.md">العربية</a>‎ · <a href="README.fa.md">فارسی</a>‎ · <a href="README.ur.md">اردو</a>‎ · <a href="README.hi.md">हिन्दी</a> · <a href="README.bn.md">বাংলা</a> · <a href="README.ta.md">தமிழ்</a> · <a href="README.zh.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <b>Tiếng Việt</b> · <a href="README.th.md">ไทย</a> · <a href="README.id.md">Bahasa Indonesia</a> · <a href="README.tl.md">Filipino</a> · <a href="README.sw.md">Kiswahili</a></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/vi/demo-dark.webp">
    <img src="images/vi/demo-light.webp" width="820" alt="Dán liên kết rồi tải video xuống">
  </picture>
</p>

## Mục lục

- [Giới thiệu](#giới-thiệu)
- [Tính năng](#tính-năng)
- [Các trang được hỗ trợ](#các-trang-được-hỗ-trợ)
- [Cài đặt ứng dụng](#cài-đặt-ứng-dụng)
- [Hướng dẫn sử dụng](#hướng-dẫn-sử-dụng)
- [Tiện ích trình duyệt](#tiện-ích-trình-duyệt)
- [Spotify và Deezer](#spotify-và-deezer)
- [Cài đặt](#cài-đặt)
- [Định dạng](#định-dạng)
- [Khắc phục sự cố](#khắc-phục-sự-cố)
- [Quyền riêng tư và bảo mật](#quyền-riêng-tư-và-bảo-mật)
- [Câu hỏi](#câu-hỏi)
- [Dành cho nhà phát triển](#dành-cho-nhà-phát-triển)
- [Báo sự cố](#báo-sự-cố)
- [Ghi công](#ghi-công)
- [Giấy phép và thông tin pháp lý](#giấy-phép-và-thông-tin-pháp-lý)

## Giới thiệu

MediaGrabber là ứng dụng máy tính giúp lưu video và nhạc về máy của bạn. Dán liên kết hoặc gõ tên, chọn định dạng rồi nhấp Tải xuống. Mọi thứ diễn ra trong một cửa sổ, không cần dòng lệnh và không phải cài thêm gì.

Ứng dụng dựa trên [yt-dlp](https://github.com/yt-dlp/yt-dlp), công cụ hàng đầu để tải từ web, và tự giữ cho nó luôn mới. Nhờ vậy ứng dụng hoạt động với hơn 1.000 trang.

- **Đơn giản**: một liên kết, một nút, một tệp. Mọi thứ khác là tùy chọn.
- **Miễn phí và mở**: không quảng cáo, không tài khoản, không bản trả phí. Toàn bộ mã nguồn ở đây.
- **Riêng tư**: không thu thập gì. Lịch sử và cài đặt nằm trên máy của bạn.
- **25 ngôn ngữ**: từ tiếng Việt và tiếng Anh đến tiếng Ả Rập, Hindi, Trung và Nhật. Danh sách đầy đủ ở đầu trang này.

### Mới trong phiên bản 2.7

- **Phụ đề** giờ nằm trong video, ngoài tệp bên cạnh.
- Bạn có thể **nghe thử 10 giây** trước khi tải.
- **Hình thu nhỏ** của video hiện trong thư mục của bạn.
- Ứng dụng **báo trước khi bắt đầu** nếu ổ đĩa không đủ chỗ.
- Máy tính của bạn có thể **tắt** khi mọi thứ xong.
- **Tùy chọn mới** trong Cài đặt: Phát được mọi nơi, Cùng âm lượng cho mọi bài hát, Giữ các chương, Sửa thông tin bài hát, Ngăn chế độ ngủ, và nền sáng hoặc tối theo máy tính của bạn.

Danh sách thay đổi của từng phiên bản ở [trang phát hành](https://github.com/TGGSIO/MediaGrabber/releases/latest).

## Tính năng

| Tải xuống | |
|---|---|
| Video | MP4, từ 480p đến chất lượng tốt nhất của video, tối đa 4K |
| Âm thanh | MP3 (320 hoặc 192 kbps), WAV hoặc M4A, kèm tên bài, nghệ sĩ và ảnh bìa |
| Tìm kiếm | Gõ tên và chọn video trong kết quả YouTube |
| Danh sách phát và album | Tất cả cùng lúc, hoặc chỉ những bài bạn đánh dấu, trong thư mục riêng |
| Đoạn cắt | Giữ một hay nhiều phần của video, chọn bằng cách kéo, theo chương hoặc theo thời gian |
| Phát trực tiếp | Ghi lại và dừng bất cứ lúc nào |
| Ngôn ngữ âm thanh | Chọn bản lồng tiếng hoặc bản gốc |
| Phụ đề | Bằng ngôn ngữ bạn chọn, trong video và trong một tệp bên cạnh |
| Lời bài hát | Thêm vào MP3 và lưu trong tệp đồng bộ |
| Đoạn được tài trợ | Cắt khỏi video YouTube nếu bạn muốn |

| Quản lý | |
|---|---|
| Hàng chờ | Được giữ khi đóng ứng dụng, có tạm dừng, tiếp tục và thử lại |
| Lịch sử | Tìm kiếm, bộ lọc, tải lại, xuất |
| Chuyển đổi | Nhận 11 loại tệp, 9 định dạng đầu ra, cả thư mục cùng lúc |
| Điện thoại | Gửi tệp sang điện thoại bằng mã QR |
| Tiện ích trình duyệt | Một nút trên video trong Chrome, Edge và Brave |
| Giao diện | Sáng, tối hoặc tự động, ba màu |

## Các trang được hỗ trợ

| Trang | Những gì hoạt động |
|---|---|
| YouTube, YouTube Music | Video, Shorts, danh sách phát, album, phát trực tiếp, tìm kiếm |
| Spotify | Bài hát, album và danh sách phát, với khóa miễn phí ([cách làm](#spotify)) |
| Deezer | Bài hát, album và danh sách phát, không cần tài khoản |
| TikTok, Instagram, Facebook, X, Reddit | Video công khai |
| Twitch | Phát trực tiếp, buổi phát trước và clip |
| Vimeo, Dailymotion, Bilibili | Video |
| Hơn 1.000 trang khác | Xem [danh sách đầy đủ](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) |

Nhạc từ Spotify và Deezer không lấy từ các dịch vụ đó: mỗi bài được tìm trên YouTube Music rồi tải từ đó.

Các dịch vụ có bảo vệ như Netflix, Disney+ hay Prime Video không hoạt động và sẽ không hoạt động. Các trang cũng hay thay đổi: nếu một trang ngừng hoạt động, bản cập nhật yt-dlp thường sẽ khắc phục.

## Cài đặt ứng dụng

| Máy tính | Tệp | Bạn cần |
|---|---|---|
| Windows | `MediaGrabber_Setup_v2.7.1.exe` | Windows 10 hoặc 11 |
| Mac có chip Apple (M1 trở lên) | `MediaGrabber_v2.7.1_Mac_Apple.dmg` | macOS 13 trở lên |
| Mac có bộ xử lý Intel | `MediaGrabber_v2.7.1_Mac_Intel.dmg` | macOS 12 trở lên |

Tất cả các tệp ở [trang phát hành](https://github.com/TGGSIO/MediaGrabber/releases/latest).

Liên kết Spotify không hoạt động trên Mac có bộ xử lý Intel.

### Windows

1. Tải tệp về và chạy.
2. Chọn ngôn ngữ: ứng dụng sẽ dùng cùng ngôn ngữ đó.
3. Làm theo các bước. Không cần quyền quản trị.

> **"Windows đã bảo vệ PC của bạn"?** Điều này bình thường: trình cài đặt chưa được ký, vì chứng chỉ tốn tiền mỗi năm. Nhấp "Thông tin thêm", rồi "Vẫn chạy".

Ứng dụng dùng WebView2, thành phần miễn phí của Microsoft đã có sẵn trên Windows 11 và hầu hết máy Windows 10. Nếu thiếu, ứng dụng sẽ mở trang tải của nó.

### Mac

1. Xem bạn có loại Mac nào: menu Apple, "Giới thiệu về máy Mac này".
2. Tải tệp tương ứng và mở ra.
3. Kéo MediaGrabber vào Ứng dụng, rồi mở từ đó.
4. macOS chặn ở lần đầu, vì ứng dụng không được Apple ký. Mở Cài đặt hệ thống, "Quyền riêng tư & Bảo mật", cuộn xuống và nhấp "Vẫn mở".

Ứng dụng khởi động bằng tiếng Pháp. Để đổi, nhấp **FR** ở góc dưới bên trái và chọn ngôn ngữ của bạn.

### Kiểm tra tệp đã tải

Mã SHA-256 của mỗi tệp có trên trang phát hành. Để so sánh với tệp của bạn:

```powershell
Get-FileHash .\MediaGrabber_Setup_v2.7.1.exe
```

```bash
shasum -a 256 MediaGrabber_v2.7.1_Mac_Apple.dmg
```

### Cập nhật

Ứng dụng tìm phiên bản mới mỗi lần mở. Nếu bạn nhấp **Để sau**, ứng dụng sẽ không nhắc lại phiên bản đó trong một tuần. Trên Windows, nhấp **Cài đặt**: ứng dụng đóng, cập nhật rồi mở lại. Trên Mac, trang tải sẽ mở ra. Cài đặt và lịch sử của bạn được giữ nguyên.

yt-dlp, bộ máy tải, tự cập nhật trong nền.

### Gỡ cài đặt

- **Windows**: Cài đặt, "Ứng dụng", "Ứng dụng đã cài đặt", MediaGrabber, "Gỡ cài đặt".
- **Mac**: kéo MediaGrabber từ Ứng dụng vào Thùng rác.

Các tệp đã tải vẫn ở nguyên chỗ. Cài đặt và lịch sử cũng vậy: để xóa, hãy xóa thư mục nêu ở phần [Nơi lưu trữ](#nơi-lưu-trữ).

## Hướng dẫn sử dụng

### Tải video hoặc nhạc

1. Sao chép liên kết của video trong trình duyệt.
2. Ở **Tải xuống**, nhấp **Dán**. Ứng dụng hiện tên, thời lượng và các chất lượng có sẵn.
3. Chọn video hoặc âm thanh, rồi chất lượng. Ứng dụng nhớ lựa chọn của bạn.
4. Kiểm tra thư mục ở dòng **Lưu vào**. Mặc định là thư mục Tải xuống của bạn.
5. Nhấp **Tải xuống**. Khi xong, **Mở thư mục** đưa bạn đến tệp.

Nếu bạn đã tải liên kết này trước đó, ứng dụng sẽ báo và chỉ thư mục.

### Tìm không cần liên kết

Gõ tên vào chỗ dán liên kết, rồi nhấn Enter. Nhấp một kết quả để chọn định dạng.

<p align="center"><img src="images/vi/search.webp" width="760" alt="Kết quả tìm kiếm theo tên"></p>

### Danh sách phát và album

Dán liên kết của danh sách phát. Mặc định, tất cả được tải vào thư mục mang tên danh sách. Với danh sách phát YouTube, nhấp **Chọn** để chỉ đánh dấu những bài bạn muốn.

Nếu sau này bạn tải lại cùng danh sách phát, chỉ các bài mới được thêm.

<p align="center"><img src="images/vi/playlist.webp" width="760" alt="Chọn bài trong danh sách phát"></p>

### Chỉ giữ một đoạn

1. Bật **Chỉ giữ một đoạn**.
2. Gõ điểm đầu và điểm cuối, ví dụ `80`, `1:20` hoặc `1:02:03`. Hoặc nhấp **Hình ảnh** và kéo trên các hình của video. Nếu video có chương, bạn cũng có thể chọn một chương.
3. Để có đoạn thứ hai, nhấp **Thêm một đoạn nữa**. Mỗi đoạn thành một tệp riêng.

<p align="center"><img src="images/vi/clip.webp" width="760" alt="Chọn đoạn bằng cách kéo trên các hình của video"></p>

### Hàng chờ, tạm dừng và tiếp tục

Nhấp **Thêm vào hàng chờ** để chuẩn bị nhiều lượt tải, rồi **Tải tất cả**. Bạn cũng có thể nhấp **Nhập danh sách liên kết** để thêm tệp văn bản có mỗi dòng một liên kết.

Nút tạm dừng ngừng tải mà không mất phần đã nhận. Hàng chờ được giữ khi đóng ứng dụng, nên bạn có thể tiếp tục vào hôm sau. **Thử lại các mục lỗi** chạy lại mọi thứ bị lỗi.

Đoạn cắt và buổi phát trực tiếp không thể tạm dừng.

Trong khi tải, bạn có thể bật **Tắt máy tính khi xong**. Sau đó bạn có một phút để đổi ý. Ứng dụng không bao giờ nhớ lựa chọn này.

<p align="center"><img src="images/vi/queue.webp" width="760" alt="Hàng chờ tải, ở chế độ tối"></p>

### Phát trực tiếp và ngôn ngữ âm thanh

- **Phát trực tiếp**: dán liên kết và nhấp **Ghi lại buổi phát trực tiếp**. Nhấp **Dừng và giữ lại** bất cứ lúc nào: video vẫn được giữ.
- **Ngôn ngữ âm thanh**: khi video có nhiều ngôn ngữ, dòng **Ngôn ngữ âm thanh** xuất hiện. Bản gốc được chọn mặc định.

### Chuyển đổi tệp

Ở **Chuyển đổi**, thả tệp hoặc cả thư mục, chọn định dạng rồi nhấp **Chuyển đổi**. Tệp gốc của bạn không bị thay đổi.

Nếu trong thư mục đích đã có tệp trùng tên, tệp đó được giữ lại: tệp mới có thêm số, ví dụ “tiêu đề (2)”. Các tệp của bạn không bao giờ bị ghi đè.

<p align="center"><img src="images/vi/convert.webp" width="760" alt="Thẻ Chuyển đổi với bốn tệp"></p>

### Lịch sử

**Lịch sử** giữ danh sách các lượt tải. Bạn có thể tìm, lọc theo loại hoặc trang, mở thư mục, tải lại, hoặc xuất tất cả thành tệp CSV mở được bằng Excel. Xóa lịch sử không xóa tệp của bạn.

<p align="center"><img src="images/vi/history.webp" width="760" alt="Thẻ Lịch sử"></p>

### Gửi sang điện thoại

Khi tải xong, nhấp **Gửi sang điện thoại** và quét mã bằng điện thoại. Hai thiết bị phải cùng mạng Wi-Fi. Chỉ truy cập được các tệp vừa tải, ở một địa chỉ khó đoán, cho đến khi bạn nhấp **Dừng chia sẻ**.

<p align="center"><img src="images/vi/phone.webp" width="760" alt="Mã QR hiện sau khi tải"></p>

### Phím tắt

| Thao tác | Cách làm |
|---|---|
| Tìm hoặc xác nhận | Enter |
| Xóa liên kết, đóng menu | Esc |
| Dời điểm đầu hoặc cuối của đoạn 1 giây | Mũi tên lên và xuống, hoặc con lăn chuột |
| Dời 10 giây | Shift cùng mũi tên |
| Thêm liên kết | Thả liên kết hoặc tệp văn bản vào cửa sổ |
| Chuyển đổi tệp | Thả video, nhạc hoặc thư mục vào cửa sổ |

## Tiện ích trình duyệt

Tiện ích là một nút nhỏ thêm vào trình duyệt. Tiện ích đi kèm ứng dụng, từ phiên bản 2.6.

Một nút xuất hiện khi bạn rê chuột lên video trên YouTube, Twitch, TikTok, X, Instagram, Facebook, Reddit, Vimeo, Dailymotion hoặc Bilibili. Một cú nhấp gửi video đến MediaGrabber, ứng dụng tự mở nếu đang đóng.

<p align="center"><img src="images/vi/extension.webp" width="760" alt="Nút của tiện ích trên một video"></p>

**Để cài** trong Chrome, Edge hoặc Brave:

1. Trong ứng dụng, mở **Cài đặt**, **Tiện ích trình duyệt**, rồi nhấp **Cài đặt**. Một cửa sổ mở ra với thư mục tên "Extension MediaGrabber".
2. Trong trình duyệt, gõ `chrome://extensions` vào thanh địa chỉ.
3. Bật "Chế độ dành cho nhà phát triển" trên trang đó.
4. Kéo thư mục vào trang.
5. Mở một video, ví dụ trên YouTube, và rê chuột lên: nút xuất hiện ở góc trên bên trái.

<p align="center"><img src="images/vi/extension-install.webp" width="760" alt="Cài tiện ích: nút trong Cài đặt, rồi thư mục được kéo vào trang của trình duyệt"></p>

**Hai cách dùng khác:**

- Nhấp chuột phải vào liên kết hoặc trang, rồi **Tải bằng MediaGrabber**.
- Nhấp biểu tượng MediaGrabber trên thanh trình duyệt: **Mở trong MediaGrabber** cho bạn chọn định dạng, **Tải ngay** dùng định dạng gần nhất. Bạn cũng có thể ẩn nút trên video ở đó.

Tiện ích chỉ đưa liên kết cho ứng dụng trên máy của bạn. Nó không gửi gì qua internet.

## Spotify và Deezer

### Spotify

Spotify yêu cầu một khóa miễn phí. Bạn chỉ tạo một lần, trong 2 phút:

1. Mở [trang nhà phát triển Spotify](https://developer.spotify.com/dashboard) và đăng nhập.
2. Nhấp "Create app" và đặt tên, ví dụ MediaGrabber.
3. Ở "Redirect URI", ghi `http://localhost:8888/callback`
4. Chép Client ID và Client Secret vào **Cài đặt**, **Spotify**.

Sau đó dán liên kết bài hát, album hoặc danh sách phát. Nhạc được lưu dạng MP3, kèm ảnh bìa. Trên Mac, liên kết Spotify cần chip Apple.

### Deezer

Không phải thiết lập gì: dán liên kết bài hát, album hoặc danh sách phát. Nếu không tìm thấy vài bài, ứng dụng ghi chúng vào một tệp văn bản trong cùng thư mục.

## Cài đặt

<p align="center"><img src="images/vi/settings.webp" width="760" alt="Thẻ Cài đặt"></p>

| Mục | Tác dụng | Ban đầu |
|---|---|---|
| **Nền**, **Màu** | Sáng, tối hoặc giống máy tính của bạn; xanh dương, xanh lá hoặc xanh đậm | Tối, xanh dương |
| **Ngôn ngữ** | Ngôn ngữ của ứng dụng | Theo trình cài đặt |
| **Tốc độ tối đa** | Giới hạn tốc độ tải, từ 1 đến 20 MB/s | Không giới hạn |
| **Danh sách phát: chỉ lấy bài mới** | Bỏ qua những bài bạn đã có | Bật |
| **Gợi ý liên kết vừa sao chép** | Đề nghị tải ngay khi bạn sao chép liên kết | Bật (Mac: tắt) |
| **Ngăn chế độ ngủ** | Máy tính không ngủ trong khi tải. Màn hình vẫn có thể tắt | Tắt |
| **Phát được mọi nơi** | Cho iPhone, TV và thiết bị cũ. Thường tối đa 1080p | Tắt |
| **Phụ đề** | Chỉ bản chính thức hoặc cả bản tự động | Không có |
| **Ngôn ngữ phụ đề** | 25 ngôn ngữ. Hiện khi bật phụ đề | Ngôn ngữ của ứng dụng |
| **Giữ các chương** | Để chuyển giữa các phần của video, nếu video có chương | Tắt |
| **Cắt bỏ đoạn tài trợ** | Bỏ các đoạn được tài trợ đã báo trên SponsorBlock | Tắt |
| **Thêm lời vào bài hát** | Tìm lời của từng bài hát | Bật |
| **Cùng âm lượng cho mọi bài hát** | Bài quá to được giảm xuống, bài quá nhỏ được tăng lên | Tắt |
| **Sửa thông tin bài hát** | Khi xong, một nút cho phép đổi tên bài, nghệ sĩ và ảnh bìa | Tắt |
| **Dùng đăng nhập của trình duyệt** | Dùng tài khoản đã đăng nhập cho các video cần đến | Không có |
| **Số bài tải cùng lúc** | Số bài Deezer tải cùng lúc, từ 1 đến 10 | 3 |
| **Tự động kiểm tra** | Tìm phiên bản mới của ứng dụng và yt-dlp | Bật |

## Định dạng

| Tải xuống | Nên biết |
|---|---|
| MP4, chất lượng tốt nhất | Chất lượng cao nhất của video, tối đa 4K. Tệp có thể lớn |
| MP4 1440p, 1080p, 720p, 480p | Nếu không có chất lượng này, ứng dụng lấy mức gần nhất bên dưới và báo cho bạn |
| MP3 320 hoặc 192 kbps | Phát được ở mọi nơi |
| M4A | Nhẹ hơn MP3 với cùng chất lượng |
| WAV | Tệp lớn, để chỉnh sửa. Không cải thiện âm thanh gốc |

| Chuyển đổi | Định dạng |
|---|---|
| Từ | MP4, MKV, WEBM, AVI, MOV, MP3, M4A, WAV, FLAC, OGG, OPUS |
| Sang | MP3, MP4, WAV, M4A, AVI, MKV, WEBM, OGG, FLAC |

## Khắc phục sự cố

| Sự cố | Cách xử lý |
|---|---|
| YouTube yêu cầu đăng nhập, hoặc nghĩ bạn là bot | Ở **Cài đặt**, **YouTube**, bật **Dùng đăng nhập của trình duyệt** và chọn trình duyệt bạn đã đăng nhập. Firefox đáng tin cậy nhất |
| Không đọc được đăng nhập của trình duyệt | Đóng hẳn trình duyệt, hoặc chọn Firefox hay tệp cookies.txt |
| Tải bị lỗi | Thử lại. Sau đó ở **Cài đặt**, **Cập nhật**, nhấp **Kiểm tra ngay** và khởi động lại ứng dụng |
| Video không phát được hoặc không có tiếng | Trình phát của bạn không biết định dạng này. Mở bằng [VLC](https://www.videolan.org), hoặc chuyển sang MP4 trong ứng dụng. Với các video sau, hãy bật **Phát được mọi nơi** trong Cài đặt |
| Liên kết Spotify không hoạt động | Kiểm tra khóa ở **Cài đặt**, **Spotify** |
| Nút của tiện ích không xuất hiện | Tải lại trang. Rồi kiểm tra nút đã bật chưa bằng cách nhấp biểu tượng MediaGrabber trong trình duyệt |
| Tiện ích báo ứng dụng không trả lời | Mở ứng dụng, vào **Cài đặt**, **Tiện ích trình duyệt**, và nhấp **Cài đặt** lần nữa |
| Điện thoại không mở được trang | Kết nối hai thiết bị vào cùng mạng Wi-Fi, và cho phép MediaGrabber nếu Tường lửa Windows hỏi |

Nếu vẫn còn sự cố, hãy [báo cho chúng tôi](#báo-sự-cố).

## Quyền riêng tư và bảo mật

MediaGrabber không thu thập gì: không tài khoản, không thống kê, không quảng cáo. Ứng dụng chỉ liên hệ các dịch vụ sau:

| Dịch vụ | Để làm gì | Khi nào |
|---|---|---|
| Trang của video | Để tải video | Khi bạn dán liên kết |
| YouTube | Để tìm kiếm, và tìm nhạc từ Spotify và Deezer | Khi bạn tìm hoặc tải |
| GitHub | Để tìm bản cập nhật | Mỗi lần mở ứng dụng, có thể tắt |
| Spotify, Deezer | Để đọc tên các bài trong album hoặc danh sách phát | Với liên kết của họ |
| [LRCLIB](https://lrclib.net) | Để tìm lời bài hát, theo nghệ sĩ và tên bài | Với nhạc, có thể tắt |
| [SponsorBlock](https://sponsor.ajay.app) | Để biết các đoạn được tài trợ | Chỉ khi bạn bật |

### Nơi lưu trữ

| Máy tính | Cài đặt, lịch sử và nhật ký |
|---|---|
| Windows | `%APPDATA%\MediaGrabber` |
| Mac | `~/Library/Application Support/MediaGrabber` |

Khóa Spotify của bạn nằm trong thư mục này và chỉ dùng với Spotify. Trên Windows khóa được mã hóa, trên Mac thì không.

## Câu hỏi

<details>
<summary>Có thật sự miễn phí không?</summary>

Có. Không có bản trả phí, quảng cáo hay lời kêu gọi quyên góp trong ứng dụng.

</details>

<details>
<summary>Có hợp pháp không?</summary>

Ứng dụng là một công cụ. Quan trọng là bạn tải gì: video của chính bạn, nội dung tự do hoặc nội dung bạn được phép lưu thì không sao. Luật bản quyền và điều khoản của từng trang vẫn áp dụng, và khác nhau tùy quốc gia.

</details>

<details>
<summary>Vì sao phần mềm diệt virus hoặc Windows cảnh báo?</summary>

Vì ứng dụng chưa được ký và chưa nhiều người tải. Bạn có thể đọc toàn bộ mã ở đây, tự dựng ứng dụng, hoặc so sánh mã SHA-256 của tệp với mã trên trang phát hành.

</details>

<details>
<summary>Có phiên bản cho Android, iPhone hay Linux không?</summary>

Với Linux thì có: hiện có [bản thử nghiệm (beta)](https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta). Với Android và iPhone thì không.

</details>

<details>
<summary>Có thể dùng nhiều ngôn ngữ, hoặc đổi sau không?</summary>

Có. Nhấp hai chữ cái ở góc dưới bên trái cửa sổ, kể cả khi đang tải.

</details>

## Dành cho nhà phát triển

Ứng dụng viết bằng Python. Cửa sổ hiện một trang web cục bộ, qua [pywebview](https://pywebview.flowrl.com), trao đổi với bộ máy.

```mermaid
flowchart LR
  E[Tiện ích trình duyệt] -->|liên kết| M
  P[Giao diện<br>HTML, CSS, JavaScript] <--> M[Bộ máy<br>Python]
  M --> Y[yt-dlp và Deno]
  M --> S[spotDL]
  M --> F[FFmpeg]
```

### Chạy từ mã nguồn

Bạn cần Windows 10 hoặc 11 và Python 3.10 trở lên.

```
git clone https://github.com/TGGSIO/MediaGrabber.git
cd MediaGrabber
python -m pip install -r requirements.txt
python download_ffmpeg.py
python download_spotdl.py
python download_deno.py
python mediagrabber.py
```

Trên Mac, dùng `python3`, và chạy `download_mac.py` thay cho ba tập lệnh `download_`.

### Dựng trình cài đặt

| Lệnh | Kết quả |
|---|---|
| `build.bat` | Ứng dụng Windows, trong `dist\MediaGrabber\` |
| `build_installer.bat` | Trình cài đặt Windows, trong `installer_output\` (cần [Inno Setup](https://jrsoftware.org/isinfo.php)) |
| `bash build_mac.sh` | Ứng dụng Mac và tệp `.dmg`, trên máy Mac |
| `python build_extension.py` | Các tệp của tiện ích |

### Kiểm thử

`lancer_tests.bat` chạy hơn 500 bước kiểm tra: giao diện, hàng chờ, ngôn ngữ, chuyển đổi, cập nhật và tải thật từ YouTube. Nó dùng thư mục tạm, nên cài đặt và lịch sử của bạn không bị đụng đến. Cần kết nối internet.

Phiên bản Mac được dựng và kiểm thử trên máy Mac của GitHub, bởi `.github/workflows/mac.yml`.

### Cấu trúc dự án

```
mediagrabber.py             điểm khởi động
mediagrabber_app/           lưu trữ, cập nhật, lời bài hát, chia sẻ
mediagrabber_app/langues/   bản dịch
mediagrabber_app/engine/    tải xuống, chuyển đổi, lịch sử, cài đặt
mediagrabber_app/window/    cửa sổ (Windows và Mac)
mediagrabber_app/web/       giao diện
extension/                  tiện ích trình duyệt
installateur/               văn bản trình cài đặt cho các ngôn ngữ Inno Setup không có
tests/                      kiểm thử tự động
```

### Thêm một ngôn ngữ

1. Sao chép `mediagrabber_app/langues/es.py` và dịch các văn bản.
2. Thêm ngôn ngữ vào `LANGUAGES` và `_MORE` trong `mediagrabber_app/i18n.py`, vào `LOCALES` trong `mediagrabber_app/web/js/base.js`, và vào `LANGUAGES` trong `gen_build_files.py`.
3. Dịch `extension/_locales/en/messages.json` trong một thư mục mới.
4. Chạy `python tests/test_app.py`: nó chỉ ra các văn bản còn thiếu.

## Báo sự cố

Mở một [báo cáo](https://github.com/TGGSIO/MediaGrabber/issues) và ghi rõ:

- phiên bản MediaGrabber và phiên bản Windows hoặc macOS;
- bạn đã làm gì, và liên kết nếu không riêng tư;
- báo cáo lỗi: **Cài đặt**, **Trợ giúp**, **Báo cáo lỗi**, **Sao chép**.

Hãy đọc báo cáo trước khi đăng: nó chứa hoạt động gần nhất của ứng dụng, kể cả liên kết. Đừng bao giờ đăng khóa Spotify hay tệp cookies.txt.

Chúng tôi cũng hoan nghênh việc sửa bản dịch: chưa có người bản ngữ nào rà soát.

## Ghi công

| Dự án | Vai trò | Giấy phép |
|---|---|---|
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Tải xuống | Unlicense |
| [FFmpeg](https://ffmpeg.org) | Chuyển đổi và đoạn cắt | GPL |
| [spotDL](https://github.com/spotDL/spotify-downloader) | Liên kết Spotify | MIT |
| [Deno](https://deno.com) | Giúp yt-dlp với YouTube | MIT |
| [pywebview](https://pywebview.flowrl.com) | Cửa sổ | BSD |
| [LRCLIB](https://lrclib.net) | Lời bài hát | Dịch vụ miễn phí |
| [SponsorBlock](https://sponsor.ajay.app) | Đoạn được tài trợ | CC BY-NC-SA 4.0 |
| [Inter](https://rsms.me/inter/) | Phông chữ | OFL |

## Giấy phép và thông tin pháp lý

MediaGrabber được phát hành theo [giấy phép MIT](../LICENSE).

Chỉ tải nội dung bạn có quyền tải. Hãy tôn trọng luật bản quyền và điều khoản dịch vụ của từng trang. MediaGrabber không liên kết với các trang và thương hiệu được nhắc đến ở đây. Các video trong hình là ví dụ hư cấu.
