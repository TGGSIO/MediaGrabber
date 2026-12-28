"""Textes de l'interface et tables de formats.

Ici, le français et l'anglais côte à côte. Les autres langues : un fichier chacune dans langues/.
Ajouter une langue = son fichier, une entrée dans LANGUAGES et _MORE, locale() dans web/js/base.js, une ligne dans gen_build_files.py (installateur).
"""

import re

from .langues import ar, bn, de, es, fa, hi, id as indonesien, it, ja, ko, nl, pl, pt, ru, sw, ta, th, tl, tr, uk, ur, vi, zh
from .paths import INSTALL_LANG

LANGUAGES = [("FR", "Français"), ("EN", "English"), ("ES", "Español"), ("DE", "Deutsch"), ("IT", "Italiano"), ("PT", "Português"),
             ("NL", "Nederlands"), ("PL", "Polski"), ("TR", "Türkçe"), ("RU", "Русский"), ("UK", "Українська"),
             ("AR", "العربية"), ("FA", "فارسی"), ("UR", "اردو"), ("HI", "हिन्दी"), ("BN", "বাংলা"),
             ("TA", "தமிழ்"), ("ZH", "简体中文"), ("JA", "日本語"), ("KO", "한국어"), ("VI", "Tiếng Việt"),
             ("TH", "ไทย"), ("ID", "Bahasa Indonesia"), ("TL", "Filipino"), ("SW", "Kiswahili")]
_MORE = {"ES": es, "DE": de, "IT": it, "PT": pt, "NL": nl, "PL": pl, "TR": tr, "RU": ru, "UK": uk, "AR": ar, "FA": fa, "UR": ur, "HI": hi, "BN": bn,
         "TA": ta, "ZH": zh, "JA": ja, "KO": ko, "VI": vi, "TH": th, "ID": indonesien, "TL": tl, "SW": sw}

