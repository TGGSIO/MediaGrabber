<p align="center"><img src="logo.png" width="120" alt=""></p>

<h1 align="center">MediaGrabber</h1>

<p align="center">YouTube, Spotify, TikTok, Twitch 등 1,000개가 넘는 사이트에서 동영상과 음악을 다운로드하세요.<br>Windows, Mac, Linux(베타)용 무료 앱. 광고도 계정도 없습니다.</p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/ko/button-windows.svg" height="46" alt="Windows용 다운로드"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/ko/button-mac.svg" height="46" alt="Mac용 다운로드"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta"><img src="images/ko/button-linux.svg" height="46" alt="Linux용 다운로드"></a>
</p>

<p align="center"><a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.0-rust-beta">Windows용 Rust 버전(베타)</a></p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="https://img.shields.io/github/v/release/TGGSIO/MediaGrabber?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=%EB%B2%84%EC%A0%84" alt="버전"></a>
  <a href="../LICENSE"><img src="https://img.shields.io/badge/_-MIT-0071e3?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=%EB%9D%BC%EC%9D%B4%EC%84%A0%EC%8A%A4" alt="라이선스 MIT"></a>
</p>

<p align="center"><a href="../README.md">English</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a> · <a href="README.de.md">Deutsch</a> · <a href="README.it.md">Italiano</a> · <a href="README.pt.md">Português</a> · <a href="README.nl.md">Nederlands</a> · <a href="README.pl.md">Polski</a> · <a href="README.tr.md">Türkçe</a> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <a href="README.ar.md">العربية</a>‎ · <a href="README.fa.md">فارسی</a>‎ · <a href="README.ur.md">اردو</a>‎ · <a href="README.hi.md">हिन्दी</a> · <a href="README.bn.md">বাংলা</a> · <a href="README.ta.md">தமிழ்</a> · <a href="README.zh.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <b>한국어</b> · <a href="README.vi.md">Tiếng Việt</a> · <a href="README.th.md">ไทย</a> · <a href="README.id.md">Bahasa Indonesia</a> · <a href="README.tl.md">Filipino</a> · <a href="README.sw.md">Kiswahili</a></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/ko/demo-dark.webp">
    <img src="images/ko/demo-light.webp" width="820" alt="링크를 붙여넣고 동영상을 다운로드하는 모습">
  </picture>
</p>

## 목차

