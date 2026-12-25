; Setup for the Pest Identification Kit (version passed in as /DVERSION=x.y.z)
; Installs for the current user only: no administrator password needed.
Unicode true
!ifndef VERSION
  !define VERSION "1.0.0"
!endif
!include "MUI2.nsh"
Name "Pest Identification Kit"
OutFile "PestIdentification_${VERSION}_Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\PestIdentification"
RequestExecutionLevel user
SetCompressor /SOLID lzma
VIProductVersion "${VERSION}.0"
VIAddVersionKey "ProductName" "Pest Identification Kit"
VIAddVersionKey "FileDescription" "Setup - Pest Identification Kit"
VIAddVersionKey "FileVersion" "${VERSION}"
VIAddVersionKey "ProductVersion" "${VERSION}"
VIAddVersionKey "CompanyName" "IBIN Apps"
VIAddVersionKey "LegalCopyright" "Pest Identification Kit (c) K.N. Ganeshaiah. Rebuild 2026."
!define MUI_ICON "app.ico"
!define MUI_UNICON "app.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\PestIdentification.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Open Pest Identification Kit now"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
!define UNINST "Software\Microsoft\Windows\CurrentVersion\Uninstall\PestIdentification"

Section "Install"
  SetOutPath "$INSTDIR"
  File "PestIdentification.exe"
  File "app.ico"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\Pest Identification Kit"
  CreateShortcut "$SMPROGRAMS\Pest Identification Kit\Pest Identification Kit.lnk" "$INSTDIR\PestIdentification.exe" "" "$INSTDIR\app.ico"
  CreateShortcut "$SMPROGRAMS\Pest Identification Kit\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
  CreateShortcut "$DESKTOP\Pest Identification Kit.lnk" "$INSTDIR\PestIdentification.exe" "" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINST}" "DisplayName" "Pest Identification Kit"
  WriteRegStr HKCU "${UNINST}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "${UNINST}" "Publisher" "IBIN Apps"
  WriteRegStr HKCU "${UNINST}" "DisplayIcon" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINST}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${UNINST}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegDWORD HKCU "${UNINST}" "NoModify" 1
  WriteRegDWORD HKCU "${UNINST}" "NoRepair" 1
SectionEnd

Section "Uninstall"
  Delete "$INSTDIR\PestIdentification.exe"
  Delete "$INSTDIR\app.ico"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\Pest Identification Kit\*.lnk"
  RMDir "$SMPROGRAMS\Pest Identification Kit"
  Delete "$DESKTOP\Pest Identification Kit.lnk"
  RMDir /r "$LOCALAPPDATA\PestIdentification"
  DeleteRegKey HKCU "${UNINST}"
SectionEnd
