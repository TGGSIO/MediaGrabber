"""
MediaGrabber — point d'entrée.
Le code est dans le dossier mediagrabber_app/ (voir README.md pour le plan).
"""

import threading


def _prepare_dotnet():
    """La fenêtre a besoin de .NET, long à charger : il se charge pendant que le reste de l'app se prépare."""
    try:
        import clr
        clr.AddReference("System.Windows.Forms")
        import System.Windows.Forms                         # noqa: F401
    except Exception:
        pass            # pywebview réessaiera, et saura dire ce qui manque


if __name__ == "__main__":
    threading.Thread(target=_prepare_dotnet, daemon=True, name=".net").start()

from mediagrabber_app.logs import setup_logging

setup_logging()

from mediagrabber_app.window.app import main

if __name__ == "__main__":
    main()
