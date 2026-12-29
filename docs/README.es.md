<p align="center"><img src="logo.png" width="120" alt=""></p>

<h1 align="center">MediaGrabber</h1>

<p align="center">Descarga vídeos y música de YouTube, Spotify, TikTok, Twitch y más de 1000 sitios.<br>Una app gratuita para Windows, Mac y Linux (beta). Sin anuncios y sin cuenta.</p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/es/button-windows.svg" height="46" alt="Descargar para Windows"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/es/button-mac.svg" height="46" alt="Descargar para Mac"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta"><img src="images/es/button-linux.svg" height="46" alt="Descargar para Linux"></a>
</p>

<p align="center"><a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.0-rust-beta">Versión en Rust para Windows (beta)</a></p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="https://img.shields.io/github/v/release/TGGSIO/MediaGrabber?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=versi%C3%B3n" alt="versión"></a>
  <a href="../LICENSE"><img src="https://img.shields.io/badge/_-MIT-0071e3?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=licencia" alt="licencia MIT"></a>
</p>

<p align="center"><a href="../README.md">English</a> · <a href="README.fr.md">Français</a> · <b>Español</b> · <a href="README.de.md">Deutsch</a> · <a href="README.it.md">Italiano</a> · <a href="README.pt.md">Português</a> · <a href="README.nl.md">Nederlands</a> · <a href="README.pl.md">Polski</a> · <a href="README.tr.md">Türkçe</a> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <a href="README.ar.md">العربية</a>‎ · <a href="README.fa.md">فارسی</a>‎ · <a href="README.ur.md">اردو</a>‎ · <a href="README.hi.md">हिन्दी</a> · <a href="README.bn.md">বাংলা</a> · <a href="README.ta.md">தமிழ்</a> · <a href="README.zh.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.vi.md">Tiếng Việt</a> · <a href="README.th.md">ไทย</a> · <a href="README.id.md">Bahasa Indonesia</a> · <a href="README.tl.md">Filipino</a> · <a href="README.sw.md">Kiswahili</a></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/es/demo-dark.webp">
    <img src="images/es/demo-light.webp" width="820" alt="Se pega un enlace y se descarga el vídeo">
  </picture>
</p>

## Contenido

