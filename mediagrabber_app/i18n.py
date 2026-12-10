"""Textes de l'interface (FR / EN) et tables de formats."""

STRINGS = {
"FR": {
    "url_lbl":"URL de la vidéo","url_ph":"https://www.youtube.com/watch?v=...",
    "paste":"Coller","fmt_lbl":"Format","folder_lbl":"Destination",
    "choose":"Choisir","dl_btn":"Telecharger","cancel_btn":"Annuler",
    "log_lbl":"Journal","clr_log":"Effacer","ready":"Pret",
    "fetching":"Recuperation...","fetching_cached":"Depuis le cache...",
    "done":"Termine !","cancelled":"Annule","error":"Erreur",
    "no_url":"Colle une URL d abord.","no_ffmpeg":"ffmpeg manquant.",
    "speed_lbl":"Vitesse temps reel","qr_btn":"Envoyer sur telephone","qr_title":"Partage local",
    "qr_scan":"Scanne ce QR code avec ton telephone",
    "qr_stop":"Arreter le partage","qr_no_lib":"pip install qrcode[pil]",
    "queue_add":"Ajouter","queue_add_ph":"Colle une URL ici...",
    "queue_start":"Tout telecharger","queue_clear":"Vider",
    "queue_sim":"Simultanes :","queue_empty":"File d attente vide.",
    "queue_fmt":"Format :","queue_waiting":"En attente",
    "conv_src_lbl":"Fichier source","conv_browse":"Parcourir",
    "conv_fmt_lbl":"Format de sortie","conv_dir_lbl":"Dossier de sortie",
    "conv_btn":"Convertir","conv_ing":"Conversion...",
    "conv_done":"Conversion terminee !","conv_err":"Erreur de conversion",
    "no_file":"Aucun fichier selectionne",
    "hist_empty":"Aucun telechargement pour l instant.",
    "hist_clr":"Effacer l historique","redl":"Re-DL",
    "stats_total":"Telechargements","stats_week":"Cette semaine",
    "stats_top_sites":"Top sites","stats_top_fmts":"Top formats",
    "stats_activity":"Activite - 7 derniers jours","stats_empty":"Pas encore de donnees.",
    "warn_ffmpeg":"ffmpeg non detecte - conversion audio desactivee. ffmpeg.org",
    "notif_done":"Telechargement termine !",
    "lang_btn":"EN","theme_d":"Mode clair","theme_l":"Mode sombre",
    "pl_videos":"videos","assembling":"Assemblage...","saved_to":"Sauvegarde","playlist_lbl":"Playlist",
    "settings_update":"Mettre a jour yt-dlp","settings_updating":"Mise a jour...",
    "settings_update_frozen":"Pour mettre a jour, recompile avec build.bat",
    "settings_cache_clr":"Vider le cache","settings_cache_cleared":"Cache vide !",
    "settings_shortcut":"Recreer le raccourci bureau","settings_shortcut_ok":"Raccourci cree !",
    "settings_theme":"Theme de couleur","settings_theme_note":"Redemarre pour appliquer.",
    "spot_saved":"Cle Spotify configuree","spot_no_key":"Cle Spotify manquante - va dans Parametres",
    "spot_dl_start":"Telechargement via spotdl...","spot_no_spotdl":"spotdl introuvable. Recompile avec build.bat",
    "deezer_fetching":"Recuperation playlist Deezer...","deezer_dl_start":"Telechargement Deezer en cours...",
    "deezer_not_found":"Aucune piste trouvee sur Deezer.","deezer_search":"Recherche YouTube pour :",
    "open_folder":"Ouvrir le dossier","settings_update_err":"Erreur de mise a jour",
    "subtitle_lbl":"Sous-titres","subtitle_auto":"Automatiques","subtitle_none":"Aucun",
    "speed_limit_lbl":"Limite de vitesse","speed_limit_none":"Illimitee",
    "queue_duplicate":"Deja dans la file !",
    "hist_export":"Exporter CSV","hist_exported":"Historique exporte !",
    # Onglets
    "tab_dl":"  ⬇  Télécharger  ","tab_queue":"  📥  File d'attente  ","tab_conv":"  🔄  Convertir  ",
    "tab_hist":"  📂  Historique  ","tab_stats":"  📊  Statistiques  ","tab_settings":"  ⚙  Paramètres  ",
    # Formats
    "fmt_mp4_best":"🎬 MP4 — Meilleure qualité","fmt_mp4_1440":"🎬 MP4 — 2K (1440p)","fmt_mp4_1080":"🎬 MP4 — 1080p","fmt_mp4_720":"🎬 MP4 — 720p",
    "fmt_mp4_480":"🎬 MP4 — 480p","fmt_mp3_320":"🎵 MP3 — 320 kbps","fmt_mp3_192":"🎵 MP3 — 192 kbps",
    "fmt_wav":"🎵 WAV — Sans perte","fmt_m4a":"🎵 M4A — AAC",
    # Thèmes
    "theme_blue":"Bleu","theme_green":"Vert","theme_darkblue":"Bleu fonce",
    # Settings — Spotify / Deezer
    "sp_title":"Spotify & YouTube Music",
    "sp_hint":"YouTube Music : aucune clé requise.\nSpotify : clé API gratuite (2 min).",
    "sp_open_dev":"Ouvrir Spotify Developer",
    "sp_client_id":"Client ID :","sp_client_secret":"Client Secret :",
    "sp_save":"Sauvegarder","sp_status_ok":"Clé Spotify configurée ✓",
    "dz_title":"🎵 Deezer Direct — MP3 320 / FLAC sans clip",
    "dz_enabled":"✅ Activé","dz_disabled":"⚠️ Désactivé (pip install pycryptodome)",
    "dz_arl_lbl":"Cookie ARL :","dz_arl_ph":"Colle ici le cookie arl…",
    "dz_arl_ok":"Cookie ARL sauvegardé ✓","dz_arl_empty":"Champ vide — mode YT Music",
    "dz_arl_missing":"Colle d'abord ton cookie ARL","dz_crypto_missing":"pycryptodome manquant (pip install pycryptodome)",
    "dz_connecting":"Connexion en cours…","dz_connected":"Connexion réussie ✓ — Deezer Direct activé",
    "dz_connect_fail":"Échec : ","dz_save":"Sauvegarder","dz_test":"Tester la connexion",
    "dz_fallback_title":"Fallback YouTube Music",
    "dz_fallback_on":"Activé  —  si Deezer Direct échoue sur une piste, elle est\ntéléchargée depuis YouTube Music en secours.\nRisque de mauvaises correspondances.",
    "dz_fallback_off":"Désactivé  —  seul Deezer Direct est utilisé.\nLes pistes non disponibles sont ignorées (skip).",
    "dz_parallel_title":"⚡ Connexions simultanées",
    "dz_parallel_hint":"Plus élevé = playlist plus rapide. Recommandé : 3–6.\nAu-delà de 8, Deezer peut limiter temporairement les requêtes.",
    # Settings — Cache / Raccourci
    "cache_title":"Cache","shortcut_fail":"Fonctionne uniquement avec le .exe compilé.",
    "dz_step1":"1. Ouvre deezer.com dans ton navigateur et connecte-toi",
    "dz_step2":"2. F12  →  Application  →  Cookies  →  deezer.com",
    "dz_step3":"3. Copie la valeur du cookie  « arl »  (~192 caractères)",
    "sp_step1":"1. developer.spotify.com/dashboard",
    "sp_step2":"2. Create app  →  nom (ex: MediaGrabber)",
    "sp_step3":"3. Redirect URI : http://localhost:8888/callback",
    "sp_step4":"4. Copie Client ID et Client Secret",
    # Stats
    "stats_refresh":"↺ Rafraîchir",
    # Historique
    "hist_search_ph":"🔍  Rechercher un titre, format, site…",
    "hist_today":"Aujourd'hui","hist_yesterday":"Hier",
    "hist_results":"{shown} résultat(s) sur {total}","hist_count":"{total} téléchargement(s)",
    "hist_load_more":"Charger {n} de plus  ({rem} restants)","hist_no_results":"Aucun résultat.",
    "hist_open_folder":"📂","hist_redl_btn":"↩ Re-DL","hist_del_btn":"🗑",
    "hist_filter_all":"Tous","hist_filter_video":"🎬 Vidéo","hist_filter_audio":"🎵 Audio",
    # File d'attente — placeholder
    "queue_ph_entry":"Colle une URL ici...",
    # Log runtime
    "log_folder":"📁 Dossier : {name}","log_skip_audio":"SKIP (audio only, no video) : {title}",
    "log_no_video":"ERREUR: no video stream available for this content (audio only)",
    "log_skip":"SKIP : {msg}","log_error":"ERREUR: {msg}","log_cancelled":"[Annulé]",
    "log_skipped_n":"{n} vidéo(s) ignorée(s) sur {total} (non disponible(s))",
    "log_deezer_resolve":"Resolution du lien court Deezer...",
    "log_deezer_resolve_fail":"ERREUR: Lien court Deezer non résolu.",
    "log_deezer_resolve_hint":"  --> Ouvre le lien dans ton navigateur et colle l'URL complète (ex: deezer.com/fr/playlist/...)",
    "log_deezer_resolved":"URL résolue : {url}",
    "log_deezer_pagination":"Deezer annonce {total} pistes - pagination en cours...",
    "log_deezer_pagination2":"...{done}/{total} pistes récupérées",
    "log_deezer_tracks":"{n} piste(s) trouvée(s) sur Deezer",
    "log_deezer_connect":"[Deezer Direct] Connexion avec cookie ARL…",
    "log_deezer_connected":"[Deezer Direct] Connecté ✓ — pré-chargement des tokens…",
    "log_deezer_batch_skip":"[Deezer Direct] Batch SKIP: {msg}",
    "log_deezer_streaming":"[Deezer/{fmt}] streaming…",
    "log_deezer_tags_ok":"[tags + cover OK]","log_deezer_tags_skip":"[tags SKIP: {msg}]",
    "log_deezer_done":"✓ {query}","log_deezer_skip_direct":"[Deezer Direct SKIP: {msg}] — fallback YT désactivé, piste ignorée",
    "log_deezer_fallback":"[Deezer Direct SKIP: {msg}] → YT Music",
    "log_deezer_skip_yt":"Piste ignorée (fallback YT désactivé)",
    "log_deezer_skip_ytm":"SKIP (introuvable sur YT Music) — {query}",
    "log_deezer_cover_ok":"[cover OK]","log_deezer_cover_skip":"[cover SKIP: {msg}]",
    "log_deezer_parallel":"⚡ {n} pistes en parallèle",
    "log_deezer_done_final":"TERMINÉ — {ok}/{total} piste(s) téléchargée(s)",
    "log_deezer_missing":"{n} piste(s) manquante(s) → pistes_manquantes.txt",
    "log_deezer_cancel":"[Annulé]","log_deezer_unexpected":"ERREUR inattendue: {msg}",
    "log_deezer_fallback_connect":"[Deezer Direct] Échec ({msg}) → fallback YT Music",
    "log_deezer_tokens":"{n} tokens pré-chargés",
    "log_spotdl_cancel":"[Annulé]","log_spotdl_error":"ERREUR spotdl",
    "missing_tracks_header":"Pistes introuvables ({n}/{total}) :\n\n",
    "missing_tracks_file":"pistes_manquantes.txt",
    "conv_log_title":"Log",
    "export_text_filetype":"Texte",
    "hist_csv_header":"Date;Titre;Format;Dossier;URL\n",
    "import_txt_btn":"📄 Importer une liste .txt","import_txt_title":"Import liste d'URLs",
    "import_txt_msg":"Sélectionne un fichier .txt avec une URL par ligne.",
    "import_txt_loaded":"{n} URL(s) chargée(s)","import_txt_empty":"Fichier vide ou aucune URL valide.",
    "import_txt_progress":"[{i}/{n}] Téléchargement en cours…",
    "mini_total":"Total","mini_week":"Cette semaine","mini_top":"Top site",
    # Onboarding / tutoriel
    "onb_window_title":"Bienvenue sur MediaGrabber 👋",
    "onb_p0_icon":"🎉","onb_p0_title":"Bienvenue sur MediaGrabber !",
    "onb_p0_body":(
        "MediaGrabber te permet de télécharger des vidéos et musiques "
        "depuis YouTube, Spotify, Deezer, TikTok, Twitch et plus de 1000 autres sites.\n\n"
        "Ce guide rapide (4 étapes) t'explique comment tout configurer.\n"
        "Tu peux le relancer à tout moment depuis ⚙ Paramètres → Aide."
    ),
    "onb_p1_icon":"▶","onb_p1_title":"YouTube, TikTok, Twitch… et +1000 sites",
    "onb_p1_body":(
        "Pour télécharger une vidéo ou un audio :\n\n"
        "  1. Copie l'URL de la vidéo depuis ton navigateur\n"
        "  2. Colle-la dans le champ URL (onglet ⬇ Télécharger)\n"
        "  3. Choisis le format (MP4, MP3, WAV…)\n"
        "  4. Clique sur Télécharger !\n\n"
        "Ça marche aussi avec des playlists entières — "
        "MediaGrabber crée automatiquement un sous-dossier."
    ),
    "onb_p2_icon":"🎵","onb_p2_title":"Spotify — configuration rapide",
    "onb_p2_body":(
        "Pour Spotify, tu as besoin d'une clé API gratuite (2 min) :\n\n"
        "  1. Va sur developer.spotify.com/dashboard\n"
        "  2. Crée une app (nom au choix)\n"
        "  3. Redirect URI : http://localhost:8888/callback\n"
        "  4. Copie le Client ID et Client Secret\n"
        "  5. Colle-les dans ⚙ Paramètres → Spotify\n\n"
        "Sans clé, Spotify ne fonctionnera pas.\n"
        "YouTube Music fonctionne sans aucune configuration !"
    ),
    "onb_p3_icon":"🎧","onb_p3_title":"Deezer Direct — MP3 320 kbps sans clip",
    "onb_p3_body":(
        "Deezer Direct télécharge l'audio officiel (MP3 320) "
        "sans passer par YouTube. Il faut ton cookie ARL :\n\n"
        "  1. Ouvre deezer.com dans ton navigateur et connecte-toi\n"
        "  2. Appuie sur F12 → onglet Application\n"
        "  3. Cookies → deezer.com → copie la valeur du cookie « arl »\n"
        "     (environ 192 caractères)\n"
        "  4. Colle-le dans ⚙ Paramètres → Deezer → Cookie ARL\n\n"
        "Sans ARL, Deezer utilise YouTube Music comme source "
        "(qualité légèrement inférieure)."
    ),
    "onb_btn_skip":"Ne plus afficher",
    "onb_btn_prev":"← Précédent",
    "onb_btn_next":"Suivant →",
    "onb_btn_finish":"Terminer ✓",
    # Settings — Help section
    "help_section_title":"❓  Aide",
    "help_section_desc":"Revoir le guide de démarrage (YouTube, Spotify, Deezer, cookie ARL…)",
    "help_btn":"🎓  Revoir le tutoriel",
    # Hardcoded log messages
    "log_ffmpeg_fail":"ffmpeg n'a pas pu assembler la vidéo. Vérifiez que ffmpeg.exe est bien présent.",
    "log_deezer_paste_full":"Colle l'URL complète Deezer",
    "busy_lang":"Attends la fin du téléchargement pour changer de langue.",
    "log_no_file":"ERREUR: aucun fichier n'a été créé (vidéo indisponible ou échec ffmpeg).",
    "qr_nothing":"Aucun fichier à partager pour ce téléchargement.",
    "log_batch_item_error":"ERREUR sur {url} : {msg}",
    # File d'attente
    "queue_title":"File d'attente  ({n})","queue_running":"En cours","queue_done":"Terminé",
    "queue_error":"Erreur","queue_cancelled":"Annulé","queue_added":"Ajouté à la file ({n} en attente)",
    "queue_clear_done":"Retirer les terminés","queue_add_btn":"＋ File",
    # Cookies navigateur
    "cookies_title":"🍪 Cookies du navigateur (YouTube)",
    "cookies_hint":("Utile si YouTube affiche « Sign in to confirm you're not a bot »,\n"
                    "ou pour les vidéos avec limite d'âge / réservées aux membres.\n"
                    "Firefox est le plus fiable. Chrome / Edge : ferme complètement le navigateur avant."),
    "cookies_none":"Aucun","cookies_file":"Fichier cookies.txt","cookies_choose":"Choisir…",
    "cookies_file_missing":"Aucun fichier choisi",
    "log_hint_cookies":"  💡 YouTube demande une connexion : active les cookies du navigateur dans ⚙ Paramètres.",
    "log_hint_cookie_fail":"  💡 Cookies illisibles : ferme complètement le navigateur, ou choisis Firefox / un fichier cookies.txt.",
    # Diagnostic / logs
    "diag_title":"🩺 Diagnostic",
    "diag_desc":"En cas de problème, copie le rapport et envoie-le au développeur.",
    "diag_copy":"📋 Copier le rapport d'erreur","diag_copied":"Rapport copié dans le presse-papier ✓",
    "diag_open":"📂 Ouvrir le dossier des logs",
    "error_unexpected":"Une erreur inattendue s'est produite.\nElle a été enregistrée (⚙ Paramètres → Diagnostic).",
    # Mises à jour
    "upd_title":"🔄 Mises à jour",
    "upd_versions":"Application : {app}      Moteur yt-dlp : {ytdlp} ({src})",
    "upd_src_bundled":"intégré","upd_src_updated":"mis à jour",
    "upd_auto":"Vérifier automatiquement au démarrage",
    "upd_check_btn":"Vérifier maintenant","upd_checking":"Vérification…",
    "upd_uptodate":"Tout est à jour ✓",
    "upd_ytdlp_ready":"yt-dlp {v} téléchargé ✓ — redémarre l'application pour l'utiliser.",
    "upd_app_available":"Nouvelle version {v} disponible !\n\n{notes}\n\nL'installer maintenant ?\n(l'application va se fermer puis se relancer)",
    "upd_app_available_src":"Nouvelle version {v} disponible. Ouvrir la page de téléchargement ?",
    "upd_downloading":"Téléchargement de la mise à jour… {pct}%",
    "upd_failed":"Échec de la vérification : {msg}",
    "upd_no_repo":"(mises à jour de l'application non configurées)",
    "upd_busy":"Un téléchargement est en cours : la mise à jour sera proposée plus tard.",
    # Qualités réelles
    "q_avail":"Dispo : {list}",
    "q_est":"Avec ce format : {res} · ~{size}",
    "q_est_lower":"⚠ {want} indisponible → {res} · ~{size}",
    "q_audio":"audio",
    # Extrait
    "clip_lbl":"Extrait (facultatif)","clip_start":"début 1:20","clip_end":"fin 2:45",
    "clip_invalid":"Temps invalide. Exemples : 80, 1:20, 1:02:03 (et la fin après le début).",
    "clip_unsupported":"Extrait ignoré : seulement possible pour une vidéo seule (pas Spotify / Deezer / playlist).",
    "log_clip":"✂ Extrait {start} → {end}",
    # Presse-papier
    "clip_toast":"🔗 Lien copié : {url}","clip_toast_add":"＋ File","clip_toast_dl":"⬇ Télécharger",
    "clipwatch_title":"📋 Presse-papier",
    "clipwatch_lbl":"Proposer de télécharger les liens copiés (YouTube, TikTok, Spotify…)",
    # Synchro playlists
    "sync_title":"🔁 Synchro des playlists",
    "sync_lbl":"Retélécharger une playlist ne récupère que les nouveaux titres",
    "log_sync_uptodate":"Playlist déjà à jour ✓ (aucun nouveau titre)",
    "log_sync_skipped":"{n} titre(s) déjà présent(s), ignoré(s)",
    # Paroles
    "lyrics_title":"🎤 Paroles",
    "lyrics_lbl":"Ajouter les paroles aux musiques (.lrc synchronisé + dans le MP3, via LRCLIB)",
    "log_lyrics_ok":"    [paroles OK]","log_lyrics_none":"    [pas de paroles trouvées]",
    # Conversion par lot / glisser-déposer
    "conv_n_files":"{n} fichiers sélectionnés","conv_folder_btn":"Dossier…",
    "conv_progress":"[{i}/{n}] {name}","conv_done_n":"Conversion terminée : {ok}/{n} fichier(s)",
    "dnd_added":"{n} lien(s) ajouté(s) à la file","dnd_conv":"{n} fichier(s) ajouté(s) à Convertir",
},
"EN": {
    "url_lbl":"Video URL","url_ph":"https://www.youtube.com/watch?v=...",
    "paste":"Paste","fmt_lbl":"Format","folder_lbl":"Destination",
    "choose":"Choose","dl_btn":"Download","cancel_btn":"Cancel",
    "log_lbl":"Log","clr_log":"Clear","ready":"Ready",
    "fetching":"Fetching...","fetching_cached":"From cache...",
    "done":"Done!","cancelled":"Cancelled","error":"Error",
    "no_url":"Paste a URL first.","no_ffmpeg":"ffmpeg missing.",
    "speed_lbl":"Real-time speed","qr_btn":"Send to phone","qr_title":"Local share",
    "qr_scan":"Scan this QR code with your phone",
    "qr_stop":"Stop sharing","qr_no_lib":"pip install qrcode[pil]",
    "queue_add":"Add URL","queue_add_ph":"Paste a URL here...",
    "queue_start":"Download all","queue_clear":"Clear",
    "queue_sim":"Simultaneous:","queue_empty":"Queue is empty.",
    "queue_fmt":"Format:","queue_waiting":"Waiting",
    "conv_src_lbl":"Source file","conv_browse":"Browse",
    "conv_fmt_lbl":"Output format","conv_dir_lbl":"Output folder",
    "conv_btn":"Convert","conv_ing":"Converting...",
    "conv_done":"Conversion complete!","conv_err":"Conversion error",
    "no_file":"No file selected",
    "hist_empty":"No downloads yet.",
    "hist_clr":"Clear history","redl":"Re-DL",
    "stats_total":"Downloads","stats_week":"This week",
    "stats_top_sites":"Top sites","stats_top_fmts":"Top formats",
    "stats_activity":"Activity - last 7 days","stats_empty":"No data yet.",
    "warn_ffmpeg":"ffmpeg not found - audio conversion disabled. ffmpeg.org",
    "notif_done":"Download complete!",
    "lang_btn":"FR","theme_d":"Light mode","theme_l":"Dark mode",
    "pl_videos":"videos","assembling":"Assembling...","saved_to":"Saved","playlist_lbl":"Playlist",
    "settings_update":"Update yt-dlp","settings_updating":"Updating...",
    "settings_update_frozen":"To update, rebuild the app with build.bat",
    "settings_cache_clr":"Clear cache","settings_cache_cleared":"Cache cleared!",
    "settings_shortcut":"Recreate desktop shortcut","settings_shortcut_ok":"Shortcut created!",
    "settings_theme":"Color theme","settings_theme_note":"Restart to apply.",
    "spot_saved":"Spotify key saved","spot_no_key":"Spotify key missing - go to Settings",
    "spot_dl_start":"Downloading via spotdl...","spot_no_spotdl":"spotdl not found. Rebuild with build.bat",
    "deezer_fetching":"Fetching Deezer playlist...","deezer_dl_start":"Downloading from Deezer...",
    "deezer_not_found":"No tracks found on Deezer.","deezer_search":"Searching YouTube for:",
    "open_folder":"Open folder","settings_update_err":"Update failed",
    "subtitle_lbl":"Subtitles","subtitle_auto":"Auto-generated","subtitle_none":"None",
    "speed_limit_lbl":"Speed limit","speed_limit_none":"Unlimited",
    "queue_duplicate":"Already in queue!",
    "hist_export":"Export CSV","hist_exported":"History exported!",
    # Tabs
    "tab_dl":"  ⬇  Download  ","tab_queue":"  📥  Queue  ","tab_conv":"  🔄  Convert  ",
    "tab_hist":"  📂  History  ","tab_stats":"  📊  Stats  ","tab_settings":"  ⚙  Settings  ",
    # Formats
    "fmt_mp4_best":"🎬 MP4 — Best quality","fmt_mp4_1440":"🎬 MP4 — 2K (1440p)","fmt_mp4_1080":"🎬 MP4 — 1080p","fmt_mp4_720":"🎬 MP4 — 720p",
    "fmt_mp4_480":"🎬 MP4 — 480p","fmt_mp3_320":"🎵 MP3 — 320 kbps","fmt_mp3_192":"🎵 MP3 — 192 kbps",
    "fmt_wav":"🎵 WAV — Lossless","fmt_m4a":"🎵 M4A — AAC",
    # Themes
    "theme_blue":"Blue","theme_green":"Green","theme_darkblue":"Dark blue",
    # Settings — Spotify / Deezer
    "sp_title":"Spotify & YouTube Music",
    "sp_hint":"YouTube Music: no key required.\nSpotify: free API key (2 min).",
    "sp_open_dev":"Open Spotify Developer",
    "sp_client_id":"Client ID:","sp_client_secret":"Client Secret:",
    "sp_save":"Save","sp_status_ok":"Spotify key configured ✓",
    "dz_title":"🎵 Deezer Direct — MP3 320 / FLAC no video",
    "dz_enabled":"✅ Enabled","dz_disabled":"⚠️ Disabled (pip install pycryptodome)",
    "dz_arl_lbl":"ARL Cookie:","dz_arl_ph":"Paste ARL cookie here…",
    "dz_arl_ok":"ARL cookie saved ✓","dz_arl_empty":"Empty field — YT Music mode",
    "dz_arl_missing":"Paste your ARL cookie first","dz_crypto_missing":"pycryptodome missing (pip install pycryptodome)",
    "dz_connecting":"Connecting…","dz_connected":"Connection successful ✓ — Deezer Direct enabled",
    "dz_connect_fail":"Failed: ","dz_save":"Save","dz_test":"Test connection",
    "dz_fallback_title":"YouTube Music Fallback",
    "dz_fallback_on":"Enabled  —  if Deezer Direct fails on a track, it will\nbe downloaded from YouTube Music as a fallback.\nRisk of wrong matches.",
    "dz_fallback_off":"Disabled  —  only Deezer Direct is used.\nTracks not available are skipped.",
    "dz_parallel_title":"⚡ Simultaneous connections",
    "dz_parallel_hint":"Higher = faster playlist. Recommended: 3–6.\nAbove 8, Deezer may temporarily throttle requests.",
    # Settings — Cache / Shortcut
    "cache_title":"Cache","shortcut_fail":"Only works with the compiled .exe.",
    "dz_step1":"1. Open deezer.com in your browser and log in",
    "dz_step2":"2. F12  →  Application  →  Cookies  →  deezer.com",
    "dz_step3":"3. Copy the value of the cookie  « arl »  (~192 chars)",
    "sp_step1":"1. developer.spotify.com/dashboard",
    "sp_step2":"2. Create app  →  name (e.g. MediaGrabber)",
    "sp_step3":"3. Redirect URI: http://localhost:8888/callback",
    "sp_step4":"4. Copy Client ID and Client Secret",
    # Stats
    "stats_refresh":"↺ Refresh",
    # History
    "hist_search_ph":"🔍  Search by title, format, site…",
    "hist_today":"Today","hist_yesterday":"Yesterday",
    "hist_results":"{shown} result(s) out of {total}","hist_count":"{total} download(s)",
    "hist_load_more":"Load {n} more  ({rem} remaining)","hist_no_results":"No results.",
    "hist_open_folder":"📂","hist_redl_btn":"↩ Re-DL","hist_del_btn":"🗑",
    "hist_filter_all":"All","hist_filter_video":"🎬 Video","hist_filter_audio":"🎵 Audio",
    # Queue placeholder
    "queue_ph_entry":"Paste a URL here...",
    # Log runtime
    "log_folder":"📁 Folder: {name}","log_skip_audio":"SKIP (audio only, no video): {title}",
    "log_no_video":"ERROR: no video stream available for this content (audio only)",
    "log_skip":"SKIP: {msg}","log_error":"ERROR: {msg}","log_cancelled":"[Cancelled]",
    "log_skipped_n":"{n} video(s) skipped out of {total} (unavailable)",
    "log_deezer_resolve":"Resolving short Deezer link...",
    "log_deezer_resolve_fail":"ERROR: Short Deezer link could not be resolved.",
    "log_deezer_resolve_hint":"  --> Open the link in your browser and paste the full URL (e.g. deezer.com/playlist/...)",
    "log_deezer_resolved":"Resolved URL: {url}",
    "log_deezer_pagination":"Deezer reports {total} tracks - paginating...",
    "log_deezer_pagination2":"...{done}/{total} tracks fetched",
    "log_deezer_tracks":"{n} track(s) found on Deezer",
    "log_deezer_connect":"[Deezer Direct] Connecting with ARL cookie…",
    "log_deezer_connected":"[Deezer Direct] Connected ✓ — pre-loading tokens…",
    "log_deezer_batch_skip":"[Deezer Direct] Batch SKIP: {msg}",
    "log_deezer_streaming":"[Deezer/{fmt}] streaming…",
    "log_deezer_tags_ok":"[tags + cover OK]","log_deezer_tags_skip":"[tags SKIP: {msg}]",
    "log_deezer_done":"✓ {query}","log_deezer_skip_direct":"[Deezer Direct SKIP: {msg}] — YT fallback disabled, track skipped",
    "log_deezer_fallback":"[Deezer Direct SKIP: {msg}] → YT Music",
    "log_deezer_skip_yt":"Track skipped (YT fallback disabled)",
    "log_deezer_skip_ytm":"SKIP (not found on YT Music) — {query}",
    "log_deezer_cover_ok":"[cover OK]","log_deezer_cover_skip":"[cover SKIP: {msg}]",
    "log_deezer_parallel":"⚡ {n} tracks in parallel",
    "log_deezer_done_final":"DONE — {ok}/{total} track(s) downloaded",
    "log_deezer_missing":"{n} missing track(s) → missing_tracks.txt",
    "log_deezer_cancel":"[Cancelled]","log_deezer_unexpected":"Unexpected ERROR: {msg}",
    "log_deezer_fallback_connect":"[Deezer Direct] Failed ({msg}) → YT Music fallback",
    "log_deezer_tokens":"{n} tokens pre-loaded",
    "log_spotdl_cancel":"[Cancelled]","log_spotdl_error":"ERROR spotdl",
    "missing_tracks_header":"Missing tracks ({n}/{total}):\n\n",
    "missing_tracks_file":"missing_tracks.txt",
    "conv_log_title":"Log",
    "export_text_filetype":"Text",
    "hist_csv_header":"Date;Title;Format;Folder;URL\n",
    "import_txt_btn":"📄 Import URL list (.txt)","import_txt_title":"Import URL list",
    "import_txt_msg":"Select a .txt file with one URL per line.",
    "import_txt_loaded":"{n} URL(s) loaded","import_txt_empty":"Empty file or no valid URLs.",
    "import_txt_progress":"[{i}/{n}] Downloading…",
    "mini_total":"Total","mini_week":"This week","mini_top":"Top site",
    # Onboarding / tutorial
    "onb_window_title":"Welcome to MediaGrabber 👋",
    "onb_p0_icon":"🎉","onb_p0_title":"Welcome to MediaGrabber!",
    "onb_p0_body":(
        "MediaGrabber lets you download videos and music "
        "from YouTube, Spotify, Deezer, TikTok, Twitch, and over 1,000 other sites.\n\n"
        "This quick guide (4 steps) walks you through the setup.\n"
        "You can reopen it at any time from ⚙ Settings → Help."
    ),
    "onb_p1_icon":"▶","onb_p1_title":"YouTube, TikTok, Twitch… and 1,000+ sites",
    "onb_p1_body":(
        "To download a video or audio track:\n\n"
        "  1. Copy the video URL from your browser\n"
        "  2. Paste it into the URL field (⬇ Download tab)\n"
        "  3. Choose a format (MP4, MP3, WAV…)\n"
        "  4. Click Download!\n\n"
        "It also works with entire playlists — "
        "MediaGrabber automatically creates a subfolder."
    ),
    "onb_p2_icon":"🎵","onb_p2_title":"Spotify — quick setup",
    "onb_p2_body":(
        "For Spotify, you need a free API key (takes 2 min):\n\n"
        "  1. Go to developer.spotify.com/dashboard\n"
        "  2. Create an app (any name)\n"
        "  3. Redirect URI: http://localhost:8888/callback\n"
        "  4. Copy the Client ID and Client Secret\n"
        "  5. Paste them in ⚙ Settings → Spotify\n\n"
        "Without a key, Spotify will not work.\n"
        "YouTube Music works with no configuration at all!"
    ),
    "onb_p3_icon":"🎧","onb_p3_title":"Deezer Direct — MP3 320 kbps, no video",
    "onb_p3_body":(
        "Deezer Direct downloads the official audio (MP3 320) "
        "directly from Deezer, bypassing YouTube. You need your ARL cookie:\n\n"
        "  1. Open deezer.com in your browser and log in\n"
        "  2. Press F12 → Application tab\n"
        "  3. Cookies → deezer.com → copy the value of the « arl » cookie\n"
        "     (approximately 192 characters)\n"
        "  4. Paste it in ⚙ Settings → Deezer → ARL Cookie\n\n"
        "Without an ARL, Deezer falls back to YouTube Music "
        "(slightly lower quality)."
    ),
    "onb_btn_skip":"Don't show again",
    "onb_btn_prev":"← Previous",
    "onb_btn_next":"Next →",
    "onb_btn_finish":"Finish ✓",
    # Settings — Help section
    "help_section_title":"❓  Help",
    "help_section_desc":"View the getting started guide (YouTube, Spotify, Deezer, ARL cookie…)",
    "help_btn":"🎓  Open tutorial",
    # Hardcoded log messages
    "log_ffmpeg_fail":"ffmpeg could not assemble the video. Make sure ffmpeg.exe is present.",
    "log_deezer_paste_full":"Paste the full Deezer URL",
    "busy_lang":"Wait for the download to finish before switching language.",
    "log_no_file":"ERROR: no file was created (video unavailable or ffmpeg failure).",
    "qr_nothing":"No file to share for this download.",
    "log_batch_item_error":"ERROR on {url}: {msg}",
    # Queue
    "queue_title":"Queue  ({n})","queue_running":"Running","queue_done":"Done",
    "queue_error":"Error","queue_cancelled":"Cancelled","queue_added":"Added to queue ({n} waiting)",
    "queue_clear_done":"Remove finished","queue_add_btn":"＋ Queue",
    # Browser cookies
    "cookies_title":"🍪 Browser cookies (YouTube)",
    "cookies_hint":("Useful when YouTube says \"Sign in to confirm you're not a bot\",\n"
                    "or for age-restricted / members-only videos.\n"
                    "Firefox is the most reliable. Chrome / Edge: fully close the browser first."),
    "cookies_none":"None","cookies_file":"cookies.txt file","cookies_choose":"Choose…",
    "cookies_file_missing":"No file selected",
    "log_hint_cookies":"  💡 YouTube requires sign-in: enable browser cookies in ⚙ Settings.",
    "log_hint_cookie_fail":"  💡 Cookies unreadable: fully close the browser, or pick Firefox / a cookies.txt file.",
    # Diagnostics / logs
    "diag_title":"🩺 Diagnostics",
    "diag_desc":"If something goes wrong, copy the report and send it to the developer.",
    "diag_copy":"📋 Copy error report","diag_copied":"Report copied to clipboard ✓",
    "diag_open":"📂 Open log folder",
    "error_unexpected":"An unexpected error occurred.\nIt has been logged (⚙ Settings → Diagnostics).",
    # Updates
    "upd_title":"🔄 Updates",
    "upd_versions":"App: {app}      yt-dlp engine: {ytdlp} ({src})",
    "upd_src_bundled":"bundled","upd_src_updated":"updated",
    "upd_auto":"Check automatically at startup",
    "upd_check_btn":"Check now","upd_checking":"Checking…",
    "upd_uptodate":"Everything is up to date ✓",
    "upd_ytdlp_ready":"yt-dlp {v} downloaded ✓ — restart the app to use it.",
    "upd_app_available":"New version {v} available!\n\n{notes}\n\nInstall it now?\n(the app will close and restart)",
    "upd_app_available_src":"New version {v} available. Open the download page?",
    "upd_downloading":"Downloading update… {pct}%",
    "upd_failed":"Update check failed: {msg}",
    "upd_no_repo":"(app updates not configured)",
    "upd_busy":"A download is in progress: the update will be offered later.",
    # Real qualities
    "q_avail":"Available: {list}",
    "q_est":"With this format: {res} · ~{size}",
    "q_est_lower":"⚠ {want} unavailable → {res} · ~{size}",
    "q_audio":"audio",
    # Clip
    "clip_lbl":"Clip (optional)","clip_start":"start 1:20","clip_end":"end 2:45",
    "clip_invalid":"Invalid time. Examples: 80, 1:20, 1:02:03 (and the end after the start).",
    "clip_unsupported":"Clip ignored: only possible for a single video (not Spotify / Deezer / playlist).",
    "log_clip":"✂ Clip {start} → {end}",
    # Clipboard
    "clip_toast":"🔗 Link copied: {url}","clip_toast_add":"＋ Queue","clip_toast_dl":"⬇ Download",
    "clipwatch_title":"📋 Clipboard",
    "clipwatch_lbl":"Offer to download copied links (YouTube, TikTok, Spotify…)",
    # Playlist sync
    "sync_title":"🔁 Playlist sync",
    "sync_lbl":"Downloading a playlist again only fetches the new tracks",
    "log_sync_uptodate":"Playlist already up to date ✓ (no new track)",
    "log_sync_skipped":"{n} track(s) already present, skipped",
    # Lyrics
    "lyrics_title":"🎤 Lyrics",
    "lyrics_lbl":"Add lyrics to music (synced .lrc + inside the MP3, via LRCLIB)",
    "log_lyrics_ok":"    [lyrics OK]","log_lyrics_none":"    [no lyrics found]",
    # Batch convert / drag & drop
    "conv_n_files":"{n} files selected","conv_folder_btn":"Folder…",
    "conv_progress":"[{i}/{n}] {name}","conv_done_n":"Conversion done: {ok}/{n} file(s)",
    "dnd_added":"{n} link(s) added to the queue","dnd_conv":"{n} file(s) added to Convert",
},
}

# ── Formats de téléchargement ────────────────────────────────────────────────
# La config stocke la CLÉ (ex: "fmt_mp4_720"), jamais le libellé traduit :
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


def format_labels(lang):
    return [STRINGS[lang][k] for k in FORMAT_KEYS]


def format_key_from_label(label):
    """Retrouve la clé d'un libellé, quelle que soit la langue (migre aussi les anciennes configs)."""
    for lang in STRINGS:
        for k in FORMAT_KEYS:
            if STRINGS[lang][k] == label:
                return k
    return None


def get_themes(lang):
    return {STRINGS[lang]["theme_blue"]: "blue",
            STRINGS[lang]["theme_green"]: "green",
            STRINGS[lang]["theme_darkblue"]: "dark-blue"}