_T = {
    # ── Cadre ────────────────────────────────────────────────────────────────
    "nav_dl": ("Télécharger", "Download"),
    "nav_conv": ("Convertir", "Convert"),
    "nav_hist": ("Historique", "History"),
    "nav_set": ("Réglages", "Settings"),
    "to_dark": ("Passer en sombre", "Switch to dark"),
    "to_light": ("Passer en clair", "Switch to light"),
    "win_min": ("Réduire", "Minimize"),
    "win_max": ("Agrandir", "Maximize"),
    "win_close": ("Fermer", "Close"),
    "ok": ("OK", "OK"),
    "cancel": ("Annuler", "Cancel"),
    "close": ("Fermer", "Close"),
    "modify": ("Modifier", "Change"),
    "remove": ("Retirer", "Remove"),
    "error": ("Erreur", "Error"),
    "error_title": ("Une erreur s'est produite", "Something went wrong"),
    "error_unexpected": ("Elle a été enregistrée. Tu peux copier le rapport dans Réglages, partie Aide.",
                         "It was logged. You can copy the report in Settings, under Help."),
    "quit_title": ("Quitter pendant le téléchargement ?", "Quit while downloading?"),
    "quit_text": ("Le téléchargement en cours sera arrêté.", "The current download will be stopped."),
    "quit_conv_title": ("Quitter pendant la conversion ?", "Quit while converting?"),
    "quit_conv_text": ("La conversion en cours sera arrêtée.", "The current conversion will be stopped."),
    "quit_go": ("Quitter", "Quit"),
    "drop_here": ("Dépose ici tes liens ou tes fichiers", "Drop your links or files here"),
    "warn_ffmpeg": ("ffmpeg est introuvable : la conversion et les formats audio ne marcheront pas. "
                    "Réinstalle MediaGrabber pour le remettre.",
                    "ffmpeg is missing: conversion and audio formats will not work. "
                    "Reinstall MediaGrabber to restore it."),

    # ── Télécharger ──────────────────────────────────────────────────────────
    "dl_title": ("Que veux-tu télécharger ?", "What do you want to download?"),
    "dl_ph": ("Colle un lien ou cherche un titre", "Paste a link or search for a title"),
    "dl_ph_more": ("Un autre lien ou un autre titre", "Another link or another title"),
    "dl_under": ("Une vidéo, une musique ou une playlist, depuis plus de 1 000 sites.",
                 "A video, a song or a playlist, from more than 1,000 sites."),
    "dl_import": ("Importer une liste de liens", "Import a list of links"),
    "paste": ("Coller", "Paste"),
    "clear_link": ("Effacer", "Clear"),
    "link_label": ("Lien ou titre", "Link or title"),
    "search_go": ("Rechercher", "Search"),
    "searching": ("Recherche sur YouTube", "Searching YouTube"),
    "search_none": ("Aucun résultat. Essaie avec d'autres mots.", "No results. Try other words."),
    "search_fail": ("La recherche n'a pas marché. Vérifie ta connexion et réessaie.", "The search did not work. Check your connection and try again."),
    "search_back": ("Résultats", "Results"),
    "reading": ("Lecture du lien", "Reading the link"),
    "bad_link": ("Ce n'est pas un lien. Il doit commencer par https://", "This is not a link. It must start with https://"),
    "clip_empty": ("Aucun lien n'est copié pour le moment.", "No link has been copied yet."),
    "no_preview": ("Aperçu indisponible, tu peux quand même essayer de le télécharger.",
                   "No preview available, you can still try to download it."),
    "sp_preview": ("Musique Spotify, téléchargée en MP3.", "Spotify music, downloaded as MP3."),
    "dz_preview": ("Musique Deezer, retrouvée sur YouTube Music.", "Deezer music, found on YouTube Music."),
    "up_to": ("jusqu'à {res}", "up to {res}"),
    "pl_count": ("{n} éléments", "{n} items"),
    "fmt": ("Format", "Format"),
    "video": ("Vidéo", "Video"),
    "audio": ("Audio", "Audio"),
    "quality": ("Qualité", "Quality"),
    "clip": ("Garder seulement un extrait", "Keep only a clip"),
    "clip_from": ("Début de l'extrait", "Clip start"),
    "clip_to": ("Fin de l'extrait", "Clip end"),
    "clip_to_word": ("à", "to"),
    "film_btn": ("Images", "Pictures"),
    "bar_btn": ("Barre", "Slider"),
    "view_show": ("Choisir l'extrait en le faisant glisser", "Choose the clip by dragging"),
    "clip_len": ("Extrait de {time}", "{time} clip"),
    "chapters": ("Chapitres", "Chapters"),
    "clip_more": ("Ajouter un autre extrait", "Add another clip"),
    "clip_others": ("Autres extraits", "Other clips"),
    "clip_del": ("Retirer cet extrait", "Remove this clip"),
    "clip_go_n": ("Télécharger {n} extraits", "Download {n} clips"),
    "clip_add_n": ("Ajouter {n} extraits", "Add {n} clips"),
    "pl_titles": ("Titres", "Tracks"),
    "pl_all": ("Tous", "All"),
    "pl_some": ("{n} sur {total}", "{n} of {total}"),
    "pl_pick": ("Choisir", "Choose"),
    "pl_check": ("Tout cocher", "Select all"),
    "pl_uncheck": ("Tout décocher", "Select none"),
    "pl_wait": ("Lecture des titres", "Reading the tracks"),
    "pl_none": ("Les titres n'ont pas pu être lus.", "The tracks could not be read."),
    "pl_go_1": ("Télécharger 1 titre", "Download 1 track"),
    "pl_go_n": ("Télécharger {n} titres", "Download {n} tracks"),
    "pl_picked": ("titres choisis : {n}", "chosen tracks: {n}"),
    "had": ("Déjà téléchargé le {date}", "Already downloaded on {date}"),
    "save_in": ("Enregistrer dans", "Save in"),
    "about_size": ("Environ {size}", "About {size}"),
    "q_lower": ("{want} indisponible, tu auras {res}", "{want} unavailable, you will get {res}"),
    "queue_add": ("Ajouter à la file", "Add to queue"),
    "dl_go": ("Télécharger", "Download"),
    "next": ("Ensuite", "Up next"),
    "queue": ("File d'attente", "Queue"),
    "queue_start": ("Tout télécharger", "Download all"),
    "queue_retry_all": ("Réessayer les échecs", "Try failed ones again"),
    "queue_clear_done": ("Retirer les terminés", "Remove finished"),
    "queue_dup": ("Ce lien est déjà dans la file.", "This link is already in the queue."),
    "queue_added": ("Ajouté à la file", "Added to the queue"),
    "st_done": ("Téléchargé", "Downloaded"),
    "st_error": ("Échec", "Failed"),
    "st_cancelled": ("Annulé", "Cancelled"),
    "st_paused": ("En pause", "Paused"),
    "pause": ("Mettre en pause", "Pause"),
    "resume": ("Reprendre", "Resume"),
    "paused": ("En pause", "Paused"),
    "paused_at": ("En pause à {pct} %", "Paused at {pct}%"),
    "lang": ("Langue du son", "Sound language"),
    "lang_first": ("version d'origine", "original version"),
    "lang_desc": ("{name} (audiodescription)", "{name} (audio description)"),
    "live": ("En direct", "Live"),
    "live_go": ("Enregistrer le direct", "Record the live stream"),
    "live_stop": ("Arrêter et garder", "Stop and keep"),
    "live_since": ("Durée {time}, {size}", "Length {time}, {size}"),
    "retry": ("Réessayer", "Try again"),
    "log": ("Journal", "Log"),
    "log_clear": ("Effacer le journal", "Clear the log"),
    "of_size": ("{done} sur {total}", "{done} of {total}"),
    "eta": ("{speed}, encore {time}", "{speed}, {time} left"),
    "track_n": ("Élément {i} sur {n}", "Item {i} of {n}"),
    "done_one": ("Téléchargé, {size}", "Downloaded, {size}"),
    "done_n": ("{n} fichiers téléchargés, {size}", "{n} files downloaded, {size}"),
    "done_some": ("{ok} réussis, {bad} en échec", "{ok} succeeded, {bad} failed"),
    "done_sync": ("Tout est déjà à jour", "Everything is already up to date"),
    "failed": ("Le téléchargement a échoué", "The download failed"),
    "cancelled": ("Téléchargement annulé", "Download cancelled"),
    "open_folder": ("Ouvrir le dossier", "Open folder"),
    "qr_btn": ("Envoyer vers le téléphone", "Send to phone"),
    "qr_scan": ("Scanne ce code avec ton téléphone", "Scan this code with your phone"),
    "qr_wifi": ("Les deux appareils doivent être sur le même Wi-Fi.", "Both devices must be on the same Wi-Fi."),
    "qr_stop": ("Arrêter le partage", "Stop sharing"),
    "qr_none": ("Il n'y a aucun fichier à partager.", "There is no file to share."),
    "clip_seen": ("Lien copié", "Link copied"),
    "imported": ("Liens ajoutés à la file : {n}", "Links added to the queue: {n}"),
    "import_empty": ("Ce fichier ne contient aucun nouveau lien. Il faut un lien par ligne.",
                     "This file has no new link. It needs one link per line."),
    "import_dialog": ("Liste de liens", "List of links"),
    "no_ffmpeg": ("ffmpeg est introuvable, ce format est impossible pour le moment.",
                  "ffmpeg is missing, this format is not possible for now."),
    "clip_invalid": ("Temps invalide. Écris par exemple 80, 1:20 ou 1:02:03, avec la fin après le début.",
                     "Invalid time. Write for example 80, 1:20 or 1:02:03, with the end after the start."),
    "spot_no_key": ("Il faut une clé Spotify gratuite. Ajoute-la dans Réglages, partie Spotify.",
                    "You need a free Spotify key. Add it in Settings, under Spotify."),
    "go_settings": ("Ouvrir les réglages", "Open settings"),

    # ── Convertir ────────────────────────────────────────────────────────────
    "conv_title": ("Que veux-tu convertir ?", "What do you want to convert?"),
    "conv_drop": ("Dépose tes vidéos ou tes musiques ici", "Drop your videos or music here"),
    "conv_files": ("Choisir des fichiers", "Choose files"),
    "conv_folder": ("Choisir un dossier", "Choose a folder"),
    "conv_add": ("Ajouter", "Add"),
    "conv_to": ("Convertir en", "Convert to"),
    "conv_go": ("Convertir", "Convert"),
    "conv_n": ("{n} fichiers", "{n} files"),
    "conv_1": ("1 fichier", "1 file"),
    "conv_running": ("Conversion {i} sur {n}", "Converting {i} of {n}"),
    "conv_done_1": ("Conversion terminée", "Conversion complete"),
    "conv_done_n": ("{ok} fichiers convertis sur {n}", "{ok} of {n} files converted"),
    "conv_failed": ("La conversion a échoué", "The conversion failed"),
    "conv_cancelled": ("Conversion annulée", "Conversion cancelled"),
    "conv_none": ("Aucun fichier vidéo ou audio ici.", "No video or audio file here."),
    "conv_new": ("Convertir autre chose", "Convert something else"),
    "conv_types": ("Vidéos et musiques", "Videos and music"),
    "all_files": ("Tous les fichiers", "All files"),

    # ── Historique ───────────────────────────────────────────────────────────
    "hist_search": ("Rechercher", "Search"),
    "hist_all": ("Tout", "All"),
    "hist_src_all": ("Tous les sites", "All sites"),
    "hist_sum": ("{total} téléchargements, dont {week} cette semaine", "{total} downloads, {week} this week"),
    "hist_sum_1": ("1 téléchargement", "1 download"),
    "hist_top": ("Site préféré : {site}", "Favorite site: {site}"),
    "hist_found": ("{n} résultats sur {total}", "{n} results out of {total}"),
    "hist_empty": ("Rien pour le moment", "Nothing yet"),
    "hist_empty_t": ("Tes téléchargements apparaîtront ici.", "Your downloads will appear here."),
    "hist_none": ("Aucun résultat", "No results"),
    "hist_none_t": ("Essaie un autre mot ou un autre filtre.", "Try another word or another filter."),
    "hist_more": ("Afficher {n} de plus", "Show {n} more"),
    "today": ("Aujourd'hui", "Today"),
    "yesterday": ("Hier", "Yesterday"),
    "no_date": ("Sans date", "No date"),
    "redl": ("Télécharger à nouveau", "Download again"),
    "hist_del": ("Retirer de l'historique", "Remove from history"),
    "hist_export": ("Exporter", "Export"),
    "hist_exported": ("Historique exporté", "History exported"),
    "hist_clear": ("Tout effacer", "Clear all"),
    "hist_clear_q": ("Effacer tout l'historique ?", "Clear the whole history?"),
    "hist_clear_t": ("Les fichiers téléchargés restent sur ton ordinateur. Seule cette liste est effacée.",
                     "Downloaded files stay on your computer. Only this list is cleared."),
    "csv_header": ("Date;Titre;Format;Dossier;URL", "Date;Title;Format;Folder;URL"),
    "text_file": ("Texte", "Text"),

    # ── Réglages ─────────────────────────────────────────────────────────────
    "g_look": ("Apparence", "Appearance"),
    "s_theme": ("Thème", "Theme"),
    "light": ("Clair", "Light"),
    "dark": ("Sombre", "Dark"),
    "s_color": ("Couleur", "Color"),
    "c_blue": ("Bleu", "Blue"),
    "c_green": ("Vert", "Green"),
    "c_dark-blue": ("Bleu foncé", "Dark blue"),
    "s_lang": ("Langue", "Language"),
    "g_dl": ("Téléchargement", "Downloads"),
    "s_subs": ("Sous-titres", "Subtitles"),
    "sub_none": ("Aucun", "None"),
    "sub_auto": ("Tous, même automatiques", "All, including automatic"),
    "sub_all": ("Officiels seulement", "Official only"),
    "s_sub_lang": ("Langue des sous-titres", "Subtitle language"),
    "s_limit": ("Vitesse maximale", "Maximum speed"),
    "unlimited": ("Illimitée", "Unlimited"),
    "s_sync": ("Playlists : ne prendre que les nouveautés", "Playlists: only get what is new"),
    "s_sync_t": ("Si tu retélécharges une playlist, les titres déjà présents sont passés.",
                 "When you download a playlist again, tracks you already have are skipped."),
    "s_lyrics": ("Ajouter les paroles aux musiques", "Add lyrics to music"),
    "s_lyrics_t": ("Dans le MP3 et dans un fichier .lrc synchronisé, grâce à LRCLIB.",
                   "In the MP3 and in a synced .lrc file, thanks to LRCLIB."),
    "s_watch": ("Proposer les liens copiés", "Offer copied links"),
    "s_watch_t": ("Quand tu copies un lien YouTube, TikTok, Spotify et autres.",
                  "When you copy a YouTube, TikTok, Spotify or similar link."),
    "s_sponsor": ("Couper les passages sponsorisés", "Cut sponsored parts"),
    "s_sponsor_t": ("Sur YouTube, grâce à SponsorBlock. Les passages sont signalés par d'autres spectateurs.",
                    "On YouTube, thanks to SponsorBlock. The parts are reported by other viewers."),
    "g_yt": ("YouTube", "YouTube"),
    "s_cookies": ("Utiliser la connexion du navigateur", "Use the browser's sign-in"),
    "s_cookies_t": ("Utile si YouTube demande de prouver que tu n'es pas un robot, ou pour les vidéos avec limite "
                    "d'âge. Firefox est le plus fiable. Pour les autres, ferme d'abord le navigateur.",
                    "Useful if YouTube asks you to prove you are not a bot, or for age-restricted videos. "
                    "Firefox is the most reliable. For the others, close the browser first."),
    "ck_none": ("Aucun", "None"),
    "ck_file": ("Fichier cookies.txt", "cookies.txt file"),
    "ck_choose": ("Choisir le fichier", "Choose the file"),
    "ck_missing": ("Aucun fichier choisi", "No file chosen"),
    "g_sp": ("Spotify", "Spotify"),
    "sp_intro": ("Spotify demande une clé gratuite, à créer une seule fois en 2 minutes. "
                 "YouTube Music marche sans clé.",
                 "Spotify needs a free key, created once in 2 minutes. YouTube Music works without a key."),
    "sp_s1": ("Ouvre la page Spotify pour développeurs et connecte-toi.", "Open the Spotify developer page and sign in."),
    "sp_s2": ("Clique sur « Create app » et donne un nom, par exemple MediaGrabber.",
              "Click “Create app” and give it a name, for example MediaGrabber."),
    "sp_s3": ("Dans « Redirect URI », écris http://localhost:8888/callback",
              "In “Redirect URI”, write http://localhost:8888/callback"),
    "sp_s4": ("Copie ici le Client ID et le Client Secret.", "Copy the Client ID and Client Secret here."),
    "sp_open": ("Ouvrir la page Spotify", "Open the Spotify page"),
    "sp_id": ("Client ID", "Client ID"),
    "sp_secret": ("Client Secret", "Client Secret"),
    "sp_secret_t": ("Gardé chiffré sur ce PC.", "Kept encrypted on this PC."),
    "sp_secret_mac": ("Gardé seulement sur ce Mac.", "Kept only on this Mac."),
    "sp_secret_linux": ("Gardé seulement sur cet ordinateur.", "Kept only on this computer."),
    "g_ext": ("Extension pour navigateur", "Browser extension"),
    "ext_intro": ("Un bouton sur les vidéos, dans ton navigateur, pour les envoyer ici en un clic.",
                  "A button on videos in your browser, to send them here in one click."),
    "ext_on": ("Chrome, Edge et Brave", "Chrome, Edge and Brave"),
    "ext_go": ("Installer", "Install"),
    "ext_s1": ("Dans la fenêtre qui vient de s'ouvrir, repère le dossier « Extension MediaGrabber ».",
               "In the window that just opened, find the folder named “Extension MediaGrabber”."),
    "ext_s2": ("Dans ton navigateur, écris chrome://extensions dans la barre d'adresse, puis Entrée.",
               "In your browser, type chrome://extensions in the address bar, then press Enter."),
    "ext_s3": ("Active « Mode développeur » sur cette page.", "Turn on “Developer mode” on that page."),
    "ext_s4": ("Fais glisser le dossier sur la page. C'est prêt : le bouton apparaît quand tu passes la souris sur une vidéo.",
               "Drag the folder onto the page. That's it: the button appears when you move the mouse over a video."),
    "ext_move": ("Glisse d'abord MediaGrabber dans le dossier Applications, puis rouvre-le.",
                 "First drag MediaGrabber into the Applications folder, then open it again."),
    "browser_got": ("Lien reçu du navigateur", "Link received from the browser"),
    "save": ("Enregistrer", "Save"),
    "sp_ok": ("Clé enregistrée", "Key saved"),
    "sp_none": ("Pas de clé", "No key"),
    "sp_partial": ("Il manque le Client ID ou le Client Secret.", "The Client ID or the Client Secret is missing."),
    "sp_how": ("Comment créer la clé", "How to create the key"),
    "g_dz": ("Deezer", "Deezer"),
    "dz_intro": ("Colle un lien Deezer : chaque titre est retrouvé sur YouTube Music. Aucun compte n'est nécessaire.",
                 "Paste a Deezer link: each track is found on YouTube Music. No account needed."),
    "s_parallel": ("Titres téléchargés en même temps", "Tracks downloaded at once"),
    "s_parallel_t": ("Entre 3 et 6, c'est l'idéal. Au-delà de 8, Deezer peut ralentir les demandes.",
                     "3 to 6 is ideal. Above 8, Deezer may slow requests down."),
    "g_upd": ("Mises à jour", "Updates"),
    "u_app": ("MediaGrabber", "MediaGrabber"),
    "u_engine": ("Moteur de téléchargement (yt-dlp)", "Download engine (yt-dlp)"),
    "u_bundled": ("version d'origine", "original version"),
    "u_updated": ("mis à jour", "updated"),
    "u_auto": ("Vérifier automatiquement", "Check automatically"),
    "u_check": ("Vérifier maintenant", "Check now"),
    "u_checking": ("Vérification", "Checking"),
    "u_ok": ("Tout est à jour", "Everything is up to date"),
    "u_engine_ready": ("yt-dlp {v} est prêt, il servira au prochain démarrage.",
                       "yt-dlp {v} is ready, it will be used at the next start."),
    "u_failed": ("La vérification a échoué : {msg}", "The check failed: {msg}"),
    "u_busy": ("La mise à jour sera proposée après le téléchargement.", "The update will be offered after the download."),
    "u_new": ("MediaGrabber {v} est disponible", "MediaGrabber {v} is available"),
    "u_new_t": ("L'application va se fermer, s'installer, puis se rouvrir.",
                "The app will close, install, then reopen."),
    "u_new_src": ("La page de téléchargement va s'ouvrir dans ton navigateur.",
                  "The download page will open in your browser."),
    "u_install": ("Installer", "Install"),
    "u_page": ("Ouvrir la page", "Open the page"),
    "u_later": ("Plus tard", "Later"),
    "u_downloading": ("Mise à jour, {pct} %", "Updating, {pct}%"),
    "g_help": ("Aide", "Help"),
    "h_guide": ("Revoir le guide de bienvenue", "See the welcome guide again"),
    "h_open": ("Ouvrir", "Open"),
    "h_report": ("Rapport d'erreur", "Error report"),
    "h_report_t": ("En cas de problème, copie-le et envoie-le au développeur.",
                   "If something goes wrong, copy it and send it to the developer."),
    "h_copy": ("Copier", "Copy"),
    "h_copied": ("Rapport copié", "Report copied"),
    "h_logs": ("Dossier des journaux", "Logs folder"),
    "h_shortcut": ("Raccourci sur le bureau", "Desktop shortcut"),
    "h_shortcut_go": ("Recréer", "Recreate"),
    "h_shortcut_ok": ("Raccourci créé", "Shortcut created"),
    "h_shortcut_no": ("Possible seulement avec l'application installée.", "Only possible with the installed app."),
    "h_cache": ("Aperçus gardés en mémoire", "Saved previews"),
    "h_cache_go": ("Vider", "Clear"),
    "h_cache_ok": ("Aperçus effacés", "Previews cleared"),
    "made_by": ("Créé par {name}", "Created by {name}"),
    "no_webview": ("Il manque WebView2, un composant gratuit de Microsoft.\n\nSa page de téléchargement va s'ouvrir. "
                   "Installe-le, puis relance MediaGrabber.",
                   "WebView2 is missing, a free Microsoft component.\n\nIts download page will open. "
                   "Install it, then open MediaGrabber again."),

    # ── Guide de bienvenue ───────────────────────────────────────────────────
    "gd_skip": ("Ne plus afficher", "Don't show again"),
    "gd_prev": ("Précédent", "Back"),
    "gd_next": ("Suivant", "Next"),
    "gd_end": ("Commencer", "Get started"),
    "gd0_t": ("Bienvenue dans MediaGrabber", "Welcome to MediaGrabber"),
    "gd0_b": ("Télécharge des vidéos et des musiques depuis YouTube, Spotify, Deezer, TikTok, Twitch "
              "et plus de 1 000 autres sites.\nTu pourras revoir ce guide dans Réglages, partie Aide.",
              "Download videos and music from YouTube, Spotify, Deezer, TikTok, Twitch and more than 1,000 "
              "other sites.\nYou can see this guide again in Settings, under Help."),
    "gd1_t": ("Un lien suffit", "All you need is a link"),
    "gd1_b": ("Copie le lien d'une vidéo dans ton navigateur, puis colle-le ici. "
              "Choisis vidéo ou audio, et télécharge.\n"
              "Une playlist entière marche aussi : elle est rangée dans son propre dossier.",
              "Copy a video's link in your browser, then paste it here. Choose video or audio, and download.\n"
              "A whole playlist works too: it gets its own folder."),
    "gd2_t": ("Spotify, avec une clé gratuite", "Spotify, with a free key"),
    "gd2_b": ("Spotify demande une clé, à créer une seule fois en 2 minutes. "
              "Les étapes sont expliquées dans Réglages, partie Spotify.\n"
              "Sans clé, les liens Spotify ne marchent pas. YouTube Music, lui, n'a besoin de rien.",
              "Spotify needs a key, created once in 2 minutes. The steps are explained in Settings, under Spotify.\n"
              "Without a key, Spotify links do not work. YouTube Music needs nothing."),
    "gd3_t": ("Deezer, sans rien régler", "Deezer, nothing to set up"),
    "gd3_b": ("Colle un lien Deezer : titre, album ou playlist. Chaque morceau est retrouvé sur YouTube Music, "
              "avec son titre, son artiste et sa pochette.\nAucun compte n'est nécessaire.",
              "Paste a Deezer link: track, album or playlist. Each song is found on YouTube Music, "
              "with its title, artist and cover.\nNo account needed."),

    # ── Formats ──────────────────────────────────────────────────────────────
    "fmt_mp4_best": ("MP4, meilleure qualité", "MP4, best quality"),
    "fmt_mp4_1440": ("MP4, 1440p", "MP4, 1440p"),
    "fmt_mp4_1080": ("MP4, 1080p", "MP4, 1080p"),
    "fmt_mp4_720": ("MP4, 720p", "MP4, 720p"),
    "fmt_mp4_480": ("MP4, 480p", "MP4, 480p"),
    "fmt_mp3_320": ("MP3, 320 kbit/s", "MP3, 320 kbps"),
    "fmt_mp3_192": ("MP3, 192 kbit/s", "MP3, 192 kbps"),
    "fmt_wav": ("WAV, sans perte", "WAV, lossless"),
    "fmt_m4a": ("M4A, AAC", "M4A, AAC"),
    # Noms courts du menu Qualité
    "q_mp4_best": ("Meilleure", "Best"),
    "q_mp4_1440": ("1440p (2K)", "1440p (2K)"),
    "q_mp4_1080": ("1080p", "1080p"),
    "q_mp4_720": ("720p", "720p"),
    "q_mp4_480": ("480p", "480p"),
    "q_mp3_320": ("MP3, 320 kbit/s", "MP3, 320 kbps"),
    "q_mp3_192": ("MP3, 192 kbit/s", "MP3, 192 kbps"),
    "q_wav": ("WAV, sans perte", "WAV, lossless"),
    "q_m4a": ("M4A", "M4A"),

    # ── Journal et états, écrits par le moteur ───────────────────────────────
    "notif_done": ("Téléchargement terminé", "Download complete"),
    "w_prepare": ("Préparation", "Getting ready"),
    "w_download": ("Téléchargement", "Downloading"),
    "w_assemble": ("Assemblage de l'image et du son", "Joining picture and sound"),
    "w_audio": ("Conversion en audio", "Converting to audio"),
    "w_finish": ("Finitions", "Finishing up"),
    "w_live": ("Enregistrement du direct", "Recording the live stream"),
    "w_lyrics": ("Recherche des paroles", "Looking for lyrics"),
    "w_spotify": ("Recherche des titres Spotify", "Finding the Spotify tracks"),
    "w_deezer": ("Lecture de la liste Deezer", "Reading the Deezer list"),
    "log_start": ("Lien : {url}", "Link: {url}"),
    "log_resume": ("Reprise : {url}", "Resuming: {url}"),
    "log_lang_no": ("Cette langue n'est pas disponible à cette qualité, le son d'origine est gardé.",
                    "This language is not available at this quality, the original sound is kept."),
    "log_subs_no": ("Sous-titres indisponibles dans cette langue pour cette vidéo.",
                    "Subtitles are not available in this language for this video."),
    "log_saved": ("Enregistré dans {folder}", "Saved in {folder}"),
    "log_folder": ("Dossier : {name}", "Folder: {name}"),
    "log_playlist": ("Playlist de {n} éléments", "Playlist of {n} items"),
    "log_skip": ("Passé : {msg}", "Skipped: {msg}"),
    "log_error": ("Erreur : {msg}", "Error: {msg}"),
    "log_item_error": ("Erreur sur {url} : {msg}", "Error on {url}: {msg}"),
    "log_skipped_n": ("{n} éléments sur {total} n'étaient pas disponibles",
                      "{n} of {total} items were not available"),
    "log_no_file": ("Aucun fichier n'a été créé : la vidéo est indisponible ou l'assemblage a échoué.",
                    "No file was created: the video is unavailable or joining failed."),
    "log_import": ("Liens ajoutés depuis {name} : {n}", "Links added from {name}: {n}"),
    "log_clip": ("Extrait de {start} à {end}", "Clip from {start} to {end}"),
    "log_clip_end": ("la fin", "the end"),
    "log_clip_no": ("Extrait ignoré : possible seulement pour une vidéo seule.",
                    "Clip ignored: only possible for a single video."),
    "log_picked": ("Titres choisis : {n}", "Chosen tracks: {n}"),
    "log_sponsor": ("Passages sponsorisés retirés : {n}", "Sponsored parts removed: {n}"),
    "log_sponsor_no": ("SponsorBlock ne répond pas, la vidéo est gardée entière.", "SponsorBlock is not answering, the video is kept whole."),
    "log_sponsor_fail": ("Les passages sponsorisés n'ont pas pu être retirés, la vidéo est gardée entière.", "The sponsored parts could not be removed, the video is kept whole."),
    "log_uptodate": ("La playlist est déjà à jour, aucun nouveau titre.", "The playlist is up to date, no new track."),
    "log_already": ("Titres déjà présents, passés : {n}", "Tracks already there, skipped: {n}"),
    "log_lyrics_ok": ("Paroles ajoutées", "Lyrics added"),
    "log_lyrics_none": ("Pas de paroles trouvées", "No lyrics found"),
    "hint_cookies": ("YouTube demande une connexion. Active la connexion du navigateur dans Réglages, partie YouTube.",
                     "YouTube asks for a sign-in. Turn on the browser's sign-in in Settings, under YouTube."),
    "hint_cookie_fail": ("Impossible de lire la connexion du navigateur. Ferme-le complètement, "
                         "ou choisis Firefox ou un fichier cookies.txt.",
                         "The browser's sign-in can't be read. Close it completely, "
                         "or choose Firefox or a cookies.txt file."),
    "dz_resolve": ("Lecture du lien court Deezer", "Reading the short Deezer link"),
    "dz_resolved": ("Lien complet : {url}", "Full link: {url}"),
    "dz_resolve_fail": ("Le lien court Deezer n'a pas pu être lu. Ouvre-le dans ton navigateur et colle le lien complet.",
                        "The short Deezer link could not be read. Open it in your browser and paste the full link."),
    "dz_page": ("{done} titres lus sur {total}", "{done} of {total} tracks read"),
    "dz_none": ("Aucun titre trouvé sur Deezer.", "No track found on Deezer."),
    "dz_tracks": ("Titres trouvés sur Deezer : {n}", "Tracks found on Deezer: {n}"),
    "dz_parallel": ("Titres à la fois : {n}", "Tracks at once: {n}"),
    "dz_search": ("Recherche de {name}", "Searching for {name}"),
    "dz_notfound": ("Introuvable sur YouTube Music : {name}", "Not found on YouTube Music: {name}"),
    "dz_ok": ("Téléchargé : {name}", "Downloaded: {name}"),
    "dz_cover_no": ("Pochette impossible à ajouter : {msg}", "Cover could not be added: {msg}"),
    "dz_final": ("Titres téléchargés : {ok} sur {total}", "Tracks downloaded: {ok} of {total}"),
    "dz_missing": ("Titres manquants : {n}, listés dans {file}", "Missing tracks: {n}, listed in {file}"),
    "missing_file": ("pistes_manquantes.txt", "missing_tracks.txt"),
    "missing_header": ("Titres introuvables ({n} sur {total}) :", "Tracks not found ({n} of {total}):"),
    "sp_missing_tool": ("spotDL est introuvable. Réinstalle MediaGrabber.", "spotDL is missing. Reinstall MediaGrabber."),
    "sp_failed": ("spotDL n'a pas réussi à télécharger ce lien.", "spotDL could not download this link."),
}

