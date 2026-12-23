"""
MediaGrabber — point d'entrée.
Le code est dans le dossier mediagrabber_app/ (voir README.md pour le plan).
"""

from mediagrabber_app.logs import setup_logging
from mediagrabber_app import ytdlp_update

setup_logging()
# Doit passer AVANT le premier "import yt_dlp" (fait par le moteur)
ytdlp_update.activate()

from mediagrabber_app.window.app import main

if __name__ == "__main__":
    main()