- [Presentación](#presentación)
- [Funciones](#funciones)
- [Sitios compatibles](#sitios-compatibles)
- [Instalación](#instalación)
- [Guía de uso](#guía-de-uso)
- [Extensión para el navegador](#extensión-para-el-navegador)
- [Spotify y Deezer](#spotify-y-deezer)
- [Ajustes](#ajustes)
- [Formatos](#formatos)
- [Solución de problemas](#solución-de-problemas)
- [Privacidad y seguridad](#privacidad-y-seguridad)
- [Preguntas](#preguntas)
- [Para desarrolladores](#para-desarrolladores)
- [Informar de un problema](#informar-de-un-problema)
- [Agradecimientos](#agradecimientos)
- [Licencia y aviso legal](#licencia-y-aviso-legal)

## Presentación

MediaGrabber es una aplicación de escritorio que guarda vídeos y música en tu ordenador. Pega un enlace, o escribe un título, elige el formato y haz clic en Descargar. Todo ocurre en una sola ventana, sin línea de comandos y sin nada más que instalar.

Se apoya en [yt-dlp](https://github.com/yt-dlp/yt-dlp), la herramienta de referencia para descargar de la web, y la mantiene al día por sí sola. Por eso funciona con más de 1.000 sitios.

- **Sencilla**: un enlace, un botón, un archivo. Todo lo demás es opcional.
- **Gratuita y abierta**: sin anuncios, sin cuenta, sin versión de pago. Todo el código está aquí.
- **Privada**: no se recopila nada. Tu historial y tus ajustes se quedan en tu ordenador.
- **25 idiomas**: del español y el inglés al árabe, el hindi, el chino y el japonés. La lista completa está al principio de esta página.

### Novedades de la versión 2.7

- Los **subtítulos** están ahora dentro del vídeo, además del archivo al lado.
- Puedes **escuchar 10 segundos** antes de descargar.
- La **miniatura** del vídeo se ve en tu carpeta.
- La app **te avisa antes de empezar** si no hay espacio suficiente en el disco.
- Tu ordenador puede **apagarse** cuando todo haya terminado.
- **Nuevas opciones** en Ajustes: Compatible con todo, Mismo volumen en todas las canciones, Conservar los capítulos, Corregir los datos de las canciones, Impedir la suspensión, y un tema claro u oscuro que sigue a tu ordenador.

La lista de cambios de cada versión está en la [página de versiones](https://github.com/TGGSIO/MediaGrabber/releases/latest).

## Funciones

| Descargar | |
|---|---|
| Vídeo | MP4, desde 480p hasta la mejor calidad que ofrezca el vídeo, hasta 4K |
| Audio | MP3 (320 o 192 kbps), WAV o M4A, con título, artista y portada |
| Búsqueda | Escribe un título y elige el vídeo entre los resultados de YouTube |
| Listas y álbumes | Todo a la vez, o solo las canciones que marques, en su propia carpeta |
| Fragmentos | Guarda una o varias partes, elegidas arrastrando, por capítulo o por tiempo |
| Directos | Grábalos y para cuando quieras |
| Idioma del audio | Elige la versión doblada o la original |
| Subtítulos | En el idioma que elijas, dentro del vídeo y en un archivo al lado |
| Letras | Añadidas al MP3 y guardadas en un archivo sincronizado |
| Partes patrocinadas | Cortadas de los vídeos de YouTube, si quieres |

| Organizar | |
|---|---|
| Cola | Se conserva al cerrar la app, con pausa, reanudación y reintento |
| Historial | Búsqueda, filtros, volver a descargar, exportar |
| Conversión | 11 tipos de archivo aceptados, 9 formatos de salida, una carpeta entera de una vez |
| Móvil | Envía el archivo a tu móvil con un código QR |
| Extensión para el navegador | Un botón en los vídeos en Chrome, Edge y Brave |
| Apariencia | Clara, oscura o automática, tres colores |

## Sitios compatibles

| Sitio | Qué funciona |
|---|---|
| YouTube, YouTube Music | Vídeos, Shorts, listas, álbumes, directos, búsqueda |
| Spotify | Canciones, álbumes y listas, con una clave gratuita ([cómo hacerlo](#spotify)) |
| Deezer | Canciones, álbumes y listas, sin cuenta |
| TikTok, Instagram, Facebook, X, Reddit | Vídeos públicos |
| Twitch | Directos, emisiones anteriores y clips |
| Vimeo, Dailymotion, Bilibili | Vídeos |
| Más de 1.000 sitios más | Consulta la [lista completa](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) |

La música de Spotify y Deezer no se toma de esos servicios: cada canción se busca en YouTube Music y se descarga desde allí.

Los servicios protegidos como Netflix, Disney+ o Prime Video no funcionan, ni funcionarán. Los sitios también cambian a menudo: si uno deja de funcionar, una actualización de yt-dlp suele arreglarlo.

## Instalación

| Ordenador | Archivo | Necesitas |
|---|---|---|
| Windows | `MediaGrabber_Setup_v2.7.1.exe` | Windows 10 u 11 |
| Mac con chip de Apple (M1 o posterior) | `MediaGrabber_v2.7.1_Mac_Apple.dmg` | macOS 13 o posterior |
| Mac con procesador Intel | `MediaGrabber_v2.7.1_Mac_Intel.dmg` | macOS 12 o posterior |

Todos los archivos están en la [página de versiones](https://github.com/TGGSIO/MediaGrabber/releases/latest).

Los enlaces de Spotify no funcionan en un Mac con procesador Intel.

### Windows

1. Descarga el archivo y ejecútalo.
2. Elige tu idioma: la app usará el mismo.
3. Sigue los pasos. No hacen falta permisos de administrador.

> **¿«Windows protegió su PC»?** Es normal: el instalador no está firmado, porque un certificado se paga cada año. Haz clic en «Más información» y luego en «Ejecutar de todas formas».

La app usa WebView2, un componente gratuito de Microsoft que ya está en Windows 11 y en la mayoría de los PC con Windows 10. Si falta, la app abre su página de descarga.

### Mac

1. Mira qué Mac tienes: menú Apple, «Acerca de este Mac».
2. Descarga el archivo que corresponde y ábrelo.
3. Arrastra MediaGrabber a Aplicaciones y ábrelo desde esa carpeta.
4. macOS lo bloquea la primera vez, porque la app no está firmada por Apple. Abre Ajustes del Sistema, «Privacidad y seguridad», baja y haz clic en «Abrir igualmente».

La app empieza en francés. Para cambiarlo, haz clic en **FR** abajo a la izquierda y elige tu idioma.

### Comprobar el archivo descargado

La huella SHA-256 de cada archivo está en la página de su versión. Para compararla con la tuya:

```powershell
Get-FileHash .\MediaGrabber_Setup_v2.7.1.exe
```

```bash
shasum -a 256 MediaGrabber_v2.7.1_Mac_Apple.dmg
```

### Actualizar

La app busca una versión nueva cada vez que se abre. Si haces clic en **Más tarde**, no vuelve a avisar de esa versión durante una semana. En Windows, haz clic en **Instalar**: se cierra, se actualiza y se vuelve a abrir. En Mac, abre la página de descarga. Tus ajustes y tu historial se conservan.

yt-dlp, el motor de descarga, se actualiza solo en segundo plano.

### Desinstalar

- **Windows**: Configuración, «Aplicaciones», «Aplicaciones instaladas», MediaGrabber, «Desinstalar».
- **Mac**: arrastra MediaGrabber de Aplicaciones a la Papelera.

Tus archivos descargados se quedan donde están. Tus ajustes y tu historial también: para borrarlos, elimina la carpeta indicada en [Dónde se guardan tus datos](#dónde-se-guardan-tus-datos).

## Guía de uso

### Descargar un vídeo o una canción

1. Copia el enlace del vídeo en tu navegador.
2. En **Descargar**, haz clic en **Pegar**. La app muestra el título, la duración y las calidades disponibles.
3. Elige vídeo o audio, y luego la calidad. La app recuerda tu elección.
4. Comprueba la carpeta en la línea **Guardar en**. Al principio, es tu carpeta Descargas.
5. Haz clic en **Descargar**. Al terminar, **Abrir la carpeta** te lleva al archivo.

Si ya has descargado este enlace, la app te avisa y te muestra la carpeta.

### Buscar sin enlace

Escribe un título en el lugar del enlace y pulsa Intro. Haz clic en un resultado para elegir su formato.

<p align="center"><img src="images/es/search.webp" width="760" alt="Resultados de búsqueda de un título"></p>

### Listas de reproducción y álbumes

Pega el enlace de la lista. Al principio, se descarga todo, en una carpeta con el nombre de la lista. En una lista de YouTube, haz clic en **Elegir** para marcar solo las canciones que quieras.

Si más tarde vuelves a descargar la misma lista, solo se añaden las canciones nuevas.

<p align="center"><img src="images/es/playlist.webp" width="760" alt="Elección de las canciones de una lista"></p>

### Guardar solo un fragmento

1. Activa **Guardar solo un fragmento**.
2. Escribe el inicio y el final, por ejemplo `80`, `1:20` o `1:02:03`. O haz clic en **Imágenes** y arrastra sobre las imágenes del vídeo. Si el vídeo tiene capítulos, también puedes elegir uno.
3. Para un segundo fragmento, haz clic en **Añadir otro fragmento**. Cada fragmento se convierte en un archivo.

<p align="center"><img src="images/es/clip.webp" width="760" alt="Elección de un fragmento arrastrando sobre las imágenes del vídeo"></p>

### Cola, pausa y reanudación

Haz clic en **Añadir a la cola** para preparar varias descargas y luego en **Descargar todo**. También puedes hacer clic en **Importar una lista de enlaces** para añadir un archivo de texto con un enlace por línea.

El botón de pausa detiene una descarga sin perder lo que ya ha llegado. La cola se conserva al cerrar la app: puedes terminar al día siguiente. **Reintentar los fallidos** vuelve a lanzar todo lo que ha fallado.

Los fragmentos y los directos no se pueden pausar.

Durante una descarga, puedes activar **Apagar el ordenador al terminar**. Después tienes un minuto para cambiar de idea. La app nunca recuerda esta elección.

<p align="center"><img src="images/es/queue.webp" width="760" alt="La cola de descargas, en modo oscuro"></p>

### Directos e idioma del audio

- **Directo**: pega su enlace y haz clic en **Grabar el directo**. Haz clic en **Parar y guardar** cuando quieras: el vídeo se conserva.
- **Idioma del audio**: cuando un vídeo tiene varios, aparece una línea **Idioma del sonido**. Al principio está elegida la versión original.

### Convertir archivos

En **Convertir**, suelta archivos o una carpeta entera, elige el formato y haz clic en **Convertir**. Tus archivos originales no se modifican.

Si en la carpeta de destino ya hay un archivo con el mismo nombre, se conserva: el nuevo recibe un número, por ejemplo «título (2)». Tus archivos nunca se sobrescriben.

<p align="center"><img src="images/es/convert.webp" width="760" alt="La pestaña Convertir con cuatro archivos"></p>

### Historial

**Historial** guarda la lista de tus descargas. Puedes buscar, filtrar por tipo o por sitio, abrir la carpeta, volver a descargar, o exportarlo todo a un archivo CSV que se abre con Excel. Borrar el historial no elimina tus archivos.

<p align="center"><img src="images/es/history.webp" width="760" alt="La pestaña Historial"></p>

### Enviar al móvil

Al terminar una descarga, haz clic en **Enviar al móvil** y escanea el código con tu móvil. Los dos dispositivos deben estar en la misma red Wi-Fi. Solo se puede acceder a los archivos que acabas de descargar, en una dirección difícil de adivinar, hasta que hagas clic en **Dejar de compartir**.

<p align="center"><img src="images/es/phone.webp" width="760" alt="El código QR que aparece después de una descarga"></p>

### Atajos

| Acción | Cómo |
|---|---|
| Buscar, o confirmar | Intro |
| Borrar el enlace, cerrar un menú | Esc |
| Mover el inicio o el final de un fragmento 1 segundo | Flechas arriba y abajo, o la rueda del ratón |
| Moverlo 10 segundos | Mayús con las flechas |
| Añadir enlaces | Suelta un enlace o un archivo de texto en la ventana |
| Convertir archivos | Suelta vídeos, música o una carpeta en la ventana |

## Extensión para el navegador

La extensión es un pequeño botón que se añade a tu navegador. Viene con la app, a partir de la versión 2.6.

Aparece un botón al pasar el ratón por un vídeo de YouTube, Twitch, TikTok, X, Instagram, Facebook, Reddit, Vimeo, Dailymotion o Bilibili. Un clic envía el vídeo a MediaGrabber, que se abre solo si está cerrado.

<p align="center"><img src="images/es/extension.webp" width="760" alt="El botón de la extensión en un vídeo"></p>

**Para instalarla** en Chrome, Edge o Brave:

1. En la app, abre **Ajustes**, **Extensión para el navegador**, y haz clic en **Instalar**. Se abre una ventana con una carpeta llamada «Extension MediaGrabber».
2. En tu navegador, escribe `chrome://extensions` en la barra de direcciones.
3. Activa el «Modo de desarrollador» en esa página.
4. Arrastra la carpeta a la página.
5. Abre un vídeo, por ejemplo en YouTube, y pasa el ratón por encima: el botón aparece arriba a la izquierda.

<p align="center"><img src="images/es/extension-install.webp" width="760" alt="Instalación de la extensión: el botón Instalar en los Ajustes y luego la carpeta arrastrada a la página del navegador"></p>

**Otras dos formas de usarla:**

- Clic derecho en un enlace o una página, y luego **Descargar con MediaGrabber**.
- Haz clic en el icono de MediaGrabber en la barra del navegador: **Abrir en MediaGrabber** te deja elegir el formato, **Descargar ahora mismo** usa el último. Allí también puedes ocultar el botón de los vídeos.

La extensión solo pasa el enlace a la app de tu ordenador. No envía nada por internet.

## Spotify y Deezer

### Spotify

Spotify pide una clave gratuita. Se crea una sola vez, en 2 minutos:

1. Abre la [página de Spotify para desarrolladores](https://developer.spotify.com/dashboard) e inicia sesión.
2. Haz clic en «Create app» y ponle un nombre, por ejemplo MediaGrabber.
3. En «Redirect URI», escribe `http://localhost:8888/callback`
4. Copia el Client ID y el Client Secret en **Ajustes**, **Spotify**.

Después pega el enlace de una canción, un álbum o una lista. La música llega en MP3, con su portada. En Mac, los enlaces de Spotify necesitan un chip de Apple.

### Deezer

Nada que configurar: pega el enlace de una canción, un álbum o una lista. Si no se encuentran algunas canciones, la app las anota en un archivo de texto, en la misma carpeta.

## Ajustes

<p align="center"><img src="images/es/settings.webp" width="760" alt="La pestaña Ajustes"></p>

| Ajuste | Para qué sirve | Al principio |
|---|---|---|
| **Tema**, **Color** | Claro, oscuro o igual que tu ordenador; azul, verde o azul oscuro | Oscuro, azul |
| **Idioma** | Idioma de la app | El del instalador |
| **Velocidad máxima** | Limita las descargas, de 1 a 20 MB/s | Sin límite |
| **Listas: descargar solo lo nuevo** | Omite las canciones que ya tienes | Activado |
| **Proponer los enlaces copiados** | Propone descargar un enlace en cuanto lo copias | Activado (Mac: desactivado) |
| **Impedir la suspensión** | El ordenador sigue activo durante las descargas. La pantalla puede apagarse | Desactivado |
| **Compatible con todo** | Para los iPhone, los televisores y los aparatos antiguos. Casi siempre, 1080p como máximo | Desactivado |
| **Subtítulos** | Solo oficiales, o también automáticos | Ninguno |
| **Idioma de los subtítulos** | 25 idiomas. Visible cuando los subtítulos están activados | El de la app |
| **Conservar los capítulos** | Para pasar de una parte del vídeo a otra, si tiene capítulos | Desactivado |
| **Quitar las partes patrocinadas** | Quita las partes señaladas en SponsorBlock | Desactivado |
| **Añadir la letra a la música** | Busca la letra de cada canción | Activado |
| **Mismo volumen en todas las canciones** | Se baja el volumen de las canciones muy altas y se sube el de las muy bajas | Desactivado |
| **Corregir los datos de las canciones** | Al terminar, un botón permite cambiar el título, el artista y la portada | Desactivado |
| **Usar la sesión del navegador** | Usa tu sesión para los vídeos que la piden | Ninguno |
| **Canciones descargadas a la vez** | Canciones de Deezer descargadas a la vez, de 1 a 10 | 3 |
| **Buscar automáticamente** | Busca versiones nuevas de la app y de yt-dlp | Activado |

## Formatos

| Descargar | Conviene saber |
|---|---|
| MP4, mejor calidad | La calidad más alta del vídeo, hasta 4K. El archivo puede ser grande |
| MP4 1440p, 1080p, 720p, 480p | Si esta calidad no existe, la app toma la más cercana por debajo y te avisa |
| MP3 320 o 192 kbps | Funciona en todas partes |
| M4A | Más ligero que el MP3 con la misma calidad |
| WAV | Archivo grande, para edición. No mejora el sonido original |

| Convertir | Formatos |
|---|---|
| De | MP4, MKV, WEBM, AVI, MOV, MP3, M4A, WAV, FLAC, OGG, OPUS |
| A | MP3, MP4, WAV, M4A, AVI, MKV, WEBM, OGG, FLAC |

## Solución de problemas

| Problema | Solución |
|---|---|
| YouTube pide iniciar sesión, o cree que eres un robot | En **Ajustes**, **YouTube**, activa **Usar la sesión del navegador** y elige el navegador donde has iniciado sesión. Firefox es el más fiable |
| No se puede leer la sesión del navegador | Cierra el navegador por completo, o elige Firefox o un archivo cookies.txt |
| Una descarga falla | Vuelve a intentarlo. Después, en **Ajustes**, **Actualizaciones**, haz clic en **Buscar ahora** y reinicia la app |
| Un vídeo no se reproduce, o no tiene sonido | Tu reproductor no conoce su formato. Ábrelo con [VLC](https://www.videolan.org), o conviértelo a MP4 en la app. Para los próximos vídeos, activa **Compatible con todo** en Ajustes |
| Los enlaces de Spotify no funcionan | Comprueba tu clave en **Ajustes**, **Spotify** |
| El botón de la extensión no aparece | Recarga la página. Después comprueba que está activado, haciendo clic en el icono de MediaGrabber en el navegador |
| La extensión dice que la app no responde | Abre la app, luego **Ajustes**, **Extensión para el navegador**, y haz clic otra vez en **Instalar** |
| El móvil no abre la página | Conecta los dos dispositivos a la misma red Wi-Fi, y permite MediaGrabber si el firewall de Windows lo pregunta |

Si el problema continúa, [avísanos](#informar-de-un-problema).

## Privacidad y seguridad

MediaGrabber no recopila nada: sin cuenta, sin estadísticas, sin publicidad. Solo contacta con estos servicios:

| Servicio | Por qué | Cuándo |
|---|---|---|
| El sitio del vídeo | Para descargarlo | Cuando pegas un enlace |
| YouTube | Para buscar, y encontrar la música de Spotify y Deezer | Cuando buscas o descargas |
| GitHub | Para buscar actualizaciones | Cada vez que se abre la app, se puede desactivar |
| Spotify, Deezer | Para leer los títulos de un álbum o una lista | Con sus enlaces |
| [LRCLIB](https://lrclib.net) | Para encontrar las letras, con el artista y el título | Con la música, se puede desactivar |
| [SponsorBlock](https://sponsor.ajay.app) | Para conocer las partes patrocinadas | Solo si lo activas |

### Dónde se guardan tus datos

| Ordenador | Ajustes, historial y registros |
|---|---|
| Windows | `%APPDATA%\MediaGrabber` |
| Mac | `~/Library/Application Support/MediaGrabber` |

Tu clave de Spotify se guarda en esta carpeta y solo se usa con Spotify. Está cifrada en Windows, pero no en Mac.

## Preguntas

<details>
<summary>¿Es gratis de verdad?</summary>

Sí. No hay versión de pago, ni anuncios, ni peticiones de donativos en la app.

</details>

<details>
<summary>¿Es legal?</summary>

La app es una herramienta. Lo que importa es lo que descargas: tus propios vídeos, contenidos libres o contenidos que tienes permiso para guardar no son un problema. Los derechos de autor y las condiciones de cada sitio siguen aplicándose, y cambian de un país a otro.

</details>

<details>
<summary>¿Por qué mi antivirus o Windows muestra un aviso?</summary>

Porque la app no está firmada y todavía la ha descargado poca gente. Puedes leer todo el código aquí, crear la app tú mismo, o comparar la huella de tu archivo con la de la página de la versión.

</details>

<details>
<summary>¿Hay una versión para Android, iPhone o Linux?</summary>

Para Linux, sí: hay una [versión de prueba (beta)](https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta). Para Android y iPhone, no.

</details>

<details>
<summary>¿Puedo cambiar de idioma más tarde?</summary>

Sí. Haz clic en las dos letras de abajo a la izquierda de la ventana, incluso durante una descarga.

</details>

## Para desarrolladores

La app está escrita en Python. Su ventana muestra una página web local, gracias a [pywebview](https://pywebview.flowrl.com), que habla con el motor.

```mermaid
flowchart LR
  E[Extensión para el navegador] -->|enlace| M
  P[Interfaz<br>HTML, CSS, JavaScript] <--> M[Motor<br>Python]
  M --> Y[yt-dlp y Deno]
  M --> S[spotDL]
  M --> F[FFmpeg]
```

### Ejecutar desde el código fuente

Necesitas Windows 10 u 11 y Python 3.10 o posterior.

```
git clone https://github.com/TGGSIO/MediaGrabber.git
cd MediaGrabber
python -m pip install -r requirements.txt
python download_ffmpeg.py
python download_spotdl.py
python download_deno.py
python mediagrabber.py
```

En Mac, usa `python3`, y ejecuta `download_mac.py` en lugar de los tres scripts `download_`.

### Crear los instaladores

| Comando | Resultado |
|---|---|
| `build.bat` | La app de Windows, en `dist\MediaGrabber\` |
| `build_installer.bat` | El instalador de Windows, en `installer_output\` (necesita [Inno Setup](https://jrsoftware.org/isinfo.php)) |
| `bash build_mac.sh` | La app de Mac y su archivo `.dmg`, en un Mac |
| `python build_extension.py` | Los archivos de la extensión |

### Pruebas

`lancer_tests.bat` ejecuta más de 500 comprobaciones: interfaz, cola, idiomas, conversión, actualizaciones y descargas reales de YouTube. Usa carpetas temporales, así que tus propios ajustes y tu historial no se tocan. Necesita conexión a internet.

La versión de Mac se crea y se prueba en los Mac de GitHub, con `.github/workflows/mac.yml`.

### Organización del proyecto

```
mediagrabber.py             punto de entrada
mediagrabber_app/           almacenamiento, actualizaciones, letras, envío
mediagrabber_app/langues/   traducciones
mediagrabber_app/engine/    descargas, conversión, historial, ajustes
mediagrabber_app/window/    la ventana (Windows y Mac)
mediagrabber_app/web/       la interfaz
extension/                  la extensión para el navegador
installateur/               textos del instalador para los idiomas que Inno Setup no tiene
tests/                      pruebas automáticas
```

### Añadir un idioma

1. Copia `mediagrabber_app/langues/es.py` y traduce sus textos.
2. Añade el idioma a `LANGUAGES` y `_MORE` en `mediagrabber_app/i18n.py`, a `LOCALES` en `mediagrabber_app/web/js/base.js`, y a `LANGUAGES` en `gen_build_files.py`.
3. Traduce `extension/_locales/en/messages.json` en una carpeta nueva.
4. Ejecuta `python tests/test_app.py`: señala los textos que faltan.

## Informar de un problema

Abre una [incidencia](https://github.com/TGGSIO/MediaGrabber/issues) e indica:

- tu versión de MediaGrabber y de Windows o macOS;
- lo que has hecho, y el enlace si no es privado;
- el informe de error: **Ajustes**, **Ayuda**, **Informe de errores**, **Copiar**.

Lee el informe antes de publicarlo: contiene la actividad reciente de la app, enlaces incluidos. No publiques nunca tu clave de Spotify ni un archivo cookies.txt.

Las correcciones de las traducciones también son bienvenidas: todavía no las ha revisado ningún hablante nativo.

## Agradecimientos

| Proyecto | Función | Licencia |
|---|---|---|
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Descargas | Unlicense |
| [FFmpeg](https://ffmpeg.org) | Conversión y fragmentos | GPL |
| [spotDL](https://github.com/spotDL/spotify-downloader) | Enlaces de Spotify | MIT |
| [Deno](https://deno.com) | Ayuda a yt-dlp con YouTube | MIT |
| [pywebview](https://pywebview.flowrl.com) | La ventana | BSD |
| [LRCLIB](https://lrclib.net) | Letras | Servicio gratuito |
| [SponsorBlock](https://sponsor.ajay.app) | Partes patrocinadas | CC BY-NC-SA 4.0 |
| [Inter](https://rsms.me/inter/) | Tipo de letra | OFL |

## Licencia y aviso legal

MediaGrabber se distribuye con la [licencia MIT](../LICENSE).

Descarga solo lo que tengas derecho a descargar. Respeta los derechos de autor y las condiciones de uso de cada sitio. MediaGrabber no está vinculado a los sitios y marcas citados aquí. Los vídeos que se ven en las imágenes son ejemplos inventados.
