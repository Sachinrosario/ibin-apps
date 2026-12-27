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

## Decoded screens (2026-12-27, from Survey.exe; positions in pixels)
Objects: MainWin, splash, first, credits, Form2, Form1, visMapTools (+ DataReport1/2 unused for display: income statements are pictures month.jpg / year.jpg).
- splash "Survey" 1016x734, white: Label7 "Agricultural Transition in the Indian Rural-Urban Interface" (72,0,870,128, Monotype Corsiva),
  Image7 logo (0,0,102,99), Image6 Gottingen (656,224), Image2 Kassel (32,240), Image1 map img.jpg (424,216,200,128 stretched),
  Image5 Team (360,528), Image4 Continue (440,528), Image3 Quit (512,528) with icons/*.bmp and over*.bmp hover pictures.
- first "Data Recovery Modules" 549x346, blue texture background: Image4 Data Entry (112,48,260,71), Image1 Data Search through Map (120,128,259,75),
  Image7 Data Analysis (120,208,259,75) -> pop-up menu "Analysis Chart" (Form1 grid) / "Graphical Analysis" (Form2), Image3 Quit (464,296).
  Data Entry opened SURVEY_Entry1.mdb in MS Access (shell OPEN).
- Form1 "Survey" 850x683, back #cdb7b1: MSHFlexGrid1 (8,40,841,640); labels Urban (360,16), Peri urban (528,16), Rural (680,16).
  Grid = hard-coded summary table (Particulars | Total Average x Urban, Peri urban, Rural), 28 rows, values in code order (see strings near 'Number of Farmers').
- Form2 (charts) 1018x606: Frame2 area options Urban / Peri Urban / Rural; Frame2b Pie Chart / Bar Chart; Command1 Monthly Income Statement (month.jpg),
  Command2 Annual Income Statement (year.jpg); options grouped under labels "Farm characteristics,production and irrigation",
  "Household Assets, Amenities and Income", "Perception of urbanization processes"; MSChart1 in Frame1 (304,48,713,545).
  Each option x area runs one SQL (strings) on SURVEY.mdb temp tables (tempani, tempprod, tempcrop, temp) and sections.
- MainWin "Survey Points" 792x633: toolbar (select, pan, zoom in/out, info), View Entire layer, Back, Exit, picMapFrame (0,120,481,385),
  tvwInfo "Selected Places" (616,40,169,441), View Details (640,488).
- credits "Team" 889x460: five researchers (Kassel, UAS) with their institutional addresses, Image3 back (720,376).

## Status (2026-12-27)
Built and published as V1 only (no species names, so no V2). Test: tests/survey-setup.test.js, 35/35 desktop and phone, live. Desktop port 47884. Households in View Details are matched to map areas by a cleaned-up code (upper case, letters and digits only, RURAL→R1), because places.txt and the survey table spell codes differently.
