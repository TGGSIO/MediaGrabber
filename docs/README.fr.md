<p align="center"><img src="logo.png" width="120" alt=""></p>

<h1 align="center">MediaGrabber</h1>

<p align="center">Télécharge des vidéos et des musiques depuis YouTube, Spotify, TikTok, Twitch et plus de 1 000 autres sites.<br>Une app gratuite pour Windows, Mac et Linux (bêta). Sans pub, sans compte.</p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/fr/button-windows.svg" height="46" alt="Télécharger pour Windows"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="images/fr/button-mac.svg" height="46" alt="Télécharger pour Mac"></a>
  &nbsp;
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta"><img src="images/fr/button-linux.svg" height="46" alt="Télécharger pour Linux"></a>
</p>

<p align="center"><a href="https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.0-rust-beta">Version Rust pour Windows (bêta)</a></p>

<p align="center">
  <a href="https://github.com/TGGSIO/MediaGrabber/releases/latest"><img src="https://img.shields.io/github/v/release/TGGSIO/MediaGrabber?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=version" alt="version"></a>
  <a href="../LICENSE"><img src="https://img.shields.io/badge/_-MIT-0071e3?color=0071e3&amp;style=flat-square&amp;labelColor=3a3a3c&amp;label=licence" alt="licence MIT"></a>
</p>

<p align="center"><a href="../README.md">English</a> · <b>Français</b> · <a href="README.es.md">Español</a> · <a href="README.de.md">Deutsch</a> · <a href="README.it.md">Italiano</a> · <a href="README.pt.md">Português</a> · <a href="README.nl.md">Nederlands</a> · <a href="README.pl.md">Polski</a> · <a href="README.tr.md">Türkçe</a> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <a href="README.ar.md">العربية</a>‎ · <a href="README.fa.md">فارسی</a>‎ · <a href="README.ur.md">اردو</a>‎ · <a href="README.hi.md">हिन्दी</a> · <a href="README.bn.md">বাংলা</a> · <a href="README.ta.md">தமிழ்</a> · <a href="README.zh.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.vi.md">Tiếng Việt</a> · <a href="README.th.md">ไทย</a> · <a href="README.id.md">Bahasa Indonesia</a> · <a href="README.tl.md">Filipino</a> · <a href="README.sw.md">Kiswahili</a></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/fr/demo-dark.webp">
    <img src="images/fr/demo-light.webp" width="820" alt="On colle un lien, puis on télécharge la vidéo">
  </picture>
</p>

## Sommaire

