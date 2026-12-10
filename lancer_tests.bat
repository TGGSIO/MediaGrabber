@echo off
cd /d "%~dp0"
echo.
echo == MediaGrabber - Tests automatiques ==
echo    (config temporaire : ta vraie config et ton historique ne sont pas touches)
echo.
set ECHECS=0

python gen_build_files.py >nul
if errorlevel 1 (echo [ERREUR] gen_build_files.py & set ECHECS=1)

echo ---- [1/3] Application (interface, file, cookies, logs...) ----
python tests\test_app.py
if errorlevel 1 set ECHECS=1

echo.
echo ---- [2/3] Mise a jour de yt-dlp (reseau) ----
python tests\test_ytdlp_update.py
if errorlevel 1 set ECHECS=1

echo.
echo ---- [3/3] Vrais telechargements YouTube (reseau, ~1 min) ----
python tests\test_downloads.py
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