STRINGS = {"FR": {k: v[0] for k, v in _T.items()}, "EN": {k: v[1] for k, v in _T.items()}}
for _code, _mod in _MORE.items(): STRINGS[_code] = {**STRINGS["EN"], **_mod.TEXTS}


def start_language(config):
    """(langue, marque). Un choix fait dans l'installateur compte une fois, marque à retenir ; ensuite les Réglages décident."""
    try:
        with open(INSTALL_LANG, encoding="ascii") as f: mark = f.read(60).strip()
    except (OSError, ValueError): mark = ""
    if mark[:2] in STRINGS and mark != config.get("install_lang"): return mark[:2], mark
    return (config["lang"] if config.get("lang") in STRINGS else "FR"), None


# ── Formats de téléchargement ────────────────────────────────────────────────
# La config garde la CLÉ (ex. "fmt_mp4_720"), jamais le libellé traduit :
# sinon changer de langue rendait le format enregistré introuvable.

FORMAT_KEYS = ["fmt_mp4_best", "fmt_mp4_1440", "fmt_mp4_1080", "fmt_mp4_720", "fmt_mp4_480",
               "fmt_mp3_320", "fmt_mp3_192", "fmt_wav", "fmt_m4a"]
DEFAULT_FORMAT_KEY = "fmt_mp4_720"

