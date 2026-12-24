@echo off
cd /d "%~dp0"
echo.
echo == MediaGrabber - Tests automatiques ==
echo    (config temporaire : ta vraie config et ton historique ne sont pas touches)
echo.
set ECHECS=0

python gen_build_files.py >nul
if errorlevel 1 (echo [ERREUR] gen_build_files.py & set ECHECS=1)

echo ---- [1/10] Moteur (file, cookies, historique, logs...) ----
python tests\test_app.py
if errorlevel 1 set ECHECS=1

echo.
echo ---- [2/10] Vraie fenetre (une fenetre s'ouvre et se pilote seule, ~1 min) ----
python tests\test_interface.py
if errorlevel 1 set ECHECS=1

echo.
echo ---- [3/10] Mise a jour de yt-dlp (reseau) ----
python tests\test_ytdlp_update.py
if errorlevel 1 set ECHECS=1

echo.
echo ---- [4/10] Vrais telechargements YouTube (reseau, ~1 min) ----
python tests\test_downloads.py
if errorlevel 1 set ECHECS=1

echo.
echo ---- [5/10] Extraits, recherche, playlists, file gardee, sponsors ----
python tests\test_nouveautes.py
if errorlevel 1 set ECHECS=1

echo.
echo ---- [6/10] Les memes dans la vraie fenetre ----
python tests\test_extrait.py
if errorlevel 1 set ECHECS=1

echo.
echo ---- [7/10] YouTube refuse un fichier : reessai automatique ----
python tests\test_refus.py
if errorlevel 1 set ECHECS=1

echo.
echo ---- [8/10] Vitesse (ouverture, conversions, longues listes) ----
python tests\test_vitesse.py
if errorlevel 1 set ECHECS=1

echo.
echo ---- [9/10] Pause, directs, langue du son (sans internet) ----
python tests\test_direct.py
if errorlevel 1 set ECHECS=1

echo.
echo ---- [10/10] Extension du navigateur (sans internet) ----
python tests\test_extension.py
if errorlevel 1 set ECHECS=1

echo.
echo ============================================
if %ECHECS%==0 (
    echo  TOUS LES TESTS SONT OK - tu peux publier.
) else (
    echo  [!] DES TESTS ONT ECHOUE - lis les lignes FAIL ci-dessus.
)
echo ============================================
pause
exit /b %ECHECS%
