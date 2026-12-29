<p align="center"><img src="logo.png" width="120" alt=""></p>

<h1 align="center">MediaGrabber</h1>

<p align="center">Baixe vídeos e músicas do YouTube, Spotify, TikTok, Twitch e de mais de 1.000 outros sites.<br>Um app gratuito para Windows, Mac e Linux (beta). Sem anúncios e sem conta.</p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/pt/button-windows.svg" height="46" alt="Baixar para Windows"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/pt/button-mac.svg" height="46" alt="Baixar para Mac"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta"><img src="images/pt/button-linux.svg" height="46" alt="Baixar para Linux"></a>
</p>

<p align="center"><a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.0-rust-beta">Versão em Rust para Windows (beta)</a></p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="https://img.shields.io/github/v/release/TGGSIO/MediaGrabber?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=vers%C3%A3o" alt="versão"></a>
  <a href="../LICENSE"><img src="https://img.shields.io/badge/_-MIT-0071e3?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=licen%C3%A7a" alt="licença MIT"></a>
</p>

<p align="center"><a href="../README.md">English</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a> · <a href="README.de.md">Deutsch</a> · <a href="README.it.md">Italiano</a> · <b>Português</b> · <a href="README.nl.md">Nederlands</a> · <a href="README.pl.md">Polski</a> · <a href="README.tr.md">Türkçe</a> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <a href="README.ar.md">العربية</a>‎ · <a href="README.fa.md">فارسی</a>‎ · <a href="README.ur.md">اردو</a>‎ · <a href="README.hi.md">हिन्दी</a> · <a href="README.bn.md">বাংলা</a> · <a href="README.ta.md">தமிழ்</a> · <a href="README.zh.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.vi.md">Tiếng Việt</a> · <a href="README.th.md">ไทย</a> · <a href="README.id.md">Bahasa Indonesia</a> · <a href="README.tl.md">Filipino</a> · <a href="README.sw.md">Kiswahili</a></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/pt/demo-dark.webp">
    <img src="images/pt/demo-light.webp" width="820" alt="Um link é colado e o vídeo é baixado">
  </picture>
</p>

## Sumário