FORMATS_DATA = {
    "fmt_mp4_best": {"format": "bv*+ba/b", "ext": "mp4"},
    "fmt_mp4_1440": {"format": "bv*[height<=1440]+ba/b[height<=1440]/b", "ext": "mp4"},
    "fmt_mp4_1080": {"format": "bv*[height<=1080]+ba/b[height<=1080]/b", "ext": "mp4"},
    "fmt_mp4_720":  {"format": "bv*[height<=720]+ba/b[height<=720]/b",  "ext": "mp4"},
    "fmt_mp4_480":  {"format": "bv*[height<=480]+ba/b[height<=480]/b",  "ext": "mp4"},
    "fmt_mp3_320":  {"format": "bestaudio/best", "ext": "mp3", "audio_only": True, "quality": "320"},
    "fmt_mp3_192":  {"format": "bestaudio/best", "ext": "mp3", "audio_only": True, "quality": "192"},
    "fmt_wav":      {"format": "bestaudio/best", "ext": "wav", "audio_only": True},
    "fmt_m4a":      {"format": "bestaudio[ext=m4a]/bestaudio/best", "ext": "m4a", "audio_only": True},
}

CONV_FMTS = ["MP3", "MP4", "WAV", "M4A", "AVI", "MKV", "WEBM", "OGG", "FLAC"]
THEMES = ["blue", "green", "dark-blue"]

