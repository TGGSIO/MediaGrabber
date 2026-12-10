# MediaGrabber

[English](README.md) | **Français** | [Español](README.es.md) | [Deutsch](README.de.md) | [Italiano](README.it.md) | [Português](README.pt.md)

MediaGrabber est une application Windows pour télécharger et convertir des vidéos et de l'audio.
Elle fonctionne avec YouTube, Spotify, Deezer, TikTok, Twitch et plus de 1000 autres sites pris en charge par yt-dlp.

![Onglet Télécharger](docs/screenshots/01_download.png)

## Télécharger l'application

Récupère l'installateur Windows sur la [page Releases](https://github.com/TGGSIO/MediaGrabber/releases/latest).
Lance `MediaGrabber_Setup_v2.3.exe` et suis les étapes. Pas besoin des droits administrateur.

L'installateur n'est pas signé, Windows peut donc afficher un avertissement la première fois. Clique sur « Informations complémentaires », puis « Exécuter quand même ».

## Fonctionnalités

- Télécharger une vidéo (MP4, jusqu'en 2K) ou de l'audio (MP3, WAV, M4A).
- Télécharger des playlists et des albums, avec une file d'attente.
- Découper un extrait d'une vidéo.
- Téléchargements Spotify via spotDL, téléchargements Deezer avec repli sur YouTube Music.
- Convertir des fichiers locaux, un par un ou par lot.
- Historique des téléchargements avec recherche et filtres.
- Paroles synchronisées, glisser-déposer, détection du presse-papier.
- Envoyer un fichier téléchargé sur ton téléphone (même Wi-Fi) avec un QR code.
- Interface en français et en anglais, mode sombre et mode clair.
- L'app et yt-dlp se mettent à jour tout seuls.

## Utilisation

1. Copie un lien de vidéo et colle-le dans l'onglet Télécharger. L'app affiche le titre, la durée et les qualités disponibles.
2. Choisis un format et un dossier de destination. Pour ne garder qu'une partie de la vidéo, remplis le début et la fin de l'extrait.
3. Clique sur Télécharger. Ou clique sur « + File » pour ajouter plusieurs liens et les télécharger les uns après les autres.
4. À la fin, clique sur « Ouvrir le dossier », ou sur « Envoyer sur téléphone » pour obtenir un QR code.

![Téléchargement terminé](docs/screenshots/02_download_done.png)

Les autres onglets :

- **Convertir** : choisis un fichier ou un dossier entier, le format de sortie, puis clique sur Convertir.
- **Historique** : retrouve tes téléchargements, relance-les ou exporte la liste en CSV.
- **Paramètres** : clé Spotify, compte Deezer, cookies du navigateur pour YouTube, limite de vitesse, thème, etc.

| Historique | Paramètres |
|---|---|
| ![Onglet Historique](docs/screenshots/04_history.png) | ![Onglet Paramètres](docs/screenshots/05_settings.png) |

| Convertir | Mode clair |
|---|---|
| ![Onglet Convertir](docs/screenshots/03_convert.png) | ![Mode clair](docs/screenshots/06_light_mode.png) |

Les captures sont en anglais. L'app se met en français avec le bouton drapeau en haut à droite.

## Lancer depuis le code source

Il faut Windows 10 ou 11 et Python 3.10 ou plus récent.

```
git clone https://github.com/TGGSIO/MediaGrabber.git
cd MediaGrabber
python -m pip install -r requirements.txt
python download_ffmpeg.py
python download_spotdl.py
python download_deno.py
python mediagrabber.py
```

Les identifiants Spotify et Deezer sont enregistrés chiffrés sur ton ordinateur (Windows DPAPI), jamais dans le dossier du projet.

## Compiler l'installateur

- `build.bat` crée l'application dans `dist\MediaGrabber\`.
- `build_installer.bat` crée l'installateur dans `installer_output\` (utilise Inno Setup).

## Tests

Lance `lancer_tests.bat`. Il vérifie l'interface, la file d'attente, le chiffrement, la mise à jour automatique de yt-dlp et de vrais téléchargements YouTube (138 vérifications). Il utilise une config temporaire : tes vrais réglages et ton historique ne sont pas touchés. Une connexion internet est nécessaire.

## Organisation du projet

```
mediagrabber.py        point d'entrée
mediagrabber_app/      code de l'app (téléchargements, Deezer, stockage, traductions)
mediagrabber_app/ui/   interface (un fichier par onglet, téléchargements)
tests/                 tests automatiques
docs/screenshots/      images de ce README
```

## Avertissement

Ne télécharge que ce que tu as le droit de télécharger. Respecte les conditions d'utilisation de chaque site et le droit d'auteur.

## Licence

MIT. Voir [LICENSE](LICENSE).
