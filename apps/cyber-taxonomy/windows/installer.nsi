; Setup for the Cyber Taxonomy (version passed in as /DVERSION=x.y.z)
; Installs for the current user only: no administrator password needed.
Unicode true
!ifndef VERSION
  !define VERSION "1.0.0"
!endif
!include "MUI2.nsh"
Name "Cyber Taxonomy"
OutFile "CyberTaxonomy_${VERSION}_Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\CyberTaxonomy"
RequestExecutionLevel user
SetCompressor /SOLID lzma
VIProductVersion "${VERSION}.0"
VIAddVersionKey "ProductName" "Cyber Taxonomy"
VIAddVersionKey "FileDescription" "Setup - Cyber Taxonomy"
VIAddVersionKey "FileVersion" "${VERSION}"
VIAddVersionKey "ProductVersion" "${VERSION}"
VIAddVersionKey "CompanyName" "IBIN Apps"
VIAddVersionKey "LegalCopyright" "Cyber Taxonomy (c) K.N. Ganeshaiah. Rebuild 2026."
!define MUI_ICON "app.ico"
!define MUI_UNICON "app.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\CyberTaxonomy.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Open Cyber Taxonomy now"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
!define UNINST "Software\Microsoft\Windows\CurrentVersion\Uninstall\CyberTaxonomy"

Section "Install"
  SetOutPath "$INSTDIR"
  File "CyberTaxonomy.exe"
  File "app.ico"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\Cyber Taxonomy"
  CreateShortcut "$SMPROGRAMS\Cyber Taxonomy\Cyber Taxonomy.lnk" "$INSTDIR\CyberTaxonomy.exe" "" "$INSTDIR\app.ico"
  CreateShortcut "$SMPROGRAMS\Cyber Taxonomy\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
  CreateShortcut "$DESKTOP\Cyber Taxonomy.lnk" "$INSTDIR\CyberTaxonomy.exe" "" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINST}" "DisplayName" "Cyber Taxonomy"
  WriteRegStr HKCU "${UNINST}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "${UNINST}" "Publisher" "IBIN Apps"
  WriteRegStr HKCU "${UNINST}" "DisplayIcon" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINST}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${UNINST}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegDWORD HKCU "${UNINST}" "NoModify" 1
  WriteRegDWORD HKCU "${UNINST}" "NoRepair" 1
SectionEnd

Section "Uninstall"
  Delete "$INSTDIR\CyberTaxonomy.exe"
  Delete "$INSTDIR\app.ico"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\Cyber Taxonomy\*.lnk"
  RMDir "$SMPROGRAMS\Cyber Taxonomy"
  Delete "$DESKTOP\Cyber Taxonomy.lnk"
  RMDir /r "$LOCALAPPDATA\CyberTaxonomy"
  DeleteRegKey HKCU "${UNINST}"
SectionEnd
