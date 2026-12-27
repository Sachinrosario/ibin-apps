# GIS for GKVK: rebuild notes (work in progress, 2026-12-27)
Source code: D:\Final IBIN softwares (Nandita 22.02.22)\GIS for GKVK (Form1, splash, creditNew [VB name "credit"], details, Module1).
Data: db1.mdb (installed copy from the V1 setup): plotsize (397 plots of blocks), Cropmaster (37 crop/subcrop), plotdetails (113 crop records),
botname (469 species of 10 botanical-garden blocks, field lab = block no.).
Screens: splash (Next / Credits / Exit picture buttons with hover pictures) -> Form1 "GIS for GKVK":
- Data Entry & Updation: add / modify crop records per block & plot, with the plot-area limit check (plotsize.Size minus areas already entered).
- Data Retrieval: Crop Search (crop -> subcrop -> table of block, plot, area, yield) or Layout Search (block -> plot -> table of crops).
  MapView button: in the compiled original its MapInfo calls are switched off (writes files only) -> no visible effect.
- GIS button: only exports DataForMap.txt in the compiled original (MapInfo calls switched off) -> hides panels only.
- Thematic Maps: pop-up menu GKVK Boundary / Buildings / Agricultural Plots / Forest and Plantation (click opens BiodiveGKVK.doc) /
  Botanical Garden (10 block labels; click a block -> "Species list of Block No. n" list from botname).
- Reports: pop-up Cropwise Report / Plotwise Report (Crystal Reports croprpt.rpt / plotrpt.rpt) -> rebuild as HTML report windows.
- Help: Readme.doc. Clear / Back / Exit.
Web: data entry is kept in the browser (localStorage), with a way back to the original data.
