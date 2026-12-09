# Premium edition: "Procurement Intelligence Command Centre"

`pbip_premium/India_Procurement_Monitor_Premium.pbip` is a dark-themed copy of the verified Import edition.
The original (`pbip/`) and Live (`pbip_live/`) editions are untouched. Same data, same relationships, same
measures; only presentation and one small category dimension were added.

## What is different

| Area | Change |
|---|---|
| Look | Dark navy/graphite backgrounds on all 8 pages (same panel geometry), cyan/teal highlights, amber and red kept for risk. New theme `docs/theme/Command_Centre_Dark.json` |
| Category selector | Sidebar dropdown on the three WB pages, **synced** (changing it on one page applies to the others). Drives KPIs, charts and tables through `dim_category` |
| Dynamic illustration | `dim_category[Hero Scene]` returns an inline SVG data URI chosen by the selected category; caption and notice/award counts update too |
| Static scenes | Data Health, CPPP Overview, Review Queue, Organisation Detail and Method carry a scene baked into the background |
| Text | Data Health background text corrected to the hourly schedule |

## Dynamic image mapping (documented, data-backed)

`dim_category` is a calculated table of the distinct `procurement_category` values found in `wb_notices` and `wb_awards`
(blank becomes "Not specified"). It has a many-to-one relationship to both fact tables.

| Selected value (real, in data) | Scene | Caption |
|---|---|---|
| Works | construction site | Works: civil and construction |
| Goods | warehouse and logistics | Goods: supply and logistics |
| Consultant Services | advisory team | Consultant services: advisory |
| Non-consulting Services | field and facility services | Non-consulting: field services |
| All / several / Not specified | combined ecosystem scene | All categories: combined view |

Only the four categories that exist in the World Bank data are mapped; there are no healthcare, energy or transport
scenes because the dataset has no such category value (sectors exist, but they are free-text lists, so no reliable
mapping was made). Scenes are embedded in the model as SVG data URIs, so nothing depends on local files or links.

## Honest description of the visuals

* The scenes are **original isometric illustrations drawn in code** (`tools/premium/scenes.py`). No image-generation tool
  was available, so they are **not** photorealistic renders and the people are simple stylised figures, not realistic humans.
* Illustrations are decoration. Every scene is labelled "Illustration only, not data" on the page.
* No government emblems, brand marks or real people appear.

## Build

```
python tools/premium/scenes.py assets/premium/scenes       # scene SVGs
python tools/premium/bgdark.py <out> <scenes>              # dark page backgrounds (from the Import backgrounds)
python tools/premium/premium_patch.py <repo root> <repo root>/assets/premium   # creates pbip_premium/
```

`premium_patch.py` refuses to run if `pbip_premium/` exists. Open the PBIP, press **Home > Refresh** once (CPPP data comes from
`cppp_snapshot/` when the local folder is absent), then use the category dropdown.

## Known limitations

* Backgrounds are 1920 x 1080 images; the model embeds ~110 KB of SVG in measures, which makes TMDL files large.
* The Premium edition is Import mode (like the master). For automatic updates use the Live edition.
* Screenshots were captured from a 1456-px-wide screen, so they are about 1170 px wide, not full HD.
* Category selection filters notices and awards. CPPP pages do not use World Bank categories.