# Libellés des versions 2.x (sans leur emoji) : encore présents dans les anciens réglages
_OLD_LABELS = {
    "MP4 — Meilleure qualité": "fmt_mp4_best", "MP4 — Best quality": "fmt_mp4_best",
    "MP4 — 2K (1440p)": "fmt_mp4_1440", "MP4 — 1080p": "fmt_mp4_1080", "MP4 — 720p": "fmt_mp4_720",
    "MP4 — 480p": "fmt_mp4_480", "MP3 — 320 kbps": "fmt_mp3_320", "MP3 — 192 kbps": "fmt_mp3_192",
    "WAV — Sans perte": "fmt_wav", "WAV — Lossless": "fmt_wav", "M4A — AAC": "fmt_m4a",
}


def _strip_icon(label):
    return re.sub(r"^\W+", "", str(label or ""))


def format_key_from_label(label):
    """Retrouve la clé d'un libellé, ancien ou nouveau, quelle que soit la langue."""
    s = _strip_icon(label)
    if s in _OLD_LABELS:
        return _OLD_LABELS[s]
    for lang in STRINGS:
        for k in FORMAT_KEYS:
            if STRINGS[lang][k] == s:
                return k
    return None


def format_display(label, lang):
    """Libellé d'une ligne d'historique, traduit s'il est connu et toujours sans emoji."""
    key = format_key_from_label(label)
    return STRINGS[lang][key] if key else _strip_icon(label).replace(" — ", ", ")
