@echo off
cd /d "%~dp0"
echo.
echo == MediaGrabber - Build .exe 100%% autonome ==
echo.

echo [1/6] Nettoyage des caches PyInstaller...
rmdir /s /q build 2>nul
rmdir /s /q dist 2>nul
del /q *.spec 2>nul
echo [OK]

echo [2/6] Installation des outils...
python -m pip install -r requirements.txt --quiet
if errorlevel 1 goto error
REM yt-dlp doit rester a jour : YouTube change souvent et casse les vieilles versions
python -m pip install --upgrade yt-dlp --quiet
if errorlevel 1 goto error
echo [OK]

echo [3/6] Binaires externes (ffmpeg / spotdl / deno)...
if not exist ffmpeg.exe python download_ffmpeg.py
REM spotDL : toujours la derniere version, YouTube finit par refuser les anciennes (sans Internet, l'ancienne est gardee)
python download_spotdl.py
if not exist deno.exe  python download_deno.py
if not exist ffmpeg.exe goto missing
if not exist spotdl.exe goto missing
if not exist deno.exe  goto missing
echo [OK]

echo [4/6] Generation de version_info.txt / installer.iss...
python gen_build_files.py
if errorlevel 1 goto error

echo [5/6] Verification du code...
python -m compileall -q mediagrabber_app mediagrabber.py
if errorlevel 1 goto error
echo [OK]

echo [6/6] Compilation...
REM --onedir : l'exe ne se decompresse plus a chaque lancement (demarrage ~2x plus rapide)
REM --noupx  : l'exe compresse par UPX est souvent signale a tort par les antivirus
python -m PyInstaller --noconfirm --onedir --noupx --windowed --icon="mediagrabber.ico" --version-file="version_info.txt" --name=MediaGrabber --clean --add-binary "ffmpeg.exe;." --add-binary "spotdl.exe;." --add-binary "deno.exe;." --add-data "mediagrabber_app/web;mediagrabber_app/web" --add-data "extension;extension" --exclude-module tkinter --exclude-module setuptools --exclude-module jinja2 --exclude-module markupsafe --exclude-module Crypto --exclude-module pydoc --hidden-import mutagen.id3 --hidden-import qrcode.image.pil --hidden-import plyer.platforms.win.notification mediagrabber.py
if errorlevel 1 goto error
echo [OK]

REM Plus de raccourci bureau ici : il portait le meme nom que celui de
REM l'installateur et le remplacait par un lien vers dist\ (version de test).

echo.
echo ============================================
echo  TERMINE !  dist\MediaGrabber\MediaGrabber.exe
echo  Teste-le, puis lance build_installer.bat
echo ============================================
pause
exit /b 0

:missing
echo.
echo [ERREUR] Un binaire externe n'a pas pu etre telecharge (voir ci-dessus).
pause
exit /b 1

:error
echo.
echo [ERREUR] Le build a echoue.
pause
exit /b 1
