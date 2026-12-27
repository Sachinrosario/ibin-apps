; Setup for the GIS for GKVK (version passed in as /DVERSION=x.y.z)
; Installs for the current user only: no administrator password needed.
Unicode true
!ifndef VERSION
  !define VERSION "1.0.0"
!endif
!include "MUI2.nsh"
Name "GIS for GKVK"
OutFile "GISforGKVK_${VERSION}_Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\GISforGKVK"
RequestExecutionLevel user
SetCompressor /SOLID lzma
VIProductVersion "${VERSION}.0"
VIAddVersionKey "ProductName" "GIS for GKVK"
VIAddVersionKey "FileDescription" "Setup - GIS for GKVK"
VIAddVersionKey "FileVersion" "${VERSION}"
VIAddVersionKey "ProductVersion" "${VERSION}"
VIAddVersionKey "CompanyName" "IBIN Apps"
VIAddVersionKey "LegalCopyright" "GIS for GKVK (c) K.N. Ganeshaiah. Rebuild 2026."
!define MUI_ICON "app.ico"
!define MUI_UNICON "app.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\GISforGKVK.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Open GIS for GKVK now"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
!define UNINST "Software\Microsoft\Windows\CurrentVersion\Uninstall\GISforGKVK"

Section "Install"
  SetOutPath "$INSTDIR"
  File "GISforGKVK.exe"
  File "app.ico"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\GIS for GKVK"
  CreateShortcut "$SMPROGRAMS\GIS for GKVK\GIS for GKVK.lnk" "$INSTDIR\GISforGKVK.exe" "" "$INSTDIR\app.ico"
  CreateShortcut "$SMPROGRAMS\GIS for GKVK\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
  CreateShortcut "$DESKTOP\GIS for GKVK.lnk" "$INSTDIR\GISforGKVK.exe" "" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINST}" "DisplayName" "GIS for GKVK"
  WriteRegStr HKCU "${UNINST}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "${UNINST}" "Publisher" "IBIN Apps"
  WriteRegStr HKCU "${UNINST}" "DisplayIcon" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINST}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${UNINST}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegDWORD HKCU "${UNINST}" "NoModify" 1
  WriteRegDWORD HKCU "${UNINST}" "NoRepair" 1
SectionEnd

Section "Uninstall"
  Delete "$INSTDIR\GISforGKVK.exe"
  Delete "$INSTDIR\app.ico"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\GIS for GKVK\*.lnk"
  RMDir "$SMPROGRAMS\GIS for GKVK"
  Delete "$DESKTOP\GIS for GKVK.lnk"
  RMDir /r "$LOCALAPPDATA\GISforGKVK"
  DeleteRegKey HKCU "${UNINST}"
SectionEnd