- [Apresentação](#apresentação)
- [Funções](#funções)
- [Sites compatíveis](#sites-compatíveis)
- [Instalação](#instalação)
- [Guia de uso](#guia-de-uso)
- [Extensão para o navegador](#extensão-para-o-navegador)
- [Spotify e Deezer](#spotify-e-deezer)
- [Configurações](#configurações)
- [Formatos](#formatos)
- [Solução de problemas](#solução-de-problemas)
- [Privacidade e segurança](#privacidade-e-segurança)
- [Perguntas](#perguntas)
- [Para desenvolvedores](#para-desenvolvedores)
- [Relatar um problema](#relatar-um-problema)
- [Agradecimentos](#agradecimentos)
- [Licença e aviso legal](#licença-e-aviso-legal)

## Apresentação

O MediaGrabber é um aplicativo para computador que salva vídeos e músicas. Cole um link, ou digite um título, escolha o formato e clique em Baixar. Tudo acontece em uma única janela, sem linha de comando e sem mais nada para instalar.

Ele se apoia no [yt-dlp](https://github.com/yt-dlp/yt-dlp), a ferramenta de referência para baixar da web, e o mantém atualizado sozinho. É por isso que funciona com mais de 1.000 sites.

- **Simples**: um link, um botão, um arquivo. Todo o resto é opcional.
- **Gratuito e aberto**: sem anúncios, sem conta, sem versão paga. Todo o código está aqui.
- **Privado**: nada é coletado. Seu histórico e suas configurações ficam no seu computador.
- **25 idiomas**: do português e do inglês ao árabe, hindi, chinês e japonês. A lista completa está no topo desta página.

### Novidades da versão 2.7

- As **legendas** agora ficam dentro do vídeo, além do arquivo ao lado.
- Você pode **ouvir 10 segundos** antes de baixar.
- A **miniatura** do vídeo aparece na sua pasta.
- O app **avisa antes de começar** se não houver espaço suficiente no disco.
- Seu computador pode **desligar** quando tudo terminar.
- **Novas opções** nas Configurações: Compatível com tudo, Mesmo volume para todas as músicas, Manter os capítulos, Corrigir os dados das músicas, Impedir a suspensão, e um tema claro ou escuro que acompanha o computador.

A lista de mudanças de cada versão está na [página de versões](https://github.com/TGGSIO/MediaGrabber/releases/latest).

## Funções

| Baixar | |
|---|---|
| Vídeo | MP4, de 480p até a melhor qualidade oferecida pelo vídeo, até 4K |
| Áudio | MP3 (320 ou 192 kbps), WAV ou M4A, com título, artista e capa |
| Busca | Digite um título e escolha o vídeo nos resultados do YouTube |
| Playlists e álbuns | Tudo de uma vez, ou só as faixas marcadas, em uma pasta própria |
| Trechos | Guarde uma ou várias partes, escolhidas arrastando, por capítulo ou por tempo |
| Transmissões ao vivo | Grave e pare quando quiser |
| Idioma do áudio | Escolha a versão dublada ou a original |
| Legendas | No idioma que você escolher, dentro do vídeo e em um arquivo ao lado |
| Letras | Adicionadas ao MP3 e salvas em um arquivo sincronizado |
| Partes patrocinadas | Cortadas dos vídeos do YouTube, se você quiser |

| Organizar | |
|---|---|
| Fila | Guardada quando você fecha o app, com pausa, retomada e nova tentativa |
| Histórico | Busca, filtros, baixar de novo, exportar |
| Conversão | 11 tipos de arquivo aceitos, 9 formatos de saída, uma pasta inteira de uma vez |
| Celular | Envie o arquivo para o celular com um QR code |
| Extensão para o navegador | Um botão nos vídeos no Chrome, Edge e Brave |
| Aparência | Clara, escura ou automática, três cores |

## Sites compatíveis

| Site | O que funciona |
|---|---|
| YouTube, YouTube Music | Vídeos, Shorts, playlists, álbuns, transmissões ao vivo, busca |
| Spotify | Faixas, álbuns e playlists, com uma chave gratuita ([como fazer](#spotify)) |
| Deezer | Faixas, álbuns e playlists, sem conta |
| TikTok, Instagram, Facebook, X, Reddit | Vídeos públicos |
| Twitch | Transmissões ao vivo, transmissões anteriores e clipes |
| Vimeo, Dailymotion, Bilibili | Vídeos |
| Mais de 1.000 outros | Veja a [lista completa](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) |

As músicas do Spotify e do Deezer não são tiradas desses serviços: cada faixa é encontrada no YouTube Music e baixada de lá.

Serviços protegidos como Netflix, Disney+ ou Prime Video não funcionam, nem vão funcionar. Os sites também mudam com frequência: se um deles parar de funcionar, uma atualização do yt-dlp costuma resolver.

## Instalação

| Computador | Arquivo | Você precisa de |
|---|---|---|
| Windows | `MediaGrabber_Setup_v2.7.1.exe` | Windows 10 ou 11 |
| Mac com chip Apple (M1 ou mais recente) | `MediaGrabber_v2.7.1_Mac_Apple.dmg` | macOS 13 ou mais recente |
| Mac com processador Intel | `MediaGrabber_v2.7.1_Mac_Intel.dmg` | macOS 12 ou mais recente |

Todos os arquivos estão na [página de versões](https://github.com/TGGSIO/MediaGrabber/releases/latest).

Os links do Spotify não funcionam em um Mac com processador Intel.

### Windows

1. Baixe o arquivo e abra-o.
2. Escolha seu idioma: o app vai usar o mesmo.
3. Siga os passos. Não é preciso ser administrador.

> **"O Windows protegeu o computador"?** É normal: o instalador não é assinado, porque um certificado é pago todo ano. Clique em "Mais informações" e depois em "Executar assim mesmo".

O app usa o WebView2, um componente gratuito da Microsoft já presente no Windows 11 e na maioria dos PCs com Windows 10. Se ele faltar, o app abre a página de download.

### Mac

1. Veja qual é o seu Mac: menu Apple, "Sobre Este Mac".
2. Baixe o arquivo correspondente e abra-o.
3. Arraste o MediaGrabber para Aplicativos e abra-o a partir dessa pasta.
4. O macOS bloqueia na primeira vez, porque o app não é assinado pela Apple. Abra Ajustes do Sistema, "Privacidade e Segurança", role para baixo e clique em "Abrir Mesmo Assim".

O app começa em francês. Para mudar, clique em **FR** no canto inferior esquerdo e escolha seu idioma.

### Conferir o arquivo baixado

A impressão digital SHA-256 de cada arquivo está na página da versão. Para compará-la com a sua:

```powershell
Get-FileHash .\MediaGrabber_Setup_v2.7.1.exe
```

```bash
shasum -a 256 MediaGrabber_v2.7.1_Mac_Apple.dmg
```

### Atualizar

O app procura uma nova versão sempre que é aberto. Se você clicar em **Mais tarde**, ele não avisa mais sobre essa versão por uma semana. No Windows, clique em **Instalar**: ele fecha, se atualiza e abre de novo. No Mac, ele abre a página de download. Suas configurações e seu histórico são mantidos.

O yt-dlp, o motor de download, se atualiza sozinho em segundo plano.

### Desinstalar

- **Windows**: Configurações, "Aplicativos", "Aplicativos instalados", MediaGrabber, "Desinstalar".
- **Mac**: arraste o MediaGrabber de Aplicativos para o Lixo.

Seus arquivos baixados ficam onde estão. Suas configurações e seu histórico também: para apagá-los, exclua a pasta indicada em [Onde ficam seus dados](#onde-ficam-seus-dados).

## Guia de uso

### Baixar um vídeo ou uma música

1. Copie o link do vídeo no seu navegador.
2. Em **Baixar**, clique em **Colar**. O app mostra o título, a duração e as qualidades disponíveis.
3. Escolha vídeo ou áudio, depois a qualidade. O app lembra sua escolha.
4. Confira a pasta na linha **Salvar em**. No início, é a sua pasta Downloads.
5. Clique em **Baixar**. No fim, **Abrir a pasta** leva você até o arquivo.

Se você já baixou esse link, o app avisa e mostra a pasta.

### Buscar sem link

Digite um título no lugar do link e pressione Enter. Clique em um resultado para escolher o formato.

<p align="center"><img src="images/pt/search.webp" width="760" alt="Resultados da busca por um título"></p>

### Playlists e álbuns

Cole o link da playlist. No início, tudo é baixado, em uma pasta com o nome da playlist. Em uma playlist do YouTube, clique em **Escolher** para marcar só as faixas que você quer.

Se você baixar a mesma playlist de novo mais tarde, só as faixas novas são adicionadas.

<p align="center"><img src="images/pt/playlist.webp" width="760" alt="Escolha das faixas de uma playlist"></p>

### Guardar só um trecho

1. Ative **Manter só um trecho**.
2. Digite o início e o fim, por exemplo `80`, `1:20` ou `1:02:03`. Ou clique em **Imagens** e arraste sobre as imagens do vídeo. Se o vídeo tiver capítulos, você também pode escolher um.
3. Para um segundo trecho, clique em **Adicionar outro trecho**. Cada trecho vira um arquivo.

<p align="center"><img src="images/pt/clip.webp" width="760" alt="Escolha de um trecho arrastando sobre as imagens do vídeo"></p>

### Fila, pausa e retomada

Clique em **Adicionar à fila** para preparar vários downloads e depois em **Baixar tudo**. Você também pode clicar em **Importar uma lista de links** para adicionar um arquivo de texto com um link por linha.

O botão de pausa interrompe um download sem perder o que já chegou. A fila é guardada quando você fecha o app: dá para terminar no dia seguinte. **Tentar de novo os que falharam** reinicia tudo o que falhou.

Trechos e transmissões ao vivo não podem ser pausados.

Durante um download, você pode ativar **Desligar o computador ao terminar**. Depois, você tem um minuto para mudar de ideia. O app nunca guarda essa escolha.

<p align="center"><img src="images/pt/queue.webp" width="760" alt="A fila de downloads, no modo escuro"></p>

### Transmissões ao vivo e idioma do áudio

- **Transmissão ao vivo**: cole o link e clique em **Gravar a transmissão**. Clique em **Parar e guardar** quando quiser: o vídeo é guardado.
- **Idioma do áudio**: quando um vídeo tem vários, aparece uma linha **Idioma do som**. No início, a versão original está escolhida.

### Converter arquivos

Em **Converter**, solte arquivos ou uma pasta inteira, escolha o formato e clique em **Converter**. Seus arquivos originais não são alterados.

Se já houver na pasta de destino um arquivo com o mesmo nome, ele é mantido: o novo recebe um número, por exemplo “título (2)”. Seus arquivos nunca são sobrescritos.

<p align="center"><img src="images/pt/convert.webp" width="760" alt="A aba Converter com quatro arquivos"></p>

### Histórico

**Histórico** guarda a lista dos seus downloads. Você pode buscar, filtrar por tipo ou por site, abrir a pasta, baixar de novo, ou exportar tudo em um arquivo CSV que abre no Excel. Limpar o histórico não apaga seus arquivos.

<p align="center"><img src="images/pt/history.webp" width="760" alt="A aba Histórico"></p>

### Enviar para o celular

No fim de um download, clique em **Enviar para o celular** e escaneie o código com o celular. Os dois aparelhos precisam estar na mesma rede Wi-Fi. Só os arquivos que você acabou de baixar ficam acessíveis, em um endereço difícil de adivinhar, até você clicar em **Parar de compartilhar**.

<p align="center"><img src="images/pt/phone.webp" width="760" alt="O QR code mostrado depois de um download"></p>

### Atalhos

| Ação | Como |
|---|---|
| Buscar, ou confirmar | Enter |
| Limpar o link, fechar um menu | Esc |
| Mover o início ou o fim de um trecho em 1 segundo | Setas para cima e para baixo, ou a roda do mouse |
| Mover em 10 segundos | Shift com as setas |
| Adicionar links | Solte um link ou um arquivo de texto na janela |
| Converter arquivos | Solte vídeos, músicas ou uma pasta na janela |

## Extensão para o navegador

A extensão é um pequeno botão adicionado ao seu navegador. Ela vem com o app, a partir da versão 2.6.

Um botão aparece quando você passa o mouse sobre um vídeo do YouTube, Twitch, TikTok, X, Instagram, Facebook, Reddit, Vimeo, Dailymotion ou Bilibili. Um clique envia o vídeo ao MediaGrabber, que abre sozinho se estiver fechado.

<p align="center"><img src="images/pt/extension.webp" width="760" alt="O botão da extensão em um vídeo"></p>

**Para instalar** no Chrome, Edge ou Brave:

1. No app, abra **Configurações**, **Extensão para o navegador**, e clique em **Instalar**. Uma janela se abre com uma pasta chamada "Extension MediaGrabber".
2. No seu navegador, digite `chrome://extensions` na barra de endereço.
3. Ative o "Modo do desenvolvedor" nessa página.
4. Arraste a pasta para a página.
5. Abra um vídeo, no YouTube por exemplo, e passe o mouse sobre ele: o botão aparece no canto superior esquerdo.

<p align="center"><img src="images/pt/extension-install.webp" width="760" alt="Instalação da extensão: o botão Instalar nas Configurações, depois a pasta arrastada para a página do navegador"></p>

**Outras duas formas de usar:**

- Clique com o botão direito em um link ou uma página, depois em **Baixar com o MediaGrabber**.
- Clique no ícone do MediaGrabber na barra do navegador: **Abrir no MediaGrabber** deixa você escolher o formato, **Baixar agora mesmo** usa o último. Lá você também pode ocultar o botão nos vídeos.

A extensão só entrega o link ao app do seu computador. Ela não envia nada pela internet.

## Spotify e Deezer

### Spotify

O Spotify pede uma chave gratuita. Você a cria uma única vez, em 2 minutos:

1. Abra a [página do Spotify para desenvolvedores](https://developer.spotify.com/dashboard) e faça login.
2. Clique em "Create app" e dê um nome, por exemplo MediaGrabber.
3. Em "Redirect URI", escreva `http://localhost:8888/callback`
4. Copie o Client ID e o Client Secret em **Configurações**, **Spotify**.

Depois cole o link de uma faixa, um álbum ou uma playlist. A música chega em MP3, com a capa. No Mac, os links do Spotify precisam de um chip Apple.

### Deezer

Nada para configurar: cole o link de uma faixa, um álbum ou uma playlist. Se algumas faixas não forem encontradas, o app as lista em um arquivo de texto, na mesma pasta.

## Configurações

<p align="center"><img src="images/pt/settings.webp" width="760" alt="A aba Configurações"></p>

| Configuração | Para que serve | No início |
|---|---|---|
| **Tema**, **Cor** | Claro, escuro ou igual ao do computador; azul, verde ou azul-escuro | Escuro, azul |
| **Idioma** | Idioma do app | O do instalador |
| **Velocidade máxima** | Limita os downloads, de 1 a 20 MB/s | Ilimitada |
| **Playlists: baixar só as novidades** | Pula as faixas que você já tem | Ativado |
| **Sugerir os links copiados** | Oferece baixar um link assim que você o copia | Ativado (Mac: desativado) |
| **Impedir a suspensão** | O computador fica ligado durante os downloads. A tela pode apagar | Desativado |
| **Compatível com tudo** | Para iPhones, TVs e aparelhos antigos. Quase sempre, 1080p no máximo | Desativado |
| **Legendas** | Só oficiais ou também automáticas | Nenhuma |
| **Idioma das legendas** | 25 idiomas. Visível quando as legendas estão ativadas | O do app |
| **Manter os capítulos** | Para passar de uma parte do vídeo a outra, se ele tiver capítulos | Desativado |
| **Cortar as partes patrocinadas** | Remove as partes indicadas no SponsorBlock | Desativado |
| **Adicionar as letras às músicas** | Procura a letra de cada música | Ativado |
| **Mesmo volume para todas as músicas** | As músicas altas demais são abaixadas e as baixas demais são aumentadas | Desativado |
| **Corrigir os dados das músicas** | No fim, um botão permite mudar o título, o artista e a capa | Desativado |
| **Usar o login do navegador** | Usa seu login para os vídeos que o exigem | Nenhum |
| **Faixas baixadas ao mesmo tempo** | Faixas do Deezer baixadas ao mesmo tempo, de 1 a 10 | 3 |
| **Verificar automaticamente** | Procura novas versões do app e do yt-dlp | Ativado |

## Formatos

| Baixar | Bom saber |
|---|---|
| MP4, melhor qualidade | A qualidade mais alta do vídeo, até 4K. O arquivo pode ser grande |
| MP4 1440p, 1080p, 720p, 480p | Se essa qualidade não existir, o app usa a mais próxima abaixo e avisa você |
| MP3 320 ou 192 kbps | Funciona em qualquer lugar |
| M4A | Mais leve que o MP3 com a mesma qualidade |
| WAV | Arquivo grande, para edição. Não melhora o som original |

| Converter | Formatos |
|---|---|
| De | MP4, MKV, WEBM, AVI, MOV, MP3, M4A, WAV, FLAC, OGG, OPUS |
| Para | MP3, MP4, WAV, M4A, AVI, MKV, WEBM, OGG, FLAC |

## Solução de problemas

| Problema | Solução |
|---|---|
| O YouTube pede login, ou acha que você é um robô | Em **Configurações**, **YouTube**, ative **Usar o login do navegador** e escolha o navegador em que você fez login. O Firefox é o mais confiável |
| O login do navegador não pode ser lido | Feche o navegador por completo, ou escolha o Firefox ou um arquivo cookies.txt |
| Um download falha | Tente de novo. Depois, em **Configurações**, **Atualizações**, clique em **Verificar agora** e reinicie o app |
| Um vídeo não abre, ou está sem som | Seu player não conhece o formato. Abra-o com o [VLC](https://www.videolan.org), ou converta-o em MP4 no app. Para os próximos vídeos, ative **Compatível com tudo** nas Configurações |
| Os links do Spotify não funcionam | Confira sua chave em **Configurações**, **Spotify** |
| O botão da extensão não aparece | Recarregue a página. Depois confira se ele está ativado, clicando no ícone do MediaGrabber no navegador |
| A extensão diz que o app não responde | Abra o app, depois **Configurações**, **Extensão para o navegador**, e clique de novo em **Instalar** |
| O celular não abre a página | Coloque os dois aparelhos na mesma rede Wi-Fi, e permita o MediaGrabber se o firewall do Windows perguntar |

Se o problema continuar, [avise](#relatar-um-problema).

## Privacidade e segurança

O MediaGrabber não coleta nada: sem conta, sem estatísticas, sem publicidade. Ele só entra em contato com estes serviços:

| Serviço | Por quê | Quando |
|---|---|---|
| O site do vídeo | Para baixá-lo | Quando você cola um link |
| YouTube | Para buscar, e encontrar as músicas do Spotify e do Deezer | Quando você busca ou baixa |
| GitHub | Para procurar atualizações | Sempre que o app é aberto, pode ser desativado |
| Spotify, Deezer | Para ler os títulos de um álbum ou de uma playlist | Com os links deles |
| [LRCLIB](https://lrclib.net) | Para encontrar as letras, com o artista e o título | Com músicas, pode ser desativado |
| [SponsorBlock](https://sponsor.ajay.app) | Para conhecer as partes patrocinadas | Só se você ativar |

### Onde ficam seus dados

| Computador | Configurações, histórico e registros |
|---|---|
| Windows | `%APPDATA%\MediaGrabber` |
| Mac | `~/Library/Application Support/MediaGrabber` |

Sua chave do Spotify fica nessa pasta e só é usada com o Spotify. Ela é criptografada no Windows, mas não no Mac.

## Perguntas

<details>
<summary>É gratuito mesmo?</summary>

Sim. Não há versão paga, nem anúncios, nem pedidos de doação no app.

</details>

<details>
<summary>É legal?</summary>

O app é uma ferramenta. O que importa é o que você baixa: seus próprios vídeos, conteúdos livres ou conteúdos que você tem permissão para salvar não são um problema. Os direitos autorais e as condições de cada site continuam valendo, e mudam de um país para outro.

</details>

<details>
<summary>Por que meu antivírus ou o Windows mostra um aviso?</summary>

Porque o app não é assinado e ainda foi baixado por pouca gente. Você pode ler todo o código aqui, criar o app por conta própria, ou comparar a impressão digital do seu arquivo com a da página da versão.

</details>

<details>
<summary>Existe uma versão para Android, iPhone ou Linux?</summary>

Para Linux, sim: há uma [versão de teste (beta)](https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta). Para Android e iPhone, não.

</details>

<details>
<summary>Posso mudar de idioma mais tarde?</summary>

Sim. Clique nas duas letras no canto inferior esquerdo da janela, mesmo durante um download.

</details>

## Para desenvolvedores

O app é escrito em Python. Sua janela mostra uma página web local, graças ao [pywebview](https://pywebview.flowrl.com), que conversa com o motor.

```mermaid
flowchart LR
  E[Extensão para o navegador] -->|link| M
  P[Interface<br>HTML, CSS, JavaScript] <--> M[Motor<br>Python]
  M --> Y[yt-dlp e Deno]
  M --> S[spotDL]
  M --> F[FFmpeg]
```

### Executar a partir do código-fonte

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

No Mac, use `python3`, e execute `download_mac.py` no lugar dos três scripts `download_`.

### Criar os instaladores

| Comando | Resultado |
|---|---|
| `build.bat` | O app para Windows, em `dist\MediaGrabber\` |
| `build_installer.bat` | O instalador para Windows, em `installer_output\` (precisa do [Inno Setup](https://jrsoftware.org/isinfo.php)) |
| `bash build_mac.sh` | O app para Mac e seu arquivo `.dmg`, em um Mac |
| `python build_extension.py` | Os arquivos da extensão |

### Testes

`lancer_tests.bat` executa mais de 500 verificações: interface, fila, idiomas, conversão, atualizações e downloads reais do YouTube. Ele usa pastas temporárias, então suas configurações e seu histórico não são tocados. É preciso ter conexão com a internet.

A versão para Mac é criada e testada nos Macs do GitHub, com `.github/workflows/mac.yml`.

### Organização do projeto

```
mediagrabber.py             ponto de entrada
mediagrabber_app/           armazenamento, atualizações, letras, envio
mediagrabber_app/langues/   traduções
mediagrabber_app/engine/    downloads, conversão, histórico, configurações
mediagrabber_app/window/    a janela (Windows e Mac)
mediagrabber_app/web/       a interface
extension/                  a extensão para o navegador
installateur/               textos do instalador para os idiomas que o Inno Setup não tem
tests/                      testes automáticos
```

### Adicionar um idioma

1. Copie `mediagrabber_app/langues/es.py` e traduza os textos.
2. Adicione o idioma a `LANGUAGES` e `_MORE` em `mediagrabber_app/i18n.py`, a `LOCALES` em `mediagrabber_app/web/js/base.js`, e a `LANGUAGES` em `gen_build_files.py`.
3. Traduza `extension/_locales/en/messages.json` em uma nova pasta.
4. Execute `python tests/test_app.py`: ele aponta os textos que faltam.

## Relatar um problema

Abra uma [issue](https://github.com/TGGSIO/MediaGrabber/issues) e informe:

- sua versão do MediaGrabber e do Windows ou macOS;
- o que você fez, e o link se ele não for privado;
- o relatório de erro: **Configurações**, **Ajuda**, **Relatório de erros**, **Copiar**.

Leia o relatório antes de publicá-lo: ele contém a atividade recente do app, inclusive links. Nunca publique sua chave do Spotify nem um arquivo cookies.txt.

Correções nas traduções também são bem-vindas: nenhum falante nativo as revisou ainda.

## Agradecimentos

| Projeto | Função | Licença |
|---|---|---|
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Downloads | Unlicense |
| [FFmpeg](https://ffmpeg.org) | Conversão e trechos | GPL |
| [spotDL](https://github.com/spotDL/spotify-downloader) | Links do Spotify | MIT |
| [Deno](https://deno.com) | Ajuda o yt-dlp com o YouTube | MIT |
| [pywebview](https://pywebview.flowrl.com) | A janela | BSD |
| [LRCLIB](https://lrclib.net) | Letras | Serviço gratuito |
| [SponsorBlock](https://sponsor.ajay.app) | Partes patrocinadas | CC BY-NC-SA 4.0 |
| [Inter](https://rsms.me/inter/) | Fonte | OFL |

## Licença e aviso legal

O MediaGrabber é distribuído sob a [licença MIT](../LICENSE).

Baixe somente o que você tem o direito de baixar. Respeite os direitos autorais e as condições de uso de cada site. O MediaGrabber não tem vínculo com os sites e marcas citados aqui. Os vídeos mostrados nas imagens são exemplos inventados.
