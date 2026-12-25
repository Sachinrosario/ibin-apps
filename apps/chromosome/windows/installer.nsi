; Setup for the Plant Chromosome Database (version passed in as /DVERSION=x.y.z)
; Installs for the current user only: no administrator password needed.
Unicode true
!ifndef VERSION
  !define VERSION "1.0.0"
!endif
!include "MUI2.nsh"
Name "Plant Chromosome Database"
OutFile "PlantChromosome_${VERSION}_Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\PlantChromosome"
RequestExecutionLevel user
SetCompressor /SOLID lzma
VIProductVersion "${VERSION}.0"
VIAddVersionKey "ProductName" "Plant Chromosome Database"
VIAddVersionKey "FileDescription" "Setup - Plant Chromosome Database"
VIAddVersionKey "FileVersion" "${VERSION}"
VIAddVersionKey "ProductVersion" "${VERSION}"
VIAddVersionKey "CompanyName" "IBIN Apps"
VIAddVersionKey "LegalCopyright" "Plant Chromosome Database (c) K.N. Ganeshaiah. Rebuild 2026."
!define MUI_ICON "app.ico"
!define MUI_UNICON "app.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\PlantChromosome.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Open Plant Chromosome Database now"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
!define UNINST "Software\Microsoft\Windows\CurrentVersion\Uninstall\PlantChromosome"

Section "Install"
  SetOutPath "$INSTDIR"
  File "PlantChromosome.exe"
  File "app.ico"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\Plant Chromosome Database"
  CreateShortcut "$SMPROGRAMS\Plant Chromosome Database\Plant Chromosome Database.lnk" "$INSTDIR\PlantChromosome.exe" "" "$INSTDIR\app.ico"
  CreateShortcut "$SMPROGRAMS\Plant Chromosome Database\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
  CreateShortcut "$DESKTOP\Plant Chromosome Database.lnk" "$INSTDIR\PlantChromosome.exe" "" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINST}" "DisplayName" "Plant Chromosome Database"
  WriteRegStr HKCU "${UNINST}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "${UNINST}" "Publisher" "IBIN Apps"
  WriteRegStr HKCU "${UNINST}" "DisplayIcon" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINST}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${UNINST}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegDWORD HKCU "${UNINST}" "NoModify" 1
  WriteRegDWORD HKCU "${UNINST}" "NoRepair" 1
SectionEnd

Section "Uninstall"
  Delete "$INSTDIR\PlantChromosome.exe"
  Delete "$INSTDIR\app.ico"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\Plant Chromosome Database\*.lnk"
  RMDir "$SMPROGRAMS\Plant Chromosome Database"
  Delete "$DESKTOP\Plant Chromosome Database.lnk"
  RMDir /r "$LOCALAPPDATA\PlantChromosome"
  DeleteRegKey HKCU "${UNINST}"
SectionEnd
