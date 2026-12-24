<img src="docs/logo.png" alt="Logo de MediaGrabber" width="96">

# MediaGrabber

[English](README.md) | **Français** | [Español](README.es.md) | [Deutsch](README.de.md) | [Italiano](README.it.md) | [Português](README.pt.md)

MediaGrabber est une application Windows pour télécharger et convertir des vidéos et de l'audio.
Elle fonctionne avec YouTube, Spotify, Deezer, TikTok, Twitch et plus de 1000 autres sites pris en charge par yt-dlp.

![Onglet Télécharger](docs/screenshots/01_download.png)

## Télécharger l'application

Récupère l'installateur Windows sur la [page Releases](https://github.com/TGGSIO/MediaGrabber/releases/latest).
Lance `MediaGrabber_Setup_v2.6.exe` et suis les étapes. Pas besoin des droits administrateur.

L'installateur n'est pas signé, Windows peut donc afficher un avertissement la première fois. Clique sur « Informations complémentaires », puis « Exécuter quand même ».

L'app utilise WebView2, un composant gratuit de Microsoft déjà présent sur Windows 11 et presque tous les PC sous Windows 10. S'il manque, l'app ouvre sa page de téléchargement.

## Fonctionnalités

- Télécharger une vidéo (MP4, jusqu'en 2K) ou de l'audio (MP3, WAV, M4A).
- Chercher sur YouTube par nom, ou coller un lien.
- Télécharger des playlists et des albums. Pour une playlist YouTube, tu peux cocher seulement les titres voulus.
- File d'attente, gardée quand tu fermes l'app.
- Découper un ou plusieurs extraits d'une vidéo : en glissant sur ses images, par chapitre, ou en tapant les temps.
- Liens Spotify et Deezer : chaque piste est retrouvée et téléchargée depuis YouTube Music.
- Convertir des fichiers locaux, un par un ou par lot.
- Historique des téléchargements avec recherche et filtres.
- Couper les passages sponsorisés des vidéos YouTube (en option, grâce à [SponsorBlock](https://sponsor.ajay.app)).
- Mettre un téléchargement en pause et le reprendre plus tard, même après avoir fermé l'app.
- Choisir la langue du son quand une vidéo en a plusieurs.
- Enregistrer un direct et l'arrêter quand tu veux : la vidéo est gardée.
- Extension pour navigateur : un bouton sur les vidéos les envoie à l'app.
- Paroles synchronisées, glisser-déposer, détection du presse-papier.
- Envoyer un fichier téléchargé sur ton téléphone (même Wi-Fi) avec un QR code.
- Interface en français et en anglais, mode sombre et mode clair.
- L'app et yt-dlp se mettent à jour tout seuls.

## Utilisation

1. Copie un lien de vidéo et colle-le dans l'onglet Télécharger, ou tape un titre puis Entrée. L'app affiche le titre, la durée et les qualités disponibles.
2. Choisis un format et un dossier de destination. Pour ne garder qu'une partie de la vidéo, active « Garder seulement un extrait » et indique le début et la fin, ou clique sur « Images » pour les choisir en glissant.
3. Clique sur Télécharger. Ou clique sur « Ajouter à la file » pour ajouter plusieurs liens et les télécharger les uns après les autres.
4. À la fin, clique sur « Ouvrir le dossier », ou sur « Envoyer vers le téléphone » pour obtenir un QR code.

![Choix d'un extrait](docs/screenshots/07_clip.png)

![Téléchargement terminé](docs/screenshots/02_download_done.png)

Les autres onglets :

- **Convertir** : choisis un fichier ou un dossier entier, le format de sortie, puis clique sur Convertir.
- **Historique** : retrouve tes téléchargements, relance-les ou exporte la liste en CSV.
- **Réglages** : clé Spotify, cookies du navigateur pour YouTube, limite de vitesse, thème, etc.

| Historique | Réglages |
|---|---|
| ![Onglet Historique](docs/screenshots/04_history.png) | ![Onglet Réglages](docs/screenshots/05_settings.png) |

| Convertir | Mode sombre |
|---|---|
| ![Onglet Convertir](docs/screenshots/03_convert.png) | ![Mode sombre](docs/screenshots/06_dark_mode.png) |

Les captures sont en anglais. L'app se met en français avec le bouton EN en bas à gauche.
Les vidéos montrées dans les captures sont des exemples inventés.

## Extension pour navigateur

Pour Chrome, Edge et Brave. Dans l'app, ouvre Réglages, « Extension pour navigateur », clique sur Installer et suis les quatre étapes affichées.
Un bouton Télécharger apparaît ensuite quand tu passes la souris sur une vidéo de YouTube, Twitch, TikTok, X, Instagram, Vimeo et d'autres. Le clic droit sur un lien marche aussi.
L'extension donne seulement le lien à l'app de ton ordinateur. Elle n'envoie rien sur internet et n'ouvre aucun port.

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

La clé Spotify est enregistrée chiffrée sur ton ordinateur (Windows DPAPI), jamais dans le dossier du projet.

## Compiler l'installateur

- `build.bat` crée l'application dans `dist\MediaGrabber\`.
- `build_installer.bat` crée l'installateur dans `installer_output\` (utilise Inno Setup).

## Tests

Lance `lancer_tests.bat`. Il vérifie l'interface, la file d'attente, le chiffrement, la mise à jour automatique de yt-dlp et de vrais téléchargements YouTube (plus de 400 vérifications). Il utilise une config temporaire : tes vrais réglages et ton historique ne sont pas touchés. Une connexion internet est nécessaire.

## Organisation du projet

```
mediagrabber.py            point d'entrée
mediagrabber_app/          code de l'app (Deezer, stockage, traductions)
mediagrabber_app/engine/   téléchargements, conversion, historique, réglages
mediagrabber_app/window/   la fenêtre Windows
mediagrabber_app/web/      l'interface (HTML, CSS, JavaScript)
extension/                 l'extension pour navigateur
tests/                     tests automatiques
docs/screenshots/          images de ce README
```

## Avertissement

Ne télécharge que ce que tu as le droit de télécharger. Respecte les conditions d'utilisation de chaque site et le droit d'auteur.

## Licence

MIT. Voir [LICENSE](LICENSE).
