#define Nombre "G Battery"
#define Version "1.0.0"

[Setup]
AppId={{6E0B7C52-3B1D-4C0E-9C55-0A733BA77E21}
AppName={#Nombre}
AppVersion={#Version}
DefaultDirName={autopf}\GBattery
DisableProgramGroupPage=yes
DisableDirPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
AppMutex=Local\g_battery_g733
SetupIconFile=icono.ico
UninstallDisplayIcon={app}\GBattery.exe
OutputDir=dist
OutputBaseFilename=GBattery-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
es.Inicio=Iniciar con Windows
en.Inicio=Start with Windows

[Tasks]
Name: "inicio"; Description: "{cm:Inicio}"

[InstallDelete]
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\GBattery\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs

[Icons]
Name: "{autoprograms}\{#Nombre}"; Filename: "{app}\GBattery.exe"

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "G Battery"; ValueData: """{app}\GBattery.exe"""; Tasks: inicio
; Al desinstalar se quita tambien si se activo desde el menu de la app
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: none; ValueName: "G Battery"; Flags: uninsdeletevalue

[Run]
Filename: "{app}\GBattery.exe"; Description: "{cm:LaunchProgram,{#Nombre}}"; Flags: nowait postinstall skipifsilent
