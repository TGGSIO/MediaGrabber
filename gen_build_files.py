"""
Génère version_info.txt (métadonnées de l'exe) et installer.iss (Inno Setup)
à partir de mediagrabber_app/version.py — la version n'est écrite qu'à un endroit.
Appelé automatiquement par build.bat et build_installer.bat.
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def _read_version():
    # Lecture texte (pas d'import) : n'exécute pas le package
    src = open(os.path.join(HERE, "mediagrabber_app", "version.py"), encoding="utf-8").read()
    get = lambda k: re.search(rf'^{k}\s*=\s*"([^"]*)"', src, re.M).group(1)
    return get("APP_NAME"), get("VERSION"), get("AUTHOR"), get("DESCRIPTION")


name, version, author, description = _read_version()
parts = (version.split(".") + ["0", "0", "0"])[:4]
v4 = tuple(int(p) for p in parts)
v4s = ".".join(map(str, v4))
short = ".".join(parts[:2])
setup_name = f"{name}_Setup_v{short if parts[2] == '0' else version}"      # 2.5.0 -> v2.5, 2.5.1 -> v2.5.1

# ── _build_info.py : version de yt-dlp intégrée à l'exe ─────────────────────
# Permet à l'app de savoir si le yt-dlp téléchargé est plus récent que l'intégré.
try:
    from importlib.metadata import version as _pkg_version
    ytdlp_version = _pkg_version("yt-dlp")
except Exception:
    ytdlp_version = "0"
with open(os.path.join(HERE, "mediagrabber_app", "_build_info.py"), "w", encoding="utf-8") as f:
    f.write(f'# Généré par gen_build_files.py\nYTDLP_VERSION = "{ytdlp_version}"\n')

# ── yt-dlp-ejs : le composant de yt-dlp qui répond aux vérifications de YouTube ─
# Chaque yt-dlp veut sa version exacte. Avant la 2.6.5, elle était trop ancienne sous Windows et absente sur Mac et Linux :
# yt-dlp s'en passait, avec moins de formats.
if ytdlp_version != "0":
    from importlib.metadata import PackageNotFoundError, requires
    wanted = next(m[1] for r in requires("yt-dlp") if (m := re.match(r"yt-dlp-ejs==([\d.]+)", r)))
    try: found = _pkg_version("yt-dlp-ejs")
    except PackageNotFoundError: found = None
    if found != wanted:
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", f"yt-dlp-ejs=={wanted}"], check=True)
    print(f"yt-dlp {ytdlp_version}, yt-dlp-ejs {wanted}")

# ── version_info.txt (PyInstaller --version-file) ───────────────────────────
version_info = f"""# Généré par gen_build_files.py — ne pas modifier à la main
VSVersionInfo(
  ffi=FixedFileInfo(filevers={v4}, prodvers={v4}, mask=0x3f, flags=0x0,
                    OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[
    StringFileInfo([
      StringTable('040c04b0', [
        StringStruct('CompanyName', {author!r}),
        StringStruct('FileDescription', {description!r}),
        StringStruct('FileVersion', {v4s!r}),
        StringStruct('InternalName', {name!r}),
        StringStruct('LegalCopyright', '© 2026 {author}. Licence MIT.'),
        StringStruct('OriginalFilename', '{name}.exe'),
        StringStruct('ProductName', {name!r}),
        StringStruct('ProductVersion', {v4s!r})])
    ]),
    VarFileInfo([VarStruct('Translation', [1036, 1200])])
  ]
)
"""
with open(os.path.join(HERE, "version_info.txt"), "w", encoding="utf-8") as f:
    f.write(version_info)

# ── installer.iss (Inno Setup, fins de ligne CRLF) ──────────────────────────
icon = next((i for i in ("mediagrabber.ico",) if os.path.exists(os.path.join(HERE, i))), "")

# Langues de l'installateur : nom, fichier d'Inno Setup, code de la langue dans l'application.
# Un nom court (« fa ») : Inno Setup n'a pas cette langue, nos textes sont dans installateur/ et le reste vient de l'anglais
LANGUAGES = [("french", "Languages\\French.isl", "FR"), ("english", "Default.isl", "EN"), ("spanish", "Languages\\Spanish.isl", "ES"),
             ("german", "Languages\\German.isl", "DE"), ("italian", "Languages\\Italian.isl", "IT"),
             ("portuguese", "Languages\\BrazilianPortuguese.isl", "PT"),
             ("dutch", "Languages\\Dutch.isl", "NL"), ("polish", "Languages\\Polish.isl", "PL"), ("turkish", "Languages\\Turkish.isl", "TR"),
             ("russian", "Languages\\Russian.isl", "RU"), ("ukrainian", "Languages\\Ukrainian.isl", "UK"), ("arabic", "Languages\\Arabic.isl", "AR"),
             ("persian", "fa", "FA"), ("urdu", "ur", "UR"), ("hindi", "hi", "HI"),
             ("bengali", "bn", "BN"), ("tamil", "Languages\\Tamil.isl", "TA"), ("chinese", "zh", "ZH"),
             ("japanese", "Languages\\Japanese.isl", "JA"), ("korean", "Languages\\Korean.isl", "KO"), ("vietnamese", "vi", "VI"),
             ("thai", "Languages\\Thai.isl", "TH"), ("indonesian", "id", "ID"), ("filipino", "tl", "TL"),
             ("swahili", "sw", "SW")]
isl = lambda f: f"compiler:{f}" if f.endswith(".isl") else f"compiler:Default.isl,installateur\\{f}.isl"

iss = [
    "; Généré par gen_build_files.py — ne pas modifier à la main",
    "[Setup]",
    # Pas d'AppId explicite : Inno utilise AppName, comme la v2 déjà installée chez
    # tes potes -> la nouvelle version se met à jour par-dessus au lieu de se dupliquer
    f"AppName={name}",
    f"AppVersion={version}",
    f"AppVerName={name} v{short}",
    f"AppPublisher={author}",
    f"DefaultDirName={{autopf}}\\{name}",
    f"DefaultGroupName={name}",
    "AllowNoIcons=yes",
    "OutputDir=installer_output",
    f"OutputBaseFilename={setup_name}",
]
if icon:
    iss.append(f"SetupIconFile={icon}")
iss += [
    "Compression=lzma2/ultra64",
    "LZMAUseSeparateProcess=yes",
    "SolidCompression=yes",
    "WizardStyle=modern",
    "PrivilegesRequired=lowest",
    # commandline : la mise à jour automatique passe /CURRENTUSER ou /ALLUSERS
    "PrivilegesRequiredOverridesAllowed=commandline dialog",
    # Ferme l'app si elle tourne pendant une mise à jour
    "CloseApplications=yes",
    # Liste de désinstallation neuve à chaque mise à jour : ajoutée à celle d'une version d'avant la 2.6.4, elle gardait
    # sa consigne d'effacer tout le dossier, fichiers de l'utilisateur compris. Rien n'est perdu : tout est réinstallé.
    "UninstallLogMode=overwrite",
    f"UninstallDisplayIcon={{app}}\\{name}.exe",
    f"UninstallDisplayName={name} v{short}",
    f"VersionInfoVersion={v4s}",
    f"VersionInfoProductVersion={version}",
    f"VersionInfoProductName={name}",
    f"VersionInfoDescription={description}",
    f"VersionInfoCopyright=© 2026 {author}. Licence MIT.",
    f"VersionInfoCompany={author}",
    f"VersionInfoOriginalFileName={setup_name}.exe",
    "",
    "[Languages]",
    *(f'Name: "{n}"; MessagesFile: "{isl(f)}"' for n, f, _ in LANGUAGES),
    "",
    "[CustomMessages]",
    *(f"{n}.AppLang={code}" for n, _, code in LANGUAGES),
    "",
    "[Tasks]",
    'Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"',
    f'Name: "startup"; Description: "{{cm:AutoStartProgram,{name}}}"; GroupDescription: "{{cm:AutoStartProgramGroupDescription}}"; Flags: unchecked',
    "",
    # Ancienne version (exe unique) ou anciennes bibliothèques : on repart propre
    "[InstallDelete]",
    'Type: filesandordirs; Name: "{app}\\_internal"',
    # Ce raccourci porte un nom traduit : ceux des autres langues (et l'ancien) partent
    *(f'Type: files; Name: "{{group}}\\{old % name}.lnk"' for old in
      ("Desinstaller %s", "Désinstaller %s", "Uninstall %s", "Desinstalar %s", "Desinstalar o %s", "%s entfernen", "Disinstalla %s",
       "Verwijder %s", "Dezinstalacja aplikacji %s", "%s uygulamasını kaldır", "Деинсталлировать %s", "Видалити %s", "إزالة تثبيت %s",
       "حذف %s", "%s اَن انسٹال کریں", "%s अनइंस्टॉल करें", "%s আনইনস্টল করুন", "%s நிறுவல் நீக்குதல்", "卸载 %s",
       "%s をアンインストールする", "%s 제거", "Gỡ cài đặt %s", "ถอนการติดตั้ง %s", "Hapus instalasi %s", "I-uninstall ang %s",
       "Ondoa %s")),
    "",
    "[Files]",
    # Build --onedir : MediaGrabber.exe + dossier _internal (démarrage ~2x plus rapide)
    f'Source: "dist\\{name}\\*"; DestDir: "{{app}}"; Flags: ignoreversion recursesubdirs createallsubdirs',
    "",
    "[Icons]",
    f'Name: "{{group}}\\{name}";              Filename: "{{app}}\\{name}.exe"',
    f'Name: "{{group}}\\{{cm:UninstallProgram,{name}}}"; Filename: "{{uninstallexe}}"',
    # {autodesktop} : bureau de l'utilisateur en install sans admin, bureau commun sinon
    # (avant : {commondesktop}, inadapté à PrivilegesRequired=lowest)
    f'Name: "{{autodesktop}}\\{name}";        Filename: "{{app}}\\{name}.exe"; Tasks: desktopicon',
    "",
    "[Registry]",
    f'Root: HKCU; Subkey: "Software\\Microsoft\\Windows\\CurrentVersion\\Run"; ValueType: string; ValueName: "{name}"; ValueData: """{{app}}\\{name}.exe"""; Flags: uninsdeletevalue; Tasks: startup',
    # Extension pour navigateur : MediaGrabber s'y présente (bouton Installer des réglages), la désinstallation l'efface
    *(f'Root: HKCU; Subkey: "Software\\{k}\\NativeMessagingHosts\\com.tggsio.mediagrabber"; Flags: dontcreatekey uninsdeletekey'
      for k in ("Google\\Chrome", "Microsoft\\Edge", "BraveSoftware\\Brave-Browser", "Chromium", "Vivaldi", "Mozilla")),
    "",
    "[Run]",
    f'Filename: "{{app}}\\{name}.exe"; Description: "{{cm:LaunchProgram,{name}}}"; Flags: nowait postinstall skipifsilent',
    # Mise à jour automatique (installation silencieuse) : relance l'app à la fin
    f'Filename: "{{app}}\\{name}.exe"; Flags: nowait runasoriginaluser; Check: WizardSilent',
    "",
    "[UninstallDelete]",
    # Seulement ce qui est à l'application : le dossier choisi à l'installation peut contenir les fichiers de l'utilisateur
    'Type: filesandordirs; Name: "{app}\\_internal"',
    'Type: files; Name: "{app}\\langue.txt"',
    'Type: dirifempty; Name: "{app}"',
    "",
    "[Code]",
    # La langue choisie ici devient celle de l'application (lue par i18n.start_language). La date fait compter
    # chaque nouveau choix une seule fois. Une mise à jour automatique ne demande rien : elle ne touche pas à la langue.
    "procedure CurStepChanged(CurStep: TSetupStep);",
    "begin",
    "  if (CurStep = ssPostInstall) and ((not WizardSilent) or (ExpandConstant('{param:LANG|}') <> '')) then",
    "    SaveStringToFile(ExpandConstant('{app}\\langue.txt'), CustomMessage('AppLang') + ' ' + GetDateTimeString('yyyy-mm-dd hh:nn:ss', '-', ':'), False);",
    "end;",
]
with open(os.path.join(HERE, "installer.iss"), "w", encoding="utf-8-sig", newline="") as f:
    # BOM UTF-8 : sans lui, Inno Setup lit le fichier en ANSI et casse les accents
    f.write("\r\n".join(iss) + "\r\n")

print(f"version {version} -> version_info.txt + installer.iss ({setup_name}.exe)" + (f", icone: {icon}" if icon else ", sans icone"))
