; Setup for the Species Cluster (version passed in as /DVERSION=x.y.z)
; Installs for the current user only: no administrator password needed.
Unicode true
!ifndef VERSION
  !define VERSION "1.0.0"
!endif
!include "MUI2.nsh"
Name "Species Cluster"
OutFile "SpeciesCluster_${VERSION}_Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\SpeciesCluster"
RequestExecutionLevel user
SetCompressor /SOLID lzma
VIProductVersion "${VERSION}.0"
VIAddVersionKey "ProductName" "Species Cluster"
VIAddVersionKey "FileDescription" "Setup - Species Cluster"
VIAddVersionKey "FileVersion" "${VERSION}"
VIAddVersionKey "ProductVersion" "${VERSION}"
VIAddVersionKey "CompanyName" "IBIN Apps"
VIAddVersionKey "LegalCopyright" "Species Cluster (c) K.N. Ganeshaiah. Rebuild 2026."
!define MUI_ICON "app.ico"
!define MUI_UNICON "app.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\SpeciesCluster.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Open Species Cluster now"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
!define UNINST "Software\Microsoft\Windows\CurrentVersion\Uninstall\SpeciesCluster"

Section "Install"
  SetOutPath "$INSTDIR"
  File "SpeciesCluster.exe"
  File "app.ico"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\Species Cluster"
  CreateShortcut "$SMPROGRAMS\Species Cluster\Species Cluster.lnk" "$INSTDIR\SpeciesCluster.exe" "" "$INSTDIR\app.ico"
  CreateShortcut "$SMPROGRAMS\Species Cluster\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
  CreateShortcut "$DESKTOP\Species Cluster.lnk" "$INSTDIR\SpeciesCluster.exe" "" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINST}" "DisplayName" "Species Cluster"
  WriteRegStr HKCU "${UNINST}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "${UNINST}" "Publisher" "IBIN Apps"
  WriteRegStr HKCU "${UNINST}" "DisplayIcon" "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UNINST}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${UNINST}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegDWORD HKCU "${UNINST}" "NoModify" 1
  WriteRegDWORD HKCU "${UNINST}" "NoRepair" 1
SectionEnd

Section "Uninstall"
  Delete "$INSTDIR\SpeciesCluster.exe"
  Delete "$INSTDIR\app.ico"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\Species Cluster\*.lnk"
  RMDir "$SMPROGRAMS\Species Cluster"
  Delete "$DESKTOP\Species Cluster.lnk"
  RMDir /r "$LOCALAPPDATA\SpeciesCluster"
  DeleteRegKey HKCU "${UNINST}"
SectionEnd
