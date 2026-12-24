<img src="docs/logo.png" alt="Logo do MediaGrabber" width="96">

# MediaGrabber

[English](README.md) | [Français](README.fr.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Italiano](README.it.md) | **Português**

MediaGrabber é um aplicativo para Windows que baixa e converte vídeo e áudio.
Funciona com YouTube, Spotify, Deezer, TikTok, Twitch e mais de 1000 outros sites suportados pelo yt-dlp.

![Aba Download](docs/screenshots/01_download.png)

## Baixar

Baixe o instalador para Windows na [página de Releases](https://github.com/TGGSIO/MediaGrabber/releases/latest).
Execute `MediaGrabber_Setup_v2.6.exe` e siga os passos. Não precisa de direitos de administrador.

O instalador não é assinado, então o Windows pode mostrar um aviso na primeira vez. Clique em "Mais informações" e depois em "Executar assim mesmo".

O app usa o WebView2, um componente gratuito da Microsoft já presente no Windows 11 e em quase todos os PCs com Windows 10. Se faltar, o app abre a página para baixá-lo.

## Funcionalidades

- Baixar vídeo (MP4, até 2K) ou áudio (MP3, WAV, M4A).
- Buscar no YouTube pelo nome, ou colar um link.
- Baixar playlists e álbuns. Em uma playlist do YouTube, você pode marcar só as faixas que quiser.
- Fila de downloads, mantida quando você fecha o app.
- Cortar um ou vários trechos de um vídeo: arrastando sobre as imagens, por capítulo ou digitando os tempos.
- Links do Spotify e do Deezer: cada faixa é encontrada e baixada do YouTube Music.
- Converter arquivos locais, um por vez ou em lote.
- Histórico de downloads com busca e filtros.
- Remover as partes patrocinadas dos vídeos do YouTube (opcional, com [SponsorBlock](https://sponsor.ajay.app)).
- Pausar um download e retomá-lo mais tarde, mesmo depois de fechar a app.
- Escolher o idioma do som quando um vídeo tem vários.
- Gravar uma transmissão em direto e parar quando quiseres: o vídeo fica guardado.
- Extensão para o navegador: um botão nos vídeos envia-os para a app.
- Letras sincronizadas, arrastar e soltar, detecção da área de transferência.
- Enviar um arquivo baixado para o celular (mesma rede Wi-Fi) com um QR code.
- Interface em francês e inglês, modo escuro e modo claro.
- O app e o yt-dlp se atualizam sozinhos.

## Como usar

1. Copie o link de um vídeo e cole na aba Download, ou digite um título e pressione Enter. O app mostra o título, a duração e as qualidades disponíveis.
2. Escolha um formato e uma pasta de destino. Para guardar só uma parte do vídeo, ative "Keep only a clip" e indique o início e o fim.
3. Clique em Download. Ou clique em "Add to queue" para adicionar vários links e baixá-los um após o outro.
4. No fim, clique em "Open folder", ou em "Send to phone" para obter um QR code.

![Escolha de um trecho](docs/screenshots/07_clip.png)

![Download concluído](docs/screenshots/02_download_done.png)

As outras abas:

- **Convert**: escolha um arquivo ou uma pasta inteira, o formato de saída e clique em Convert.
- **History**: encontre downloads anteriores, baixe de novo ou exporte a lista em CSV.
- **Settings**: chave do Spotify, cookies do navegador para o YouTube, limite de velocidade, tema e mais.

| Histórico | Configurações |
|---|---|
| ![Aba History](docs/screenshots/04_history.png) | ![Aba Settings](docs/screenshots/05_settings.png) |

| Converter | Modo escuro |
|---|---|
| ![Aba Convert](docs/screenshots/03_convert.png) | ![Modo escuro](docs/screenshots/06_dark_mode.png) |

A interface do app está disponível em inglês e francês.
Os vídeos mostrados nas capturas são exemplos inventados.

## Extensão para o navegador

Para Chrome, Edge e Brave. Na app, abre Settings, "Browser extension", clica em Install e segue os quatro passos.
Depois aparece um botão de download ao passares o rato por um vídeo do YouTube, Twitch, TikTok, X, Instagram, Vimeo e outros. O clique direito num link também funciona.
A extensão só passa o link à app no teu computador. Não envia nada pela internet e não abre nenhuma porta.

## Executar a partir do código-fonte

Você precisa do Windows 10 ou 11 e do Python 3.10 ou mais recente.

```
git clone https://github.com/TGGSIO/MediaGrabber.git
cd MediaGrabber
python -m pip install -r requirements.txt
python download_ffmpeg.py
python download_spotdl.py
python download_deno.py
python mediagrabber.py
```

A chave do Spotify é guardada criptografada no seu computador (Windows DPAPI), nunca na pasta do projeto.

## Criar o instalador

- `build.bat` cria o app em `dist\MediaGrabber\`.
- `build_installer.bat` cria o instalador em `installer_output\` (usa o Inno Setup).

## Testes

Execute `lancer_tests.bat`. Ele verifica a interface, a fila de downloads, a criptografia, a atualização automática do yt-dlp e downloads reais do YouTube (mais de 400 verificações). Ele usa uma configuração temporária, então suas configurações e seu histórico reais não são alterados. É preciso conexão com a internet.

## Estrutura do projeto

```
mediagrabber.py            ponto de entrada
mediagrabber_app/          código do app (Deezer, armazenamento, traduções)
mediagrabber_app/engine/   downloads, conversão, histórico, configurações
mediagrabber_app/window/   a janela do Windows
mediagrabber_app/web/      a interface (HTML, CSS, JavaScript)
extension/                 a extensão para o navegador
tests/                     testes automáticos
docs/screenshots/          imagens deste README
```

## Aviso

Baixe apenas conteúdo que você tem o direito de baixar. Respeite os termos de uso de cada site e os direitos autorais.

## Licença

MIT. Veja [LICENSE](LICENSE).
