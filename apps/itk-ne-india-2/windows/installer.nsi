; Setup for the ITK of North East India 2 (version passed in as /DVERSION=x.y.z)
; Installs for the current user only: no administrator password needed.
Unicode true
!ifndef VERSION
  !define VERSION "1.0.0"
!endif
!include "MUI2.nsh"
Name "ITK of North East India 2"
OutFile "ITKNorthEastIndia2_${VERSION}_Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\ITKNorthEastIndia2"
RequestExecutionLevel user
SetCompressor /SOLID lzma
VIProductVersion "${VERSION}.0"
VIAddVersionKey "ProductName" "ITK of North East India 2"
VIAddVersionKey "FileDescription" "Setup - ITK of North East India 2"
VIAddVersionKey "FileVersion" "${VERSION}"
VIAddVersionKey "ProductVersion" "${VERSION}"
VIAddVersionKey "CompanyName" "IBIN Apps"
VIAddVersionKey "LegalCopyright" "ITK of North East India 2 (c) K.N. Ganeshaiah. Rebuild 2026."
!define MUI_ICON "app.ico"
!define MUI_UNICON "app.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\ITKNorthEastIndia2.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Open ITK of North East India 2 now"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
!define UNINST "Software\Microsoft\Windows\CurrentVersion\Uninstall\ITKNorthEastIndia2"

Section "Install"
  SetOutPath "$INSTDIR"
  File "ITKNorthEastIndia2.exe"
  File "app.ico"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\ITK of North East India 2"
  CreateShortcut "$SMPROGRAMS\ITK of North East India 2\ITK of North East India 2.lnk" "$INSTDIR\ITKNorthEastIndia2.exe" "" "$INSTDIR\app.ico"
  CreateShortcut "$SMPROGRAMS\ITK of North East India 2\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
  CreateShortcut "$DESKTOP\ITK of North East India 2.lnk" "$INSTDIR\ITKNorthEastIndia2.exe" "" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINST}" "DisplayName" "ITK of North East India 2"
  WriteRegStr HKCU "${UNINST}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "${UNINST}" "Publisher" "IBIN Apps"
  WriteRegStr HKCU "${UNINST}" "DisplayIcon" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINST}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${UNINST}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegDWORD HKCU "${UNINST}" "NoModify" 1
  WriteRegDWORD HKCU "${UNINST}" "NoRepair" 1
SectionEnd

Section "Uninstall"
  Delete "$INSTDIR\ITKNorthEastIndia2.exe"
  Delete "$INSTDIR\app.ico"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\ITK of North East India 2\*.lnk"
  RMDir "$SMPROGRAMS\ITK of North East India 2"
  Delete "$DESKTOP\ITK of North East India 2.lnk"
  RMDir /r "$LOCALAPPDATA\ITKNorthEastIndia2"
  DeleteRegKey HKCU "${UNINST}"
SectionEnd
