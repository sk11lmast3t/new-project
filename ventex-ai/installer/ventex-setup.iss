; VENTEX AI Installer Script for Windows
; Uses Inno Setup Compiler

#define AppName "VENTEX AI"
#define AppVersion "1.0.0"
#define AppPublisher "VENTEX AI Team"
#define AppURL "https://ventex.ai"
#define AppExeName "ventex-ai.exe"

[Setup]
AppId={{A1B2C3D4-E5F6-4A5B-8C9D-0E1F2A3B4C5D}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
AppPublisherURL={#AppURL}
AppSupportURL={#AppURL}
AppUpdatesURL={#AppURL}
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
AllowNoIcons=yes
LicenseFile=
OutputDir=dist
OutputBaseFilename=ventex-ai-setup
SetupIconFile=
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
ArchitecturesInstallIn64BitMode=x64

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "quicklaunchicon"; Description: "{cm:CreateQuickLaunchIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked; OnlyBelowVersion: 6.1; Check: not IsAdminInstallMode

[Files]
; Main application executable
Source: "..\apps\desktop\src-tauri\target\release\ventex-ai.exe"; DestDir: "{app}"; Flags: ignoreversion
; Backend Python files
Source: "..\apps\ai-backend\**\*"; DestDir: "{app}\backend"; Flags: ignoreversion recursesubdirs createallsubdirs
; Core library files
Source: "..\packages\core\target\release\*.dll"; DestDir: "{app}"; Flags: ignoreversion
; Documentation
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion isreadme

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExeName}"
Name: "{group}\{cm:UninstallProgram,{#AppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExeName}"; Tasks: desktopicon
Name: "{userappdata}\Microsoft\Internet Explorer\Quick Launch\{#AppName}"; Filename: "{app}\{#AppExeName}"; Tasks: quicklaunchicon

[Run]
Filename: "{app}\{#AppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(AppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[Code]
// Pre-install checks
function InitializeSetup(): Boolean;
var
  ErrorCode: Integer;
  GPUCheck: Boolean;
begin
  Result := True;
  
  // Check for NVIDIA GPU (basic check via registry)
  // In production, would use NVML or WMI for more accurate detection
  GPUCheck := RegKeyExists(HKEY_LOCAL_MACHINE, 'SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}');
  
  if not GPUCheck then
  begin
    if MsgBox('No NVIDIA GPU detected. VENTEX AI requires an NVIDIA GPU with CUDA support.' + #13#10 +
              'Do you want to continue with installation anyway?', mbConfirmation, MB_YESNO) = IDNO then
    begin
      Result := False;
    end;
  end;
  
  // Check disk space (require at least 10GB free)
  // This is a simplified check - in production would check actual free space
end;

function InitializeUninstall(): Boolean;
begin
  Result := True;
  // Could add cleanup logic here
end;

