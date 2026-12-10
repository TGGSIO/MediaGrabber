"""
SEUL endroit où la version est définie.
gen_build_files.py relit ce fichier pour générer version_info.txt (exe)
et installer.iss (installateur) : change la version ici et nulle part ailleurs.
"""

APP_NAME = "MediaGrabber"
VERSION  = "2.3.1"
AUTHOR   = "Thomas Joao"
DESCRIPTION = "MediaGrabber - Téléchargeur et Convertisseur de Médias"

# Dépôt GitHub où sont publiées les releases (installateurs), ex: "monpseudo/MediaGrabber".
# Vide = la vérification des mises à jour de l'application est désactivée
# (yt-dlp, lui, se met à jour tout seul dans tous les cas).
# Le dépôt doit être PUBLIC : GitHub refuse l'accès anonyme aux releases d'un dépôt privé.
UPDATE_REPO = "TGGSIO/MediaGrabber"

# "2.2.0" -> "v2.2" pour l'affichage
VERSION_SHORT = "v" + ".".join(VERSION.split(".")[:2])
