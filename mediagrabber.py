"""
MediaGrabber — point d'entrée.
Le code est dans le dossier mediagrabber_app/ (voir README.md pour le plan).
"""

import sys
import threading

from mediagrabber_app import browser

if __name__ == "__main__" and browser.is_host_call(sys.argv):     # lancé par l'extension du navigateur, sans fenêtre
    sys.exit(browser.host_main())


if sys.platform != "win32" and getattr(sys, "frozen", False):
    # Les certificats de macOS sont hors d'atteinte, et chaque Linux les range ailleurs : sans ceux-ci, aucun site sécurisé ne répond
    import os
    import certifi
    os.environ.setdefault("SSL_CERT_FILE", certifi.where())


def _prepare_dotnet():
    """La fenêtre a besoin de .NET, long à charger : il se charge pendant que le reste de l'app se prépare."""
    try:
        import clr
        clr.AddReference("System.Windows.Forms")
        import System.Windows.Forms                         # noqa: F401
    except Exception:
        pass            # pywebview réessaiera, et saura dire ce qui manque


if __name__ == "__main__" and sys.platform == "win32":
    threading.Thread(target=_prepare_dotnet, daemon=True, name=".net").start()

from mediagrabber_app.logs import setup_logging

setup_logging()

if sys.platform == "darwin":
    from mediagrabber_app.window.mac import main
elif sys.platform == "linux":
    from mediagrabber_app.window.linux import main
else:
    from mediagrabber_app.window.app import main

if __name__ == "__main__":
    main()
