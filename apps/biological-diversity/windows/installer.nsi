; Setup for the Biological Diversity (version passed in as /DVERSION=x.y.z)
; Installs for the current user only: no administrator password needed.
Unicode true
!ifndef VERSION
  !define VERSION "1.0.0"
!endif
!include "MUI2.nsh"
Name "Biological Diversity"
OutFile "BiologicalDiversity_${VERSION}_Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\BiologicalDiversity"
RequestExecutionLevel user
SetCompressor /SOLID lzma
VIProductVersion "${VERSION}.0"
VIAddVersionKey "ProductName" "Biological Diversity"
VIAddVersionKey "FileDescription" "Setup - Biological Diversity"
VIAddVersionKey "FileVersion" "${VERSION}"
VIAddVersionKey "ProductVersion" "${VERSION}"
VIAddVersionKey "CompanyName" "IBIN Apps"
VIAddVersionKey "LegalCopyright" "Biological Diversity (c) K.N. Ganeshaiah. Rebuild 2026."
!define MUI_ICON "app.ico"
!define MUI_UNICON "app.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\BiologicalDiversity.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Open Biological Diversity now"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
!define UNINST "Software\Microsoft\Windows\CurrentVersion\Uninstall\BiologicalDiversity"

Section "Install"
  SetOutPath "$INSTDIR"
  File "BiologicalDiversity.exe"
  File "app.ico"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\Biological Diversity"
  CreateShortcut "$SMPROGRAMS\Biological Diversity\Biological Diversity.lnk" "$INSTDIR\BiologicalDiversity.exe" "" "$INSTDIR\app.ico"
  CreateShortcut "$SMPROGRAMS\Biological Diversity\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
  CreateShortcut "$DESKTOP\Biological Diversity.lnk" "$INSTDIR\BiologicalDiversity.exe" "" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINST}" "DisplayName" "Biological Diversity"
  WriteRegStr HKCU "${UNINST}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "${UNINST}" "Publisher" "IBIN Apps"
  WriteRegStr HKCU "${UNINST}" "DisplayIcon" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINST}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${UNINST}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegDWORD HKCU "${UNINST}" "NoModify" 1
  WriteRegDWORD HKCU "${UNINST}" "NoRepair" 1
SectionEnd

Section "Uninstall"
  Delete "$INSTDIR\BiologicalDiversity.exe"
  Delete "$INSTDIR\app.ico"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\Biological Diversity\*.lnk"
  RMDir "$SMPROGRAMS\Biological Diversity"
  Delete "$DESKTOP\Biological Diversity.lnk"
  RMDir /r "$LOCALAPPDATA\BiologicalDiversity"
  DeleteRegKey HKCU "${UNINST}"
SectionEnd
