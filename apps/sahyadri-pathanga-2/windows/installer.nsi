; Setup for the Sahyadri Pathanga 2 (version passed in as /DVERSION=x.y.z)
; Installs for the current user only: no administrator password needed.
Unicode true
!ifndef VERSION
  !define VERSION "1.0.0"
!endif
!include "MUI2.nsh"
Name "Sahyadri Pathanga 2"
OutFile "SahyadriPathanga2_${VERSION}_Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\SahyadriPathanga2"
RequestExecutionLevel user
SetCompressor /SOLID lzma
VIProductVersion "${VERSION}.0"
VIAddVersionKey "ProductName" "Sahyadri Pathanga 2"
VIAddVersionKey "FileDescription" "Setup - Sahyadri Pathanga 2"
VIAddVersionKey "FileVersion" "${VERSION}"
VIAddVersionKey "ProductVersion" "${VERSION}"
VIAddVersionKey "CompanyName" "IBIN Apps"
VIAddVersionKey "LegalCopyright" "Sahyadri Pathanga 2 (c) K.N. Ganeshaiah. Rebuild 2026."
!define MUI_ICON "app.ico"
!define MUI_UNICON "app.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\SahyadriPathanga2.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Open Sahyadri Pathanga 2 now"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
!define UNINST "Software\Microsoft\Windows\CurrentVersion\Uninstall\SahyadriPathanga2"

Section "Install"
  SetOutPath "$INSTDIR"
  File "SahyadriPathanga2.exe"
  File "app.ico"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\Sahyadri Pathanga 2"
  CreateShortcut "$SMPROGRAMS\Sahyadri Pathanga 2\Sahyadri Pathanga 2.lnk" "$INSTDIR\SahyadriPathanga2.exe" "" "$INSTDIR\app.ico"
  CreateShortcut "$SMPROGRAMS\Sahyadri Pathanga 2\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
  CreateShortcut "$DESKTOP\Sahyadri Pathanga 2.lnk" "$INSTDIR\SahyadriPathanga2.exe" "" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINST}" "DisplayName" "Sahyadri Pathanga 2"
  WriteRegStr HKCU "${UNINST}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "${UNINST}" "Publisher" "IBIN Apps"
  WriteRegStr HKCU "${UNINST}" "DisplayIcon" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINST}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${UNINST}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegDWORD HKCU "${UNINST}" "NoModify" 1
  WriteRegDWORD HKCU "${UNINST}" "NoRepair" 1
SectionEnd

Section "Uninstall"
  Delete "$INSTDIR\SahyadriPathanga2.exe"
  Delete "$INSTDIR\app.ico"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\Sahyadri Pathanga 2\*.lnk"
  RMDir "$SMPROGRAMS\Sahyadri Pathanga 2"
  Delete "$DESKTOP\Sahyadri Pathanga 2.lnk"
  RMDir /r "$LOCALAPPDATA\SahyadriPathanga2"
  DeleteRegKey HKCU "${UNINST}"
SectionEnd