- [Présentation](#présentation)
- [Fonctions](#fonctions)
- [Sites pris en charge](#sites-pris-en-charge)
- [Installation](#installation)
- [Guide d'utilisation](#guide-dutilisation)
- [Extension pour navigateur](#extension-pour-navigateur)
- [Spotify et Deezer](#spotify-et-deezer)
- [Réglages](#réglages)
- [Formats](#formats)
- [Dépannage](#dépannage)
- [Vie privée et sécurité](#vie-privée-et-sécurité)
- [Questions](#questions)
- [Pour les développeurs](#pour-les-développeurs)
- [Signaler un problème](#signaler-un-problème)
- [Remerciements](#remerciements)
- [Licence et mentions légales](#licence-et-mentions-légales)

## Présentation

MediaGrabber est une application de bureau qui enregistre des vidéos et des musiques sur ton ordinateur. Colle un lien, ou écris un titre, choisis le format et clique sur Télécharger. Tout se passe dans une seule fenêtre, sans ligne de commande et sans rien d'autre à installer.

Elle s'appuie sur [yt-dlp](https://github.com/yt-dlp/yt-dlp), l'outil de référence pour télécharger depuis le web, et le garde à jour toute seule. C'est ce qui la fait marcher avec plus de 1 000 sites.

- **Simple** : un lien, un bouton, un fichier. Tout le reste est au choix.
- **Gratuite et ouverte** : pas de pub, pas de compte, pas de version payante. Tout le code est ici.
- **Privée** : rien n'est récolté. Ton historique et tes réglages restent sur ton ordinateur.
- **25 langues** : du français et de l'anglais à l'arabe, l'hindi, le chinois et le japonais. La liste complète est en haut de cette page.

### Nouveautés de la version 2.7

- Les **sous-titres** sont maintenant dans la vidéo, en plus du fichier à côté.
- Tu peux **écouter 10 secondes** avant de télécharger.
- La **miniature** de la vidéo s'affiche dans ton dossier.
- L'app **te prévient avant de commencer** s'il n'y a pas assez de place sur ton disque.
- Ton ordinateur peut **s'éteindre** quand tout est terminé.
- **Nouvelles options** dans les Réglages : Compatible partout, Même volume pour toutes les chansons, Garder les chapitres, Corriger les infos des chansons, Empêcher la mise en veille, et un thème clair ou sombre qui suit ton ordinateur.

La liste des changements de chaque version est sur la [page des versions](https://github.com/TGGSIO/MediaGrabber/releases/latest).

## Fonctions

| Télécharger | |
|---|---|
| Vidéo | MP4, de la 480p à la meilleure qualité proposée, jusqu'à la 4K |
| Son | MP3 (320 ou 192 kbit/s), WAV ou M4A, avec titre, artiste et pochette |
| Recherche | Écris un titre et choisis la vidéo dans les résultats YouTube |
| Playlists et albums | Tout d'un coup, ou seulement les titres cochés, dans leur propre dossier |
| Extraits | Garde un ou plusieurs passages, choisis en glissant, par chapitre ou par temps |
| Directs | Enregistre-les et arrête quand tu veux |
| Langue du son | Choisis la version doublée ou d'origine |
| Sous-titres | Dans la langue de ton choix, dans la vidéo et dans un fichier à côté |
| Paroles | Ajoutées au MP3 et enregistrées dans un fichier synchronisé |
| Passages sponsorisés | Retirés des vidéos YouTube, si tu le veux |

| Organiser | |
|---|---|
| File d'attente | Gardée quand tu fermes l'app, avec pause, reprise et nouvel essai |
| Historique | Recherche, filtres, retéléchargement, export |
| Conversion | 11 types de fichiers acceptés, 9 formats de sortie, un dossier entier d'un coup |
| Téléphone | Envoie le fichier sur ton téléphone avec un QR code |
| Extension pour navigateur | Un bouton sur les vidéos dans Chrome, Edge et Brave |
| Apparence | Clair, sombre ou automatique, trois couleurs |

## Sites pris en charge

| Site | Ce qui marche |
|---|---|
| YouTube, YouTube Music | Vidéos, Shorts, playlists, albums, directs, recherche |
| Spotify | Titres, albums et playlists, avec une clé gratuite ([comment faire](#spotify)) |
| Deezer | Titres, albums et playlists, sans compte |
| TikTok, Instagram, Facebook, X, Reddit | Vidéos publiques |
| Twitch | Directs, rediffusions et clips |
| Vimeo, Dailymotion, Bilibili | Vidéos |
| Plus de 1 000 autres | Voir la [liste complète](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) |

Les musiques de Spotify et de Deezer ne sont pas prises sur ces services : chaque titre est retrouvé sur YouTube Music et téléchargé de là.

Les services protégés comme Netflix, Disney+ ou Prime Video ne marchent pas, et ne marcheront pas. Les sites changent aussi souvent : si l'un d'eux ne marche plus, une mise à jour de yt-dlp règle en général le problème.

## Installation

| Ordinateur | Fichier | Il te faut |
|---|---|---|
| Windows | `MediaGrabber_Setup_v2.7.1.exe` | Windows 10 ou 11 |
| Mac avec une puce Apple (M1 ou plus récent) | `MediaGrabber_v2.7.1_Mac_Apple.dmg` | macOS 13 ou plus récent |
| Mac avec un processeur Intel | `MediaGrabber_v2.7.1_Mac_Intel.dmg` | macOS 12 ou plus récent |

Tous les fichiers sont sur la [page des versions](https://github.com/TGGSIO/MediaGrabber/releases/latest).

Les liens Spotify ne marchent pas sur un Mac avec un processeur Intel.

### Windows

1. Télécharge le fichier et lance-le.
2. Choisis ta langue : l'app prendra la même.
3. Suis les étapes. Pas besoin des droits administrateur.

> **« Windows a protégé votre ordinateur » ?** C'est normal : l'installateur n'est pas signé, car un certificat se paie chaque année. Clique sur « Informations complémentaires », puis « Exécuter quand même ».

L'app utilise WebView2, un composant gratuit de Microsoft déjà présent sur Windows 11 et sur la plupart des PC Windows 10. S'il manque, l'app ouvre sa page de téléchargement.

### Mac

1. Regarde quel Mac tu as : menu Pomme, « À propos de ce Mac ».
2. Télécharge le fichier qui correspond et ouvre-le.
3. Glisse MediaGrabber dans Applications, puis ouvre-le depuis ce dossier.
4. macOS le bloque la première fois, car l'app n'est pas signée par Apple. Ouvre Réglages Système, « Confidentialité et sécurité », descends et clique sur « Ouvrir quand même ».

L'app démarre en français. Pour changer, clique sur **FR** en bas à gauche et choisis ta langue.

### Vérifier le fichier téléchargé

L'empreinte SHA-256 de chaque fichier est sur la page de sa version. Pour la comparer à la tienne :

```powershell
Get-FileHash .\MediaGrabber_Setup_v2.7.1.exe
```

```bash
shasum -a 256 MediaGrabber_v2.7.1_Mac_Apple.dmg
```

### Mettre à jour

L'app cherche une nouvelle version à chaque ouverture. Si tu cliques sur **Plus tard**, elle ne te reparle plus de cette version pendant une semaine. Sur Windows, clique sur **Installer** : elle se ferme, se met à jour et se rouvre. Sur Mac, elle ouvre la page de téléchargement. Tes réglages et ton historique sont conservés.

yt-dlp, le moteur de téléchargement, se met à jour tout seul en arrière-plan.

### Désinstaller

- **Windows** : Paramètres, « Applications », « Applications installées », MediaGrabber, « Désinstaller ».
- **Mac** : glisse MediaGrabber du dossier Applications vers la Corbeille.

Tes fichiers téléchargés restent à leur place. Tes réglages et ton historique aussi : pour les effacer, supprime le dossier indiqué dans [Où sont rangées tes données](#où-sont-rangées-tes-données).

## Guide d'utilisation

### Télécharger une vidéo ou une musique

1. Copie le lien de la vidéo dans ton navigateur.
2. Dans **Télécharger**, clique sur **Coller**. L'app affiche le titre, la durée et les qualités disponibles.
3. Choisis vidéo ou audio, puis la qualité. L'app retient ton choix.
4. Vérifie le dossier sur la ligne **Enregistrer dans**. Au départ, c'est ton dossier Téléchargements.
5. Clique sur **Télécharger**. À la fin, **Ouvrir le dossier** t'amène au fichier.

Si tu as déjà téléchargé ce lien, l'app te le dit et te montre le dossier.

### Chercher sans lien

Écris un titre à la place du lien, puis appuie sur Entrée. Clique sur un résultat pour choisir son format.

<p align="center"><img src="images/fr/search.webp" width="760" alt="Résultats de recherche pour un titre"></p>

### Playlists et albums

Colle le lien de la playlist. Au départ, tout est téléchargé, dans un dossier au nom de la playlist. Pour une playlist YouTube, clique sur **Choisir** pour cocher seulement les titres que tu veux.

Si tu retélécharges la même playlist plus tard, seuls les nouveaux titres sont ajoutés.

<p align="center"><img src="images/fr/playlist.webp" width="760" alt="Choix des titres d'une playlist"></p>

### Garder seulement un extrait

1. Active **Garder seulement un extrait**.
2. Écris le début et la fin, par exemple `80`, `1:20` ou `1:02:03`. Ou clique sur **Images** et fais glisser sur les images de la vidéo. Si la vidéo a des chapitres, tu peux aussi en choisir un.
3. Pour un deuxième extrait, clique sur **Ajouter un autre extrait**. Chaque extrait devient un fichier.

<p align="center"><img src="images/fr/clip.webp" width="760" alt="Choix d'un extrait en faisant glisser sur les images de la vidéo"></p>

### File d'attente, pause et reprise

Clique sur **Ajouter à la file** pour préparer plusieurs téléchargements, puis sur **Tout télécharger**. Tu peux aussi cliquer sur **Importer une liste de liens** pour ajouter un fichier texte avec un lien par ligne.

Le bouton pause arrête un téléchargement sans perdre ce qui est déjà arrivé. La file est gardée quand tu fermes l'app : tu peux finir le lendemain. **Réessayer les échecs** relance tout ce qui a raté.

Les extraits et les directs ne peuvent pas être mis en pause.

Pendant un téléchargement, tu peux activer **Éteindre l'ordinateur à la fin**. Tu as ensuite une minute pour changer d'avis. L'app ne retient jamais ce choix.

<p align="center"><img src="images/fr/queue.webp" width="760" alt="La file d'attente, en mode sombre"></p>

### Directs et langue du son

- **Direct** : colle son lien et clique sur **Enregistrer le direct**. Clique sur **Arrêter et garder** quand tu veux : la vidéo est gardée.
- **Langue du son** : quand une vidéo en a plusieurs, une ligne **Langue du son** apparaît. La version d'origine est choisie au départ.

### Convertir des fichiers

Dans **Convertir**, dépose des fichiers ou un dossier entier, choisis le format et clique sur **Convertir**. Tes fichiers de départ ne sont pas modifiés.

Si un fichier du même nom est déjà dans le dossier d'arrivée, il est gardé : le nouveau prend un numéro, par exemple « titre (2) ». Tes fichiers ne sont jamais écrasés.

<p align="center"><img src="images/fr/convert.webp" width="760" alt="L'onglet Convertir avec quatre fichiers"></p>

### Historique

**Historique** garde la liste de tes téléchargements. Tu peux chercher, filtrer par type ou par site, ouvrir le dossier, retélécharger, ou tout exporter dans un fichier CSV qui s'ouvre avec Excel. Effacer l'historique ne supprime pas tes fichiers.

<p align="center"><img src="images/fr/history.webp" width="760" alt="L'onglet Historique"></p>

### Envoyer vers le téléphone

À la fin d'un téléchargement, clique sur **Envoyer vers le téléphone** et scanne le code avec ton téléphone. Les deux appareils doivent être sur le même Wi-Fi. Seuls les fichiers que tu viens de télécharger sont accessibles, à une adresse difficile à deviner, jusqu'à ce que tu cliques sur **Arrêter le partage**.

<p align="center"><img src="images/fr/phone.webp" width="760" alt="Le QR code affiché après un téléchargement"></p>

### Raccourcis

| Action | Comment |
|---|---|
| Chercher, ou valider | Entrée |
| Effacer le lien, fermer un menu | Échap |
| Déplacer le début ou la fin d'un extrait d'une seconde | Flèches haut et bas, ou molette de la souris |
| Le déplacer de 10 secondes | Maj avec les flèches |
| Ajouter des liens | Dépose un lien ou un fichier texte sur la fenêtre |
| Convertir des fichiers | Dépose des vidéos, des musiques ou un dossier sur la fenêtre |

## Extension pour navigateur

L'extension est un petit bouton ajouté à ton navigateur. Elle est fournie avec l'app, à partir de la version 2.6.

Un bouton apparaît quand tu passes la souris sur une vidéo de YouTube, Twitch, TikTok, X, Instagram, Facebook, Reddit, Vimeo, Dailymotion ou Bilibili. Un clic envoie la vidéo à MediaGrabber, qui s'ouvre tout seul s'il est fermé.

<p align="center"><img src="images/fr/extension.webp" width="760" alt="Le bouton de l'extension sur une vidéo"></p>

**Pour l'installer** dans Chrome, Edge ou Brave :

1. Dans l'app, ouvre **Réglages**, **Extension pour navigateur**, et clique sur **Installer**. Une fenêtre s'ouvre avec un dossier nommé « Extension MediaGrabber ».
2. Dans ton navigateur, écris `chrome://extensions` dans la barre d'adresse.
3. Active le « Mode développeur » sur cette page.
4. Glisse le dossier sur la page.
5. Ouvre une vidéo, sur YouTube par exemple, et passe la souris dessus : le bouton apparaît en haut à gauche.

<p align="center"><img src="images/fr/extension-install.webp" width="760" alt="Installation de l'extension : le bouton Installer dans les Réglages, puis le dossier glissé sur la page du navigateur"></p>

**Deux autres façons de s'en servir :**

- Clic droit sur un lien ou une page, puis **Télécharger avec MediaGrabber**.
- Clique sur l'icône de MediaGrabber dans la barre du navigateur : **Ouvrir dans MediaGrabber** te laisse choisir le format, **Télécharger tout de suite** reprend le dernier. Tu peux aussi y masquer le bouton sur les vidéos.

L'extension donne seulement le lien à l'app de ton ordinateur. Elle n'envoie rien sur internet.

## Spotify et Deezer

### Spotify

Spotify demande une clé gratuite. Tu la crées une seule fois, en 2 minutes :

1. Ouvre la [page développeur de Spotify](https://developer.spotify.com/dashboard) et connecte-toi.
2. Clique sur « Create app » et donne un nom, par exemple MediaGrabber.
3. Dans « Redirect URI », écris `http://localhost:8888/callback`
4. Copie le Client ID et le Client Secret dans **Réglages**, **Spotify**.

Colle ensuite le lien d'un titre, d'un album ou d'une playlist. La musique arrive en MP3, avec sa pochette. Sur Mac, les liens Spotify demandent une puce Apple.

### Deezer

Rien à régler : colle le lien d'un titre, d'un album ou d'une playlist. Si des titres sont introuvables, l'app en écrit la liste dans un fichier texte, dans le même dossier.

## Réglages

<p align="center"><img src="images/fr/settings.webp" width="760" alt="L'onglet Réglages"></p>

| Réglage | À quoi il sert | Au départ |
|---|---|---|
| **Thème**, **Couleur** | Clair, sombre ou comme ton ordinateur ; bleu, vert ou bleu foncé | Sombre, bleu |
| **Langue** | Langue de l'app | Celle de l'installateur |
| **Vitesse maximale** | Limite les téléchargements, de 1 à 20 Mo/s | Illimitée |
| **Playlists : ne prendre que les nouveautés** | Passe les titres que tu as déjà | Activé |
| **Proposer les liens copiés** | Propose de télécharger un lien dès que tu le copies | Activé (Mac : désactivé) |
| **Empêcher la mise en veille** | L'ordinateur reste réveillé pendant les téléchargements. L'écran peut s'éteindre | Désactivé |
| **Compatible partout** | Pour les iPhone, les télés et les appareils anciens. Le plus souvent, 1080p au maximum | Désactivé |
| **Sous-titres** | Officiels seulement, ou automatiques aussi | Aucun |
| **Langue des sous-titres** | 25 langues. Visible quand les sous-titres sont activés | Celle de l'app |
| **Garder les chapitres** | Pour passer d'une partie à l'autre de la vidéo, si elle a des chapitres | Désactivé |
| **Couper les passages sponsorisés** | Retire les passages signalés sur SponsorBlock | Désactivé |
| **Ajouter les paroles aux musiques** | Cherche les paroles de chaque chanson | Activé |
| **Même volume pour toutes les chansons** | Les chansons trop fortes sont baissées, les trop faibles sont montées | Désactivé |
| **Corriger les infos des chansons** | À la fin, un bouton permet de changer le titre, l'artiste et la pochette | Désactivé |
| **Utiliser la connexion du navigateur** | Utilise ta connexion pour les vidéos qui la demandent | Aucun |
| **Titres téléchargés en même temps** | Titres Deezer téléchargés en même temps, de 1 à 10 | 3 |
| **Vérifier automatiquement** | Cherche les nouvelles versions de l'app et de yt-dlp | Activé |

## Formats

| Télécharger | Bon à savoir |
|---|---|
| MP4, meilleure qualité | La plus haute qualité de la vidéo, jusqu'à la 4K. Le fichier peut être lourd |
| MP4 1440p, 1080p, 720p, 480p | Si cette qualité n'existe pas, l'app prend la plus proche en dessous et te le dit |
| MP3 320 ou 192 kbit/s | Marche partout |
| M4A | Plus léger que le MP3 à qualité égale |
| WAV | Fichier lourd, pour le montage. Il n'améliore pas le son d'origine |

| Convertir | Formats |
|---|---|
| Depuis | MP4, MKV, WEBM, AVI, MOV, MP3, M4A, WAV, FLAC, OGG, OPUS |
| Vers | MP3, MP4, WAV, M4A, AVI, MKV, WEBM, OGG, FLAC |

## Dépannage

| Problème | Solution |
|---|---|
| YouTube demande une connexion, ou te prend pour un robot | Dans **Réglages**, **YouTube**, active **Utiliser la connexion du navigateur** et choisis le navigateur où tu es connecté. Firefox est le plus fiable |
| La connexion du navigateur ne peut pas être lue | Ferme complètement le navigateur, ou choisis Firefox ou un fichier cookies.txt |
| Un téléchargement échoue | Réessaie. Ensuite, dans **Réglages**, **Mises à jour**, clique sur **Vérifier maintenant** et relance l'app |
| Une vidéo ne se lit pas, ou n'a pas de son | Ton lecteur ne connaît pas son format. Ouvre-la avec [VLC](https://www.videolan.org), ou convertis-la en MP4 dans l'app. Pour les prochaines vidéos, active **Compatible partout** dans les Réglages |
| Les liens Spotify ne marchent pas | Vérifie ta clé dans **Réglages**, **Spotify** |
| Le bouton de l'extension n'apparaît pas | Recharge la page. Vérifie ensuite qu'il est activé, en cliquant sur l'icône de MediaGrabber dans le navigateur |
| L'extension dit que l'app ne répond pas | Ouvre l'app, puis **Réglages**, **Extension pour navigateur**, et clique de nouveau sur **Installer** |
| Le téléphone n'ouvre pas la page | Mets les deux appareils sur le même Wi-Fi, et autorise MediaGrabber si le pare-feu Windows le demande |

Si le problème continue, [signale-le](#signaler-un-problème).

## Vie privée et sécurité

MediaGrabber ne récolte rien : pas de compte, pas de statistiques, pas de publicité. L'app contacte seulement ces services :

| Service | Pourquoi | Quand |
|---|---|---|
| Le site de la vidéo | Pour la télécharger | Quand tu colles un lien |
| YouTube | Pour chercher, et retrouver les musiques de Spotify et Deezer | Quand tu cherches ou télécharges |
| GitHub | Pour chercher les mises à jour | À chaque ouverture de l'app, désactivable |
| Spotify, Deezer | Pour lire les titres d'un album ou d'une playlist | Avec leurs liens |
| [LRCLIB](https://lrclib.net) | Pour trouver les paroles, avec l'artiste et le titre | Avec les musiques, désactivable |
| [SponsorBlock](https://sponsor.ajay.app) | Pour connaître les passages sponsorisés | Seulement si tu l'actives |

### Où sont rangées tes données

| Ordinateur | Réglages, historique et journaux |
|---|---|
| Windows | `%APPDATA%\MediaGrabber` |
| Mac | `~/Library/Application Support/MediaGrabber` |

Ta clé Spotify est gardée dans ce dossier et sert seulement avec Spotify. Elle est chiffrée sur Windows, mais pas sur Mac.

## Questions

<details>
<summary>C'est vraiment gratuit ?</summary>

Oui. Il n'y a ni version payante, ni pub, ni demande de don dans l'app.

</details>

<details>
<summary>Est-ce légal ?</summary>

L'app est un outil. Ce qui compte, c'est ce que tu télécharges : tes propres vidéos, des contenus libres ou des contenus que tu as l'autorisation d'enregistrer ne posent pas de problème. Le droit d'auteur et les conditions de chaque site s'appliquent toujours, et ils changent d'un pays à l'autre.

</details>

<details>
<summary>Pourquoi mon antivirus ou Windows affiche un avertissement ?</summary>

Parce que l'app n'est pas signée et que peu de gens l'ont encore téléchargée. Tu peux lire tout le code ici, fabriquer l'app toi-même, ou comparer l'empreinte de ton fichier avec celle de la page de la version.

</details>

<details>
<summary>Y a-t-il une version pour Android, iPhone ou Linux ?</summary>

Pour Linux, oui : une [version d'essai (bêta)](https://github.com/TGGSIO/MediaGrabber/releases/tag/v2.7.1-linux-beta) est disponible. Pour Android et iPhone, non.

</details>

<details>
<summary>Je peux changer de langue plus tard ?</summary>

Oui. Clique sur les deux lettres en bas à gauche de la fenêtre, même pendant un téléchargement.

</details>

## Pour les développeurs

L'app est écrite en Python. Sa fenêtre affiche une page web locale, grâce à [pywebview](https://pywebview.flowrl.com), qui parle au moteur.

```mermaid
flowchart LR
  E[Extension pour navigateur] -->|lien| M
  P[Interface<br>HTML, CSS, JavaScript] <--> M[Moteur<br>Python]
  M --> Y[yt-dlp et Deno]
  M --> S[spotDL]
  M --> F[FFmpeg]
```

### Lancer depuis le code source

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

Sur Mac, utilise `python3`, et lance `download_mac.py` à la place des trois scripts `download_`.

### Fabriquer les installateurs

| Commande | Résultat |
|---|---|
| `build.bat` | L'app Windows, dans `dist\MediaGrabber\` |
| `build_installer.bat` | L'installateur Windows, dans `installer_output\` (demande [Inno Setup](https://jrsoftware.org/isinfo.php)) |
| `bash build_mac.sh` | L'app Mac et son fichier `.dmg`, sur un Mac |
| `python build_extension.py` | Les fichiers de l'extension |

### Tests

`lancer_tests.bat` lance plus de 500 vérifications : interface, file d'attente, langues, conversion, mises à jour et vrais téléchargements YouTube. Il utilise des dossiers temporaires : tes propres réglages et ton historique ne sont pas touchés. Il faut une connexion internet.

La version Mac est fabriquée et testée sur les Mac de GitHub, par `.github/workflows/mac.yml`.

### Organisation du projet

```
mediagrabber.py             point d'entrée
mediagrabber_app/           stockage, mises à jour, paroles, partage
mediagrabber_app/langues/   traductions
mediagrabber_app/engine/    téléchargements, conversion, historique, réglages
mediagrabber_app/window/    la fenêtre (Windows et Mac)
mediagrabber_app/web/       l'interface
extension/                  l'extension pour navigateur
installateur/               textes de l'installateur, pour les langues absentes d'Inno Setup
tests/                      tests automatiques
```

### Ajouter une langue

1. Copie `mediagrabber_app/langues/es.py` et traduis ses textes.
2. Ajoute la langue à `LANGUAGES` et `_MORE` dans `mediagrabber_app/i18n.py`, à `LOCALES` dans `mediagrabber_app/web/js/base.js`, et à `LANGUAGES` dans `gen_build_files.py`.
3. Traduis `extension/_locales/en/messages.json` dans un nouveau dossier.
4. Lance `python tests/test_app.py` : il signale les textes oubliés.

## Signaler un problème

Ouvre un [ticket](https://github.com/TGGSIO/MediaGrabber/issues) et donne :

- ta version de MediaGrabber et de Windows ou macOS ;
- ce que tu as fait, et le lien s'il n'est pas privé ;
- le rapport d'erreur : **Réglages**, **Aide**, **Rapport d'erreur**, **Copier**.

Relis le rapport avant de le publier : il contient l'activité récente de l'app, liens compris. Ne publie jamais ta clé Spotify ni un fichier cookies.txt.

Les corrections de traduction sont aussi les bienvenues : aucune n'a encore été relue par une personne dont c'est la langue.

## Remerciements

| Projet | Rôle | Licence |
|---|---|---|
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Téléchargements | Unlicense |
| [FFmpeg](https://ffmpeg.org) | Conversion et extraits | GPL |
| [spotDL](https://github.com/spotDL/spotify-downloader) | Liens Spotify | MIT |
| [Deno](https://deno.com) | Aide yt-dlp avec YouTube | MIT |
| [pywebview](https://pywebview.flowrl.com) | La fenêtre | BSD |
| [LRCLIB](https://lrclib.net) | Paroles | Service gratuit |
| [SponsorBlock](https://sponsor.ajay.app) | Passages sponsorisés | CC BY-NC-SA 4.0 |
| [Inter](https://rsms.me/inter/) | Police | OFL |

## Licence et mentions légales

MediaGrabber est distribué sous [licence MIT](../LICENSE).

Ne télécharge que ce que tu as le droit de télécharger. Respecte le droit d'auteur et les conditions d'utilisation de chaque site. MediaGrabber n'est lié à aucun des sites et marques cités ici. Les vidéos montrées dans les images sont des exemples inventés.
