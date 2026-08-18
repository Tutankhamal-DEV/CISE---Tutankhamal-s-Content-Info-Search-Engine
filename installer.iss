[Setup]
; Basic setup info
AppName=Tutankhamal Content Info Search Engine
AppVersion=1.0.0
AppPublisher=Tutankhamal DEV
AppPublisherURL=https://tutankhamal.com
AppSupportURL=https://tutankhamal.com
AppUpdatesURL=https://tutankhamal.com

; Set the default installation folder to LocalAppData so the app can freely write to /output 
; without triggering Windows UAC Permission Denied errors.
DefaultDirName={localappdata}\Tutankhamal DEV\Content Info Search Engine
DefaultGroupName=CISE - Content Info Search Engine
DisableProgramGroupPage=yes
; Make the installer run as current user (no admin rights needed for LocalAppData)
PrivilegesRequired=lowest

; Installer visuals
SetupIconFile=assets\icon.ico
UninstallDisplayIcon={app}\TutankhamalSearchEngine.exe
Compression=lzma2/ultra64
SolidCompression=yes
OutputDir=dist\Setup
OutputBaseFilename=CISE_Installer_v1.0.0
; WizardImageFile=assets\wizard_image.bmp (Optional: Add later if available)
; WizardSmallImageFile=assets\wizard_small.bmp (Optional: Add later if available)

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
; Notice: The user MUST build 'dist\TutankhamalSearchEngine.exe' with PyInstaller before running this installer compiler.
Source: "dist\TutankhamalSearchEngine.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "assets\*"; DestDir: "{app}\assets"; Flags: ignoreversion recursesubdirs createallsubdirs
; Empty Output folder so it's ready exactly as requested
Source: "output\*"; DestDir: "{app}\output"; Flags: ignoreversion recursesubdirs createallsubdirs skipifsourcedoesntexist

[Icons]
Name: "{group}\CISE - Content Info Search Engine"; Filename: "{app}\TutankhamalSearchEngine.exe"; WorkingDir: "{app}"
Name: "{group}\{cm:UninstallProgram,CISE - Content Info Search Engine}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\CISE - Content Info Search Engine"; Filename: "{app}\TutankhamalSearchEngine.exe"; Tasks: desktopicon; WorkingDir: "{app}"

[Run]
Filename: "{app}\TutankhamalSearchEngine.exe"; Description: "{cm:LaunchProgram,CISE - Content Info Search Engine}"; Flags: nowait postinstall skipifsilent
