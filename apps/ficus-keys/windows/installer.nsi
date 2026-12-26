; Setup for the Ficus Keys (version passed in as /DVERSION=x.y.z)
; Installs for the current user only: no administrator password needed.
Unicode true
!ifndef VERSION
  !define VERSION "1.0.0"
!endif
!include "MUI2.nsh"
Name "Ficus Keys"
OutFile "FicusKeys_${VERSION}_Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\FicusKeys"
RequestExecutionLevel user
SetCompressor /SOLID lzma
VIProductVersion "${VERSION}.0"
VIAddVersionKey "ProductName" "Ficus Keys"
VIAddVersionKey "FileDescription" "Setup - Ficus Keys"
VIAddVersionKey "FileVersion" "${VERSION}"
VIAddVersionKey "ProductVersion" "${VERSION}"
VIAddVersionKey "CompanyName" "IBIN Apps"
VIAddVersionKey "LegalCopyright" "Ficus Keys (c) K.N. Ganeshaiah. Rebuild 2026."
!define MUI_ICON "app.ico"
!define MUI_UNICON "app.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\FicusKeys.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Open Ficus Keys now"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
!define UNINST "Software\Microsoft\Windows\CurrentVersion\Uninstall\FicusKeys"

Section "Install"
  SetOutPath "$INSTDIR"
  File "FicusKeys.exe"
  File "app.ico"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\Ficus Keys"
  CreateShortcut "$SMPROGRAMS\Ficus Keys\Ficus Keys.lnk" "$INSTDIR\FicusKeys.exe" "" "$INSTDIR\app.ico"
  CreateShortcut "$SMPROGRAMS\Ficus Keys\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
  CreateShortcut "$DESKTOP\Ficus Keys.lnk" "$INSTDIR\FicusKeys.exe" "" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINST}" "DisplayName" "Ficus Keys"
  WriteRegStr HKCU "${UNINST}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "${UNINST}" "Publisher" "IBIN Apps"
  WriteRegStr HKCU "${UNINST}" "DisplayIcon" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINST}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${UNINST}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegDWORD HKCU "${UNINST}" "NoModify" 1
  WriteRegDWORD HKCU "${UNINST}" "NoRepair" 1
SectionEnd

Section "Uninstall"
  Delete "$INSTDIR\FicusKeys.exe"
  Delete "$INSTDIR\app.ico"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\Ficus Keys\*.lnk"
  RMDir "$SMPROGRAMS\Ficus Keys"
  Delete "$DESKTOP\Ficus Keys.lnk"
  RMDir /r "$LOCALAPPDATA\FicusKeys"
  DeleteRegKey HKCU "${UNINST}"
SectionEnd
