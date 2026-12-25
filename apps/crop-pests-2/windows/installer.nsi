; Setup for the Crop Pests 2 (version passed in as /DVERSION=x.y.z)
; Installs for the current user only: no administrator password needed.
Unicode true
!ifndef VERSION
  !define VERSION "1.0.0"
!endif
!include "MUI2.nsh"
Name "Crop Pests 2"
OutFile "CropPests2_${VERSION}_Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\CropPests2"
RequestExecutionLevel user
SetCompressor /SOLID lzma
VIProductVersion "${VERSION}.0"
VIAddVersionKey "ProductName" "Crop Pests 2"
VIAddVersionKey "FileDescription" "Setup - Crop Pests 2"
VIAddVersionKey "FileVersion" "${VERSION}"
VIAddVersionKey "ProductVersion" "${VERSION}"
VIAddVersionKey "CompanyName" "IBIN Apps"
VIAddVersionKey "LegalCopyright" "Crop Pests 2 (c) K.N. Ganeshaiah. Rebuild 2026."
!define MUI_ICON "app.ico"
!define MUI_UNICON "app.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\CropPests2.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Open Crop Pests 2 now"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
!define UNINST "Software\Microsoft\Windows\CurrentVersion\Uninstall\CropPests2"

Section "Install"
  SetOutPath "$INSTDIR"
  File "CropPests2.exe"
  File "app.ico"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\Crop Pests 2"
  CreateShortcut "$SMPROGRAMS\Crop Pests 2\Crop Pests 2.lnk" "$INSTDIR\CropPests2.exe" "" "$INSTDIR\app.ico"
  CreateShortcut "$SMPROGRAMS\Crop Pests 2\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
  CreateShortcut "$DESKTOP\Crop Pests 2.lnk" "$INSTDIR\CropPests2.exe" "" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINST}" "DisplayName" "Crop Pests 2"
  WriteRegStr HKCU "${UNINST}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "${UNINST}" "Publisher" "IBIN Apps"
  WriteRegStr HKCU "${UNINST}" "DisplayIcon" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINST}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${UNINST}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegDWORD HKCU "${UNINST}" "NoModify" 1
  WriteRegDWORD HKCU "${UNINST}" "NoRepair" 1
SectionEnd

Section "Uninstall"
  Delete "$INSTDIR\CropPests2.exe"
  Delete "$INSTDIR\app.ico"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\Crop Pests 2\*.lnk"
  RMDir "$SMPROGRAMS\Crop Pests 2"
  Delete "$DESKTOP\Crop Pests 2.lnk"
  RMDir /r "$LOCALAPPDATA\CropPests2"
  DeleteRegKey HKCU "${UNINST}"
SectionEnd
