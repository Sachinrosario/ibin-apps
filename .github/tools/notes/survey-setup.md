# Survey Setup: findings before the rebuild (2026-12-27)

Status: not built yet. Not on IBIN Apps. No source code (the team folder holds only setup.exe of 2015).
Unpack with: python3 .github/tools/inno67.py "<D:\IBIN Softwares Updated V1\Survey Setup V1\Survey_Setup_Setup.exe>" <its manifest> <out>

## Owner's decision on personal data
The databases hold a household socio-economic survey (64 households, 288 members, around Yelahanka, Bangalore North)
with real names, addresses, GPS points, religion and incomes. Owner chose: publish with personal details REMOVED.
- Remove: names (section1.name1, name2, section1details.name1, full.Name1, Address, Interviewer/Supervisor/Data entered by names),
  addresses, all GPS fields (full.GPSN/S/E/W, Maps/places*.txt/.TAB/.xls points), religion (section1.religion), hometown.
- Keep: everything else; households become their codes (e.g. "U1,F-2,V-1" sampling unit codes, or H01..H64).
- Map screen (owner's choice, 2026-12-27): SURVEY AREAS ONLY. One marker per sampling area (urban / peri-urban / rural transect codes such as U1, F-2, V-1), placed at the centre of that area's points; no household points anywhere in the published files (the centres are computed at build time, the raw GPS is not shipped). Clicking an area shows only that area's summary, never a household.

## Program (Survey.exe, VB6, project "Vmaptool.vbp", 753 KB)
Forms: splash, Form1 (results), Form2/MainWin (map, needed MapInfo via OLE "MapInfo.Application"), DataReport1/2 (print reports).
Form1: Option1..Option19, MSChart1 (charts), MSHFlexGrid1, Frame1-3, Label1-10, Image1-7, buttons Urban / Rural / Back / Exit / Credits / Team / Flier.
Each option runs a fixed SQL on SURVEY.mdb (or its temp tables tempprod, tempani, tempcrop, temp) per area: urban (u), peri-urban (p), rural (r),
e.g. "SELECT [water], cntu as [Water source] FROM tempprod;", "SELECT section4.city, Count(section4.city) AS [Proximity to the city] FROM section4 GROUP BY section4.city;".
Also hard-coded figures in the exe (e.g. 5.14, 1.79, 2.09 ...) next to Poultry/Goats/Sheep/Cattle/Milking cows and education levels: read them from the code order.
Databases: SURVEY.mdb (analysis), SURVEY_Entry.mdb and SURVEY_Entry1.mdb (entry copies; Entry1 has table "full" with interview metadata).
Pictures: icons/*.bmp (buttons with hover versions "over*.bmp"), icons/img.JPG, month.JPG, year.JPG.
Next step: read the VB6 form binary (positions after each control name, as done for Ficus Keys) and the per-option SQL order.
