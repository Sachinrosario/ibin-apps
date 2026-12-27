## Insert Folder Names – Version 1 – Original (1.0.0)

The IBIN team's small tool **Insert** ("Insert contents") rebuilt from its source code. The team used it to make lists of species folders, for example of picture folders named after species.

**How to use it:**
1. Click the **Select Drive** box and choose a folder on your computer.
2. In **Select Folder**, double-click a folder to open it; double-click a folder higher up to go back. The box on the left shows the files in the open folder.
3. Click **Insert only folder names to notepad** to list the names of the folders inside the open folder, one per line.
4. Or click **Insert folder names with files to notepad** to list every file in each of those folders, as `folder\file    file` (the original's format).

The list is saved as **folderlist.txt**.

Differences from the original, because a web page or app window cannot reach the drives directly:
- The drive box opens your computer's own folder picker in place of a list of drives.
- folderlist.txt goes to your **Downloads** folder (the original wrote it to C:\ or D:\), and paths start at the folder you chose, not at the drive letter.
- On Firefox and Safari the folder is read as an upload: folders with no files in them do not show there. Chrome and Edge show every folder.

### Downloads
| File | For |
|---|---|
| `InsertFolderNames_1.0.0_Setup.exe` | Windows 10/11: installs with Start-menu and desktop shortcuts, no administrator password |
| `InsertFolderNames.exe` | Windows: runs without installing |
| `InsertFolderNames_1.0.0_universal.dmg` | macOS (Intel and Apple silicon) |
| `InsertFolderNames_1.0.0_amd64.deb` | Ubuntu 22.04 or newer |
| `InsertFolderNames_1.0.0_offline.zip` | Any computer, no internet needed: extract, then open `Open Kit.html` |

Proprietary right holder: Dr. K.N. Ganeshaiah · Updated in 2026 by Dr. Sachin A. Rosario
