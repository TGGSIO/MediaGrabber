<img src="docs/logo.png" alt="Logotipo de MediaGrabber" width="96">

# MediaGrabber

[English](README.md) | [Français](README.fr.md) | **Español** | [Deutsch](README.de.md) | [Italiano](README.it.md) | [Português](README.pt.md)

MediaGrabber es una aplicación de Windows para descargar y convertir vídeo y audio.
Funciona con YouTube, Spotify, Deezer, TikTok, Twitch y más de 1000 sitios compatibles con yt-dlp.

![Pestaña Descargar](docs/screenshots/01_download.png)

## Descarga

Descarga el instalador para Windows en la [página de Releases](https://github.com/TGGSIO/MediaGrabber/releases/latest).
Ejecuta `MediaGrabber_Setup_v2.6.exe` y sigue los pasos. No hacen falta permisos de administrador.

El instalador no está firmado, así que Windows puede mostrar un aviso la primera vez. Haz clic en "Más información" y luego en "Ejecutar de todas formas".

La app usa WebView2, un componente gratuito de Microsoft ya presente en Windows 11 y en casi todos los PC con Windows 10. Si falta, la app abre su página de descarga.

## Funciones

- Descargar vídeo (MP4, hasta 2K) o audio (MP3, WAV, M4A).
- Buscar en YouTube por nombre, o pegar un enlace.
- Descargar listas de reproducción y álbumes. En una lista de YouTube puedes marcar solo las canciones que quieras.
- Cola de descargas, que se conserva al cerrar la app.
- Recortar uno o varios fragmentos de un vídeo: arrastrando sobre sus imágenes, por capítulo o escribiendo los tiempos.
- Enlaces de Spotify y Deezer: cada canción se busca y se descarga desde YouTube Music.
- Convertir archivos locales, uno a uno o por lotes.
- Historial de descargas con búsqueda y filtros.
- Quitar las partes patrocinadas de los vídeos de YouTube (opcional, con [SponsorBlock](https://sponsor.ajay.app)).
- Pausar una descarga y reanudarla más tarde, incluso después de cerrar la app.
- Elegir el idioma del sonido cuando un vídeo tiene varios.
- Grabar un directo y pararlo cuando quieras: el vídeo se conserva.
- Extensión para el navegador: un botón en los vídeos los envía a la app.
- Letras sincronizadas, arrastrar y soltar, detección del portapapeles.
- Enviar un archivo descargado al móvil (misma red Wi-Fi) con un código QR.
- Interfaz en francés e inglés, modo oscuro y modo claro.
- La app y yt-dlp se actualizan solos.

## Cómo se usa

1. Copia el enlace de un vídeo y pégalo en la pestaña Download, o escribe un título y pulsa Intro. La app muestra el título, la duración y las calidades disponibles.
2. Elige un formato y una carpeta de destino. Para guardar solo una parte del vídeo, activa "Keep only a clip" e indica el inicio y el final.
3. Haz clic en Download. O haz clic en "Add to queue" para añadir varios enlaces y descargarlos uno tras otro.
4. Al terminar, haz clic en "Open folder", o en "Send to phone" para obtener un código QR.

![Elegir un fragmento](docs/screenshots/07_clip.png)

![Descarga terminada](docs/screenshots/02_download_done.png)

Las otras pestañas:

- **Convert**: elige un archivo o una carpeta, el formato de salida y haz clic en Convert.
- **History**: encuentra descargas anteriores, vuelve a descargarlas o exporta la lista en CSV.
- **Settings**: clave de Spotify, cookies del navegador para YouTube, límite de velocidad, tema y más.

| Historial | Ajustes |
|---|---|
| ![Pestaña History](docs/screenshots/04_history.png) | ![Pestaña Settings](docs/screenshots/05_settings.png) |

| Convertir | Modo oscuro |
|---|---|
| ![Pestaña Convert](docs/screenshots/03_convert.png) | ![Modo oscuro](docs/screenshots/06_dark_mode.png) |

La interfaz de la app está en inglés y en francés.
Los vídeos que aparecen en las capturas son ejemplos inventados.

## Extensión para el navegador

Para Chrome, Edge y Brave. En la app, abre Settings, "Browser extension", haz clic en Install y sigue los cuatro pasos.
Después aparece un botón de descarga al pasar el ratón por un vídeo de YouTube, Twitch, TikTok, X, Instagram, Vimeo y otros. También funciona el clic derecho en un enlace.
La extensión solo pasa el enlace a la app de tu ordenador. No envía nada por internet y no abre ningún puerto.

## Ejecutar desde el código fuente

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

La clave de Spotify se guarda cifrada en tu ordenador (Windows DPAPI), nunca en la carpeta del proyecto.

## Crear el instalador

- `build.bat` crea la app en `dist\MediaGrabber\`.
- `build_installer.bat` crea el instalador en `installer_output\` (usa Inno Setup).

## Pruebas

Ejecuta `lancer_tests.bat`. Comprueba la interfaz, la cola de descargas, el cifrado, la actualización automática de yt-dlp y descargas reales de YouTube (más de 400 comprobaciones). Usa una configuración temporal, así que tus ajustes y tu historial reales no se tocan. Se necesita conexión a internet.

## Estructura del proyecto

```
mediagrabber.py            punto de entrada
mediagrabber_app/          código de la app (Deezer, almacenamiento, traducciones)
mediagrabber_app/engine/   descargas, conversión, historial, ajustes
mediagrabber_app/window/   la ventana de Windows
mediagrabber_app/web/      la interfaz (HTML, CSS, JavaScript)
extension/                 la extensión para el navegador
tests/                     pruebas automáticas
docs/screenshots/          imágenes de este README
```

## Aviso

Descarga solo contenido que tengas derecho a descargar. Respeta las condiciones de uso de cada sitio y los derechos de autor.

## Licencia

MIT. Consulta [LICENSE](LICENSE).
