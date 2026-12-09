# Accessibility audit (Premium Live), 2026-12-09
Method: static check of the report definition plus contrast arithmetic. No screen-reader session was run.
| Check | Result |
|---|---|
| Alt text on data/image visuals | Was 0/101; added generated alt text to all 101 (cards, tables, charts, slicers, navigators, images) by `tools/premium/add_alt_text.py`. Opening in Power BI Desktop to confirm the files load: PENDING |
| Text contrast on card/background | body 14.2:1, muted 6.1:1, cyan 8.6:1, amber 9.3:1 (all >= 4.5:1) |
| Small print | Footer/source text in page background images uses #64748B on #0B1426 = 3.9:1, below 4.5:1. KNOWN LIMITATION (text is baked into the background image) |
| Colour not the only signal | Health status uses text ("Updated", "Healthy") as well as colour |
| Keyboard / tab order, screen reader | NOT tested |
