# MediaGrabber

[English](README.md) | [Français](README.fr.md) | **Español** | [Deutsch](README.de.md) | [Italiano](README.it.md) | [Português](README.pt.md)

MediaGrabber es una aplicación de Windows para descargar y convertir vídeo y audio.
Funciona con YouTube, Spotify, Deezer, TikTok, Twitch y más de 1000 sitios compatibles con yt-dlp.

![Pestaña Descargar](docs/screenshots/01_download.png)

## Descarga

Descarga el instalador para Windows en la [página de Releases](https://github.com/TGGSIO/MediaGrabber/releases/latest).
Ejecuta `MediaGrabber_Setup_v2.3.exe` y sigue los pasos. No hacen falta permisos de administrador.

El instalador no está firmado, así que Windows puede mostrar un aviso la primera vez. Haz clic en "Más información" y luego en "Ejecutar de todas formas".

## Funciones

- Descargar vídeo (MP4, hasta 2K) o audio (MP3, WAV, M4A).
- Descargar listas de reproducción y álbumes, con una cola de descargas.
- Recortar un fragmento de un vídeo.
- Descargas de Spotify con spotDL, descargas de Deezer con respaldo en YouTube Music.
- Convertir archivos locales, uno a uno o por lotes.
- Historial de descargas con búsqueda y filtros.
- Letras sincronizadas, arrastrar y soltar, detección del portapapeles.
- Enviar un archivo descargado al móvil (misma red Wi-Fi) con un código QR.
- Interfaz en francés e inglés, modo oscuro y modo claro.
- La app y yt-dlp se actualizan solos.

## Cómo se usa

1. Copia el enlace de un vídeo y pégalo en la pestaña Download. La app muestra el título, la duración y las calidades disponibles.
2. Elige un formato y una carpeta de destino. Para guardar solo una parte del vídeo, indica el inicio y el final del fragmento (Clip).
3. Haz clic en Download. O haz clic en "+ Queue" para añadir varios enlaces y descargarlos uno tras otro.
4. Al terminar, haz clic en "Open folder", o en "Send to phone" para obtener un código QR.

![Descarga terminada](docs/screenshots/02_download_done.png)

Las otras pestañas:

- **Convert**: elige un archivo o una carpeta, el formato de salida y haz clic en Convert.
- **History**: encuentra descargas anteriores, vuelve a descargarlas o exporta la lista en CSV.
- **Settings**: clave de Spotify, cuenta de Deezer, cookies del navegador para YouTube, límite de velocidad, tema y más.

| Historial | Ajustes |
|---|---|
| ![Pestaña History](docs/screenshots/04_history.png) | ![Pestaña Settings](docs/screenshots/05_settings.png) |

| Convertir | Modo claro |
|---|---|
| ![Pestaña Convert](docs/screenshots/03_convert.png) | ![Modo claro](docs/screenshots/06_light_mode.png) |

La interfaz de la app está en inglés y en francés.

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

Las credenciales de Spotify y Deezer se guardan cifradas en tu ordenador (Windows DPAPI), nunca en la carpeta del proyecto.

## Crear el instalador

- `build.bat` crea la app en `dist\MediaGrabber\`.
- `build_installer.bat` crea el instalador en `installer_output\` (usa Inno Setup).

## Pruebas

Ejecuta `lancer_tests.bat`. Comprueba la interfaz, la cola de descargas, el cifrado, la actualización automática de yt-dlp y descargas reales de YouTube (138 comprobaciones). Usa una configuración temporal, así que tus ajustes y tu historial reales no se tocan. Se necesita conexión a internet.

## Estructura del proyecto

```
mediagrabber.py        punto de entrada
mediagrabber_app/      código de la app (descargas, Deezer, almacenamiento, traducciones)
mediagrabber_app/ui/   interfaz (un archivo por pestaña, descargas)
tests/                 pruebas automáticas
docs/screenshots/      imágenes de este README
```

## Aviso

Descarga solo contenido que tengas derecho a descargar. Respeta las condiciones de uso de cada sitio y los derechos de autor.

## Licencia

MIT. Consulta [LICENSE](LICENSE).