- [개요](#개요)
- [기능](#기능)
- [지원 사이트](#지원-사이트)
- [설치](#설치)
- [사용 설명서](#사용-설명서)
- [브라우저 확장 프로그램](#브라우저-확장-프로그램)
- [Spotify와 Deezer](#spotify와-deezer)
- [설정](#설정)
- [형식](#형식)
- [문제 해결](#문제-해결)
- [개인정보와 보안](#개인정보와-보안)
- [질문](#질문)
- [개발자 안내](#개발자-안내)
- [문제 신고](#문제-신고)
- [감사의 말](#감사의-말)
- [라이선스와 법적 고지](#라이선스와-법적-고지)

## 개요

MediaGrabber는 동영상과 음악을 컴퓨터에 저장하는 데스크톱 앱입니다. 링크를 붙여넣거나 제목을 입력하고, 형식을 고른 뒤 다운로드를 누르세요. 모든 작업이 창 하나에서 이루어지며, 명령줄도 추가 설치도 필요 없습니다.

웹 다운로드의 대표 도구인 [yt-dlp](https://github.com/yt-dlp/yt-dlp)를 사용하며, 스스로 최신 상태로 유지합니다. 그래서 1,000개가 넘는 사이트에서 작동합니다.

- **간단함**: 링크 하나, 버튼 하나, 파일 하나. 나머지는 모두 선택 사항입니다.
- **무료 공개**: 광고도, 계정도, 유료 버전도 없습니다. 모든 코드가 여기에 있습니다.
- **비공개**: 아무것도 수집하지 않습니다. 기록과 설정은 내 컴퓨터에만 남습니다.
- **25개 언어**: 한국어와 영어부터 아랍어, 힌디어, 중국어, 일본어까지. 전체 목록은 이 페이지 맨 위에 있습니다.

### 2.7 버전의 새로운 기능

- **자막**이 이제 옆의 파일뿐 아니라 동영상 안에도 들어갑니다.
- 다운로드하기 전에 **10초 동안 들어볼** 수 있습니다.
- 동영상의 **미리보기 이미지**가 폴더에 표시됩니다.
- 디스크 공간이 부족하면 **시작하기 전에 알려** 줍니다.
- 모두 끝나면 컴퓨터를 **끌** 수 있습니다.
- 설정의 **새 옵션**: 어디서나 재생, 모든 노래를 같은 음량으로, 챕터 유지, 노래 정보 수정, 절전 모드 방지, 그리고 컴퓨터를 따라가는 밝은 테마 또는 어두운 테마.

버전별 변경 내용은 [릴리스 페이지](https://github.com/TGGSIO/MediaGrabber/releases/latest)에 있습니다.

## 기능

| 다운로드 | |
|---|---|
| 동영상 | MP4, 480p부터 동영상의 최고 화질까지, 최대 4K |
| 오디오 | MP3(320 또는 192 kbps), WAV 또는 M4A, 제목, 아티스트, 커버 포함 |
| 검색 | 제목을 입력하고 YouTube 결과에서 동영상을 고르세요 |
| 재생목록과 앨범 | 한꺼번에 모두, 또는 체크한 곡만 전용 폴더에 저장 |
| 클립 | 동영상의 한 부분 또는 여러 부분을 저장. 끌어서, 챕터로, 시간으로 선택 |
| 라이브 방송 | 녹화하고 원할 때 중지 |
| 음성 언어 | 더빙판 또는 원본 선택 |
| 자막 | 선택한 언어로, 동영상 안과 옆의 파일에 저장 |
| 가사 | MP3에 추가하고 싱크 파일로도 저장 |
| 스폰서 구간 | 원하면 YouTube 동영상에서 잘라냄 |

| 정리 | |
|---|---|
| 대기열 | 앱을 닫아도 유지되며 일시정지, 이어받기, 재시도 가능 |
| 기록 | 검색, 필터, 다시 다운로드, 내보내기 |
| 변환 | 11가지 파일 형식 지원, 9가지 출력 형식, 폴더 전체를 한 번에 |
| 휴대폰 | QR 코드로 파일을 휴대폰에 보내기 |
| 브라우저 확장 프로그램 | Chrome, Edge, Brave의 동영상 위에 버튼 표시 |
| 모양 | 밝게, 어둡게 또는 자동, 세 가지 색상 |

## 지원 사이트

| 사이트 | 작동하는 것 |
|---|---|
| YouTube, YouTube Music | 동영상, Shorts, 재생목록, 앨범, 라이브 방송, 검색 |
| Spotify | 곡, 앨범, 재생목록, 무료 키 필요([방법](#spotify)) |
| Deezer | 곡, 앨범, 재생목록, 계정 불필요 |
| TikTok, Instagram, Facebook, X, Reddit | 공개 동영상 |
| Twitch | 라이브 방송, 지난 방송, 클립 |
| Vimeo, Dailymotion, Bilibili | 동영상 |
| 그 밖의 1,000개 이상 | [전체 목록](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) 보기 |

Spotify와 Deezer의 음악은 해당 서비스에서 가져오지 않습니다. 각 곡을 YouTube Music에서 찾아 그곳에서 다운로드합니다.

Netflix, Disney+, Prime Video 같은 보호된 서비스는 작동하지 않으며 앞으로도 마찬가지입니다. 사이트는 자주 바뀝니다. 작동이 멈추면 대개 yt-dlp 업데이트로 해결됩니다.

## 설치

| 컴퓨터 | 파일 | 필요한 것 |
|---|---|---|
| Windows | `MediaGrabber_Setup_v2.7.1.exe` | Windows 10 또는 11 |
| Apple 칩이 있는 Mac(M1 이상) | `MediaGrabber_v2.7.1_Mac_Apple.dmg` | macOS 13 이상 |
| Intel 프로세서가 있는 Mac | `MediaGrabber_v2.7.1_Mac_Intel.dmg` | macOS 12 이상 |

모든 파일은 [릴리스 페이지](https://github.com/TGGSIO/MediaGrabber/releases/latest)에 있습니다.

Intel 프로세서가 있는 Mac에서는 Spotify 링크가 작동하지 않습니다.

### Windows

1. 파일을 다운로드해 실행합니다.
2. 언어를 고릅니다. 앱도 같은 언어를 사용합니다.
3. 단계를 따라갑니다. 관리자 권한은 필요 없습니다.

> **"Windows의 PC 보호"가 나타나나요?** 정상입니다. 인증서는 매년 비용이 들기 때문에 설치 프로그램에 서명이 없습니다. "추가 정보"를 누른 다음 "실행"을 누르세요.

앱은 Microsoft의 무료 구성 요소인 WebView2를 사용합니다. Windows 11과 대부분의 Windows 10 PC에 이미 있습니다. 없으면 앱이 다운로드 페이지를 엽니다.

### Mac

1. 어떤 Mac인지 확인합니다. Apple 메뉴, "이 Mac에 관하여".
2. 맞는 파일을 다운로드해 엽니다.
3. MediaGrabber를 응용 프로그램으로 끌어다 놓은 뒤 거기서 엽니다.
4. 앱에 Apple 서명이 없어 처음에는 macOS가 차단합니다. 시스템 설정, "개인정보 보호 및 보안"을 열고 아래로 내려 "그래도 열기"를 누르세요.

앱은 프랑스어로 시작합니다. 바꾸려면 왼쪽 아래의 **FR** 표시를 누르고 언어를 고르세요.

### 다운로드한 파일 확인

각 파일의 SHA-256 값은 릴리스 페이지에 있습니다. 내 파일과 비교하려면:

```powershell
Get-FileHash .\MediaGrabber_Setup_v2.7.1.exe
```

```bash
shasum -a 256 MediaGrabber_v2.7.1_Mac_Apple.dmg
```

### 업데이트

앱을 열 때마다 새 버전을 찾습니다. **나중에** 버튼을 누르면 그 버전은 일주일 동안 다시 알리지 않습니다. Windows에서는 **설치** 버튼을 누르면 앱이 닫히고 업데이트된 뒤 다시 열립니다. Mac에서는 다운로드 페이지가 열립니다. 설정과 기록은 그대로 유지됩니다.

다운로드 엔진인 yt-dlp는 백그라운드에서 스스로 업데이트됩니다.

### 제거

- **Windows**: 설정, "앱", "설치된 앱", MediaGrabber, "제거".
- **Mac**: MediaGrabber를 응용 프로그램에서 휴지통으로 끌어다 놓습니다.

다운로드한 파일은 그대로 남습니다. 설정과 기록도 남습니다. 지우려면 [저장 위치](#저장-위치)에 나온 폴더를 삭제하세요.

## 사용 설명서

### 동영상이나 음악 다운로드

1. 브라우저에서 동영상 링크를 복사합니다.
2. **다운로드** 탭에서 **붙여넣기** 버튼을 누릅니다. 앱이 제목, 길이, 선택 가능한 화질을 보여 줍니다.
3. 동영상 또는 오디오를 고른 뒤 화질을 고릅니다. 앱이 선택을 기억합니다.
4. **저장 위치** 줄에서 폴더를 확인합니다. 기본값은 다운로드 폴더입니다.
5. **다운로드** 버튼을 누릅니다. 끝나면 **폴더 열기** 버튼으로 파일이 있는 곳을 열 수 있습니다.

이미 다운로드한 링크라면 앱이 알려 주고 폴더를 보여 줍니다.

### 링크 없이 검색

링크를 붙여넣는 곳에 제목을 입력하고 Enter를 누르세요. 결과를 눌러 형식을 고릅니다.

<p align="center"><img src="images/ko/search.webp" width="760" alt="제목 검색 결과"></p>

### 재생목록과 앨범

재생목록 링크를 붙여넣습니다. 기본적으로 재생목록 이름의 폴더에 전부 다운로드됩니다. YouTube 재생목록에서는 **고르기** 버튼을 눌러 원하는 곡만 체크할 수 있습니다.

나중에 같은 재생목록을 다시 다운로드하면 새 곡만 추가됩니다.

<p align="center"><img src="images/ko/playlist.webp" width="760" alt="재생목록에서 곡 고르기"></p>

### 일부만 저장

1. **일부만 저장** 옵션을 켭니다.
2. 시작과 끝을 입력합니다. 예: `80`, `1:20`, `1:02:03`. 또는 **화면** 버튼을 누르고 동영상 장면 위에서 끕니다. 챕터가 있는 동영상이면 챕터를 고를 수도 있습니다.
3. 두 번째 클립을 만들려면 **구간 하나 더 추가** 버튼을 누르세요. 클립마다 별도의 파일이 됩니다.

<p align="center"><img src="images/ko/clip.webp" width="760" alt="동영상 장면 위에서 끌어 클립 고르기"></p>

### 대기열, 일시정지, 이어받기

**대기열에 추가** 버튼으로 여러 다운로드를 준비한 뒤 **모두 다운로드** 버튼을 누르세요. **링크 목록 가져오기** 버튼으로 한 줄에 링크 하나씩 적힌 텍스트 파일을 추가할 수도 있습니다.

일시정지 버튼은 이미 받은 부분을 잃지 않고 다운로드를 멈춥니다. 앱을 닫아도 대기열이 유지되므로 다음 날 이어서 할 수 있습니다. **실패한 항목 다시 시도** 버튼은 실패한 것을 모두 다시 시작합니다.

클립과 라이브 방송은 일시정지할 수 없습니다.

다운로드 중에 **완료되면 컴퓨터 끄기** 옵션을 켤 수 있습니다. 그 후 1분 동안 취소할 수 있습니다. 앱은 이 선택을 기억하지 않습니다.

<p align="center"><img src="images/ko/queue.webp" width="760" alt="어두운 모드의 다운로드 대기열"></p>

### 라이브 방송과 음성 언어

- **라이브 방송**: 링크를 붙여넣고 **라이브 녹화** 버튼을 누르세요. 원할 때 **중지하고 저장** 버튼을 누르면 동영상이 저장됩니다.
- **음성 언어**: 동영상에 언어가 여러 개 있으면 **음성 언어** 줄이 나타납니다. 기본값은 원본입니다.

### 파일 변환

**변환** 탭에 파일이나 폴더 전체를 놓고 형식을 고른 뒤 **변환** 버튼을 누르세요. 원본 파일은 바뀌지 않습니다.

대상 폴더에 이름이 같은 파일이 이미 있으면 그대로 둡니다. 새 파일에는 ‘제목 (2)’처럼 번호가 붙습니다. 파일을 절대 덮어쓰지 않습니다.

<p align="center"><img src="images/ko/convert.webp" width="760" alt="파일 네 개가 있는 변환 탭"></p>

### 기록

**기록** 탭에는 다운로드 목록이 남습니다. 검색하고, 종류나 사이트로 거르고, 폴더를 열고, 다시 다운로드하고, Excel에서 열리는 CSV 파일로 모두 내보낼 수 있습니다. 기록을 지워도 파일은 삭제되지 않습니다.

<p align="center"><img src="images/ko/history.webp" width="760" alt="기록 탭"></p>

### 휴대폰으로 보내기

다운로드가 끝나면 **휴대폰으로 보내기** 버튼을 누르고 휴대폰으로 코드를 스캔하세요. 두 기기가 같은 Wi-Fi에 있어야 합니다. 방금 다운로드한 파일만, 추측하기 어려운 주소로, **공유 중지** 버튼을 누를 때까지 접근할 수 있습니다.

<p align="center"><img src="images/ko/phone.webp" width="760" alt="다운로드 후 표시되는 QR 코드"></p>

### 단축키

| 동작 | 방법 |
|---|---|
| 검색 또는 확인 | Enter |
| 링크 지우기, 메뉴 닫기 | Esc |
| 클립의 시작이나 끝을 1초 옮기기 | 위아래 화살표 또는 마우스 휠 |
| 10초 옮기기 | Shift와 화살표 |
| 링크 추가 | 링크나 텍스트 파일을 창에 놓기 |
| 파일 변환 | 동영상, 음악 또는 폴더를 창에 놓기 |

## 브라우저 확장 프로그램

확장 프로그램은 브라우저에 추가되는 작은 버튼입니다. 2.6 버전부터 앱에 포함되어 있습니다.

YouTube, Twitch, TikTok, X, Instagram, Facebook, Reddit, Vimeo, Dailymotion, Bilibili의 동영상 위에 마우스를 올리면 버튼이 나타납니다. 클릭 한 번으로 동영상을 MediaGrabber에 보내며, 앱이 닫혀 있으면 스스로 열립니다.

<p align="center"><img src="images/ko/extension.webp" width="760" alt="동영상 위의 확장 프로그램 버튼"></p>

Chrome, Edge, Brave에 **설치하려면**:

1. 앱에서 **설정**, **브라우저 확장 프로그램** 항목을 열고 **설치** 버튼을 누릅니다. "Extension MediaGrabber" 폴더가 있는 창이 열립니다.
2. 브라우저 주소창에 `chrome://extensions` 주소를 입력합니다.
3. 그 페이지에서 "개발자 모드"를 켭니다.
4. 폴더를 페이지 위로 끌어다 놓습니다.
5. YouTube 등에서 동영상을 열고 마우스를 올리세요. 왼쪽 위에 버튼이 나타납니다.

<p align="center"><img src="images/ko/extension-install.webp" width="760" alt="확장 프로그램 설치: 설정의 버튼, 그다음 브라우저 페이지로 끌어다 놓은 폴더"></p>

**다른 두 가지 사용법:**

- 링크나 페이지를 마우스 오른쪽 버튼으로 누른 뒤 **MediaGrabber로 다운로드** 항목을 고릅니다.
- 브라우저 도구 모음의 MediaGrabber 아이콘을 누릅니다. **MediaGrabber에서 열기** 버튼은 형식을 고르게 해 주고, **바로 다운로드** 버튼은 마지막 형식을 사용합니다. 거기서 동영상 위 버튼을 숨길 수도 있습니다.

확장 프로그램은 내 컴퓨터의 앱에만 링크를 전달합니다. 인터넷으로는 아무것도 보내지 않습니다.

## Spotify와 Deezer

### Spotify

Spotify는 무료 키를 요구합니다. 한 번만, 2분이면 만들 수 있습니다:

1. [Spotify 개발자 페이지](https://developer.spotify.com/dashboard)를 열고 로그인합니다.
2. "Create app"을 누르고 이름을 정합니다. 예: MediaGrabber.
3. "Redirect URI"에 다음을 입력합니다: `http://localhost:8888/callback`
4. Client ID와 Client Secret을 **설정**, **Spotify** 항목에 복사합니다.

그런 다음 곡, 앨범 또는 재생목록의 링크를 붙여넣으세요. 음악은 커버가 포함된 MP3로 저장됩니다. Mac에서 Spotify 링크를 쓰려면 Apple 칩이 필요합니다.

### Deezer

설정할 것이 없습니다. 곡, 앨범 또는 재생목록의 링크를 붙여넣으세요. 찾지 못한 곡이 있으면 앱이 같은 폴더의 텍스트 파일에 적어 둡니다.

## 설정

<p align="center"><img src="images/ko/settings.webp" width="760" alt="설정 탭"></p>

| 항목 | 하는 일 | 처음 값 |
|---|---|---|
| **테마**, **색상** | 밝게, 어둡게 또는 컴퓨터와 같게; 파란색, 초록색 또는 남색 | 어둡게, 파란색 |
| **언어** | 앱의 언어 | 설치할 때 고른 언어 |
| **최고 속도** | 다운로드 속도를 1에서 20 MB/s로 제한 | 제한 없음 |
| **재생목록: 새 곡만** | 이미 있는 곡은 건너뜀 | 켜짐 |
| **복사한 링크 제안** | 링크를 복사하는 즉시 다운로드를 제안 | 켜짐(Mac: 꺼짐) |
| **절전 모드 방지** | 다운로드 중에는 컴퓨터가 잠들지 않습니다. 화면은 꺼질 수 있습니다 | 꺼짐 |
| **어디서나 재생** | iPhone, TV, 오래된 기기용입니다. 대부분 최대 1080p입니다 | 꺼짐 |
| **자막** | 공식 자막만 또는 자동 자막도 | 없음 |
| **자막 언어** | 25개 언어. 자막을 켜면 표시됨 | 앱의 언어 |
| **챕터 유지** | 챕터가 있는 동영상에서 원하는 부분으로 이동할 수 있습니다 | 꺼짐 |
| **스폰서 구간 잘라내기** | SponsorBlock에 신고된 스폰서 구간을 제거 | 꺼짐 |
| **음악에 가사 추가** | 각 곡의 가사를 찾음 | 켜짐 |
| **모든 노래를 같은 음량으로** | 너무 큰 노래는 줄이고 너무 작은 노래는 키웁니다 | 꺼짐 |
| **노래 정보 수정** | 완료되면 버튼으로 제목, 아티스트, 커버를 바꿀 수 있습니다 | 꺼짐 |
| **브라우저 로그인 사용** | 로그인이 필요한 동영상에 내 로그인 정보를 사용 | 없음 |
| **동시에 다운로드할 곡 수** | 동시에 다운로드하는 Deezer 곡 수, 1에서 10 | 3 |
| **자동으로 확인** | 앱과 yt-dlp의 새 버전을 찾음 | 켜짐 |

## 형식

| 다운로드 | 알아 두면 좋은 점 |
|---|---|
| MP4, 최고 화질 | 동영상의 가장 높은 화질, 최대 4K. 파일이 클 수 있습니다 |
| MP4 1440p, 1080p, 720p, 480p | 이 화질이 없으면 앱이 그 아래에서 가장 가까운 화질을 고르고 알려 줍니다 |
| MP3 320 또는 192 kbps | 어디서나 재생됩니다 |
| M4A | 같은 음질에서 MP3보다 가볍습니다 |
| WAV | 편집용 큰 파일. 원본 음질이 좋아지지는 않습니다 |

| 변환 | 형식 |
|---|---|
| 원본 | MP4, MKV, WEBM, AVI, MOV, MP3, M4A, WAV, FLAC, OGG, OPUS |
| 결과 | MP3, MP4, WAV, M4A, AVI, MKV, WEBM, OGG, FLAC |

## 문제 해결

| 문제 | 해결 방법 |
|---|---|
| YouTube가 로그인을 요구하거나 봇으로 여김 | **설정**, **YouTube** 항목에서 **브라우저 로그인 사용** 옵션을 켜고 로그인된 브라우저를 고르세요. Firefox가 가장 확실합니다 |
| 브라우저의 로그인 정보를 읽을 수 없음 | 브라우저를 완전히 닫거나, Firefox 또는 cookies.txt 파일을 고르세요 |
| 다운로드가 실패함 | 다시 시도하세요. 그런 다음 **설정**, **업데이트** 항목에서 **지금 확인** 버튼을 누르고 앱을 다시 시작하세요 |
| 동영상이 재생되지 않거나 소리가 없음 | 사용 중인 플레이어가 이 형식을 모릅니다. [VLC](https://www.videolan.org)로 열거나 앱에서 MP4로 변환하세요. 다음 동영상부터는 설정에서 **어디서나 재생** 옵션을 켜세요 |
| Spotify 링크가 작동하지 않음 | **설정**, **Spotify** 항목에서 키를 확인하세요 |
| 확장 프로그램 버튼이 나타나지 않음 | 페이지를 새로고침하세요. 그런 다음 브라우저의 MediaGrabber 아이콘을 눌러 버튼이 켜져 있는지 확인하세요 |
| 확장 프로그램이 앱이 응답하지 않는다고 함 | 앱을 열고 **설정**, **브라우저 확장 프로그램** 항목에서 **설치** 버튼을 다시 누르세요 |
| 휴대폰에서 페이지가 열리지 않음 | 두 기기를 같은 Wi-Fi에 연결하고, Windows 방화벽이 물으면 MediaGrabber를 허용하세요 |

문제가 계속되면 [알려 주세요](#문제-신고).

## 개인정보와 보안

MediaGrabber는 아무것도 수집하지 않습니다. 계정도, 통계도, 광고도 없습니다. 다음 서비스에만 연결합니다:

| 서비스 | 이유 | 시점 |
|---|---|---|
| 동영상이 있는 사이트 | 동영상을 다운로드하려고 | 링크를 붙여넣을 때 |
| YouTube | 검색하고, Spotify와 Deezer 음악을 찾으려고 | 검색하거나 다운로드할 때 |
| GitHub | 업데이트를 찾으려고 | 앱을 열 때마다, 끌 수 있음 |
| Spotify, Deezer | 앨범이나 재생목록의 제목을 읽으려고 | 해당 링크를 쓸 때 |
| [LRCLIB](https://lrclib.net) | 아티스트와 제목으로 가사를 찾으려고 | 음악일 때, 끌 수 있음 |
| [SponsorBlock](https://sponsor.ajay.app) | 스폰서 구간을 알려고 | 직접 켰을 때만 |

### 저장 위치

| 컴퓨터 | 설정, 기록, 로그 |
|---|---|
| Windows | `%APPDATA%\MediaGrabber` |
| Mac | `~/Library/Application Support/MediaGrabber` |

Spotify 키는 이 폴더에 보관되며 Spotify에만 사용됩니다. Windows에서는 암호화되지만 Mac에서는 그렇지 않습니다.

## 질문

<details>
<summary>정말 무료인가요?</summary>

네. 유료 버전도, 광고도, 앱 안의 기부 요청도 없습니다.

</details>

<details>
<summary>합법인가요?</summary>

앱은 도구입니다. 중요한 것은 무엇을 다운로드하느냐입니다. 내 동영상, 자유 콘텐츠, 저장이 허락된 콘텐츠는 괜찮습니다. 저작권법과 각 사이트의 약관은 그대로 적용되며 나라마다 다릅니다.

</details>

<details>
<summary>백신이나 Windows가 왜 경고를 표시하나요?</summary>

앱에 서명이 없고 아직 다운로드한 사람이 적기 때문입니다. 여기서 모든 코드를 읽거나, 직접 앱을 빌드하거나, 파일의 SHA-256 값을 릴리스 페이지의 값과 비교할 수 있습니다.

</details>

<details>
<summary>Android, iPhone, Linux 버전이 있나요?</summary>

Linux용은 있습니다. [테스트 버전(베타)](https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta)을 사용할 수 있습니다. Android와 iPhone용은 없습니다.

</details>

<details>
<summary>여러 언어를 쓰거나 나중에 바꿀 수 있나요?</summary>

네. 창 왼쪽 아래의 두 글자를 누르세요. 다운로드 중에도 됩니다.

</details>

## 개발자 안내

앱은 Python으로 작성되었습니다. 창은 [pywebview](https://pywebview.flowrl.com)를 통해 로컬 웹 페이지를 보여 주며, 이 페이지가 엔진과 통신합니다.

```mermaid
flowchart LR
  E[브라우저 확장 프로그램] -->|링크| M
  P[화면<br>HTML, CSS, JavaScript] <--> M[엔진<br>Python]
  M --> Y[yt-dlp와 Deno]
  M --> S[spotDL]
  M --> F[FFmpeg]
```

### 소스에서 실행

Windows 10 또는 11과 Python 3.10 이상이 필요합니다.

```
git clone https://github.com/TGGSIO/MediaGrabber.git
cd MediaGrabber
python -m pip install -r requirements.txt
python download_ffmpeg.py
python download_spotdl.py
python download_deno.py
python mediagrabber.py
```

Mac에서는 `python3` 명령을 쓰고, 세 개의 `download_` 스크립트 대신 `download_mac.py` 파일을 실행하세요.

### 설치 프로그램 만들기

| 명령 | 결과 |
|---|---|
| `build.bat` | Windows 앱, 위치는 `dist\MediaGrabber\` |
| `build_installer.bat` | Windows 설치 프로그램, 위치는 `installer_output\` ([Inno Setup](https://jrsoftware.org/isinfo.php) 필요) |
| `bash build_mac.sh` | Mac 앱과 `.dmg` 파일, Mac에서 실행 |
| `python build_extension.py` | 확장 프로그램 파일 |

### 테스트

`lancer_tests.bat` 파일은 500가지가 넘는 검사를 합니다: 화면, 대기열, 언어, 변환, 업데이트, 실제 YouTube 다운로드. 임시 폴더를 사용하므로 내 설정과 기록은 건드리지 않습니다. 인터넷 연결이 필요합니다.

Mac 버전은 `.github/workflows/mac.yml` 파일을 통해 GitHub의 Mac에서 빌드되고 테스트됩니다.

### 프로젝트 구성

```
mediagrabber.py             시작점
mediagrabber_app/           저장, 업데이트, 가사, 공유
mediagrabber_app/langues/   번역
mediagrabber_app/engine/    다운로드, 변환, 기록, 설정
mediagrabber_app/window/    창(Windows와 Mac)
mediagrabber_app/web/       화면
extension/                  브라우저 확장 프로그램
installateur/               Inno Setup에 없는 언어의 설치 프로그램 문구
tests/                      자동 테스트
```

### 언어 추가

1. `mediagrabber_app/langues/es.py` 파일을 복사해 문구를 번역합니다.
2. `mediagrabber_app/i18n.py` 파일의 `LANGUAGES`, `_MORE` 항목과 `mediagrabber_app/web/js/base.js` 파일의 `LOCALES` 항목, `gen_build_files.py` 파일의 `LANGUAGES` 항목에 언어를 추가합니다.
3. 새 폴더에서 `extension/_locales/en/messages.json` 파일을 번역합니다.
4. `python tests/test_app.py` 명령을 실행하면 빠진 문구를 알려 줍니다.

## 문제 신고

[이슈](https://github.com/TGGSIO/MediaGrabber/issues)를 열고 다음을 적어 주세요:

- MediaGrabber 버전과 Windows 또는 macOS 버전;
- 무엇을 했는지, 그리고 비공개가 아니라면 링크;
- 오류 보고서: **설정**, **도움말**, **오류 보고서**, **복사**.

게시하기 전에 보고서를 읽어 보세요. 링크를 포함해 앱의 최근 활동이 들어 있습니다. Spotify 키나 cookies.txt 파일은 절대 올리지 마세요.

번역 수정도 환영합니다. 아직 원어민의 검토를 받지 않았습니다.

## 감사의 말

| 프로젝트 | 역할 | 라이선스 |
|---|---|---|
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | 다운로드 | Unlicense |
| [FFmpeg](https://ffmpeg.org) | 변환과 클립 | GPL |
| [spotDL](https://github.com/spotDL/spotify-downloader) | Spotify 링크 | MIT |
| [Deno](https://deno.com) | YouTube에서 yt-dlp를 도움 | MIT |
| [pywebview](https://pywebview.flowrl.com) | 창 | BSD |
| [LRCLIB](https://lrclib.net) | 가사 | 무료 서비스 |
| [SponsorBlock](https://sponsor.ajay.app) | 스폰서 구간 | CC BY-NC-SA 4.0 |
| [Inter](https://rsms.me/inter/) | 글꼴 | OFL |

## 라이선스와 법적 고지

MediaGrabber는 [MIT 라이선스](../LICENSE)로 배포됩니다.

다운로드할 권리가 있는 콘텐츠만 다운로드하세요. 저작권법과 각 사이트의 이용 약관을 지켜 주세요. MediaGrabber는 여기에 언급된 사이트나 브랜드와 관련이 없습니다. 이미지 속 동영상은 가상의 예시입니다.
