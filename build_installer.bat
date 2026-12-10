@echo off
cd /d "%~dp0"
echo.
echo == MediaGrabber - Creation de l installateur ==
echo.

if not exist "dist\MediaGrabber\MediaGrabber.exe" (
    echo [!] dist\MediaGrabber\MediaGrabber.exe introuvable.
    echo     Lance d abord build.bat pour compiler l application.
    pause
    exit /b 1
)
echo [OK] MediaGrabber.exe trouve dans dist\

REM -- Generation automatique du installer.iss (version lue dans mediagrabber_app\version.py) --
echo [GEN] Generation de installer.iss...
python gen_build_files.py
if errorlevel 1 goto error
echo [OK] installer.iss genere.

REM -- Cherche Inno Setup --
set ISCC=
if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" set ISCC=C:\Program Files (x86)\Inno Setup 6\ISCC.exe
if exist "C:\Program Files\Inno Setup 6\ISCC.exe" set ISCC=C:\Program Files\Inno Setup 6\ISCC.exe
if exist "%LocalAppData%\Programs\Inno Setup 6\ISCC.exe" set ISCC=%LocalAppData%\Programs\Inno Setup 6\ISCC.exe
if defined ISCC goto compile

echo [DL] Inno Setup non detecte - installation automatique via winget...
where winget >nul 2>nul
if errorlevel 1 (
    echo [ERREUR] winget introuvable. Installe Inno Setup manuellement :
    echo          https://jrsoftware.org/isdl.php
    pause
    exit /b 1
)
winget install --id JRSoftware.InnoSetup -e --silent --accept-package-agreements --accept-source-agreements
if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" set ISCC=C:\Program Files (x86)\Inno Setup 6\ISCC.exe
if exist "C:\Program Files\Inno Setup 6\ISCC.exe" set ISCC=C:\Program Files\Inno Setup 6\ISCC.exe
if exist "%LocalAppData%\Programs\Inno Setup 6\ISCC.exe" set ISCC=%LocalAppData%\Programs\Inno Setup 6\ISCC.exe
if not defined ISCC (
    echo [ERREUR] Inno Setup introuvable apres installation.
    echo          Installe-le manuellement : https://jrsoftware.org/isdl.php
    pause
    exit /b 1
)

:compile
echo [OK] Inno Setup detecte.
echo.
echo [BUILD] Compilation de l installateur...
mkdir installer_output 2>nul
"%ISCC%" installer.iss
if errorlevel 1 goto error

echo.
echo ================================================
echo  TERMINE !
echo  Fichier(s) dans installer_output\ :
dir /b installer_output\*.exe
echo  Envoie ce fichier a tes potes !
echo ================================================
pause
exit /b 0

:error
echo [ERREUR] Le build a echoue.
pause
exit /b 1
