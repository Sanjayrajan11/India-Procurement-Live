# Accessibility audit (Premium Live), 2026-12-09
Method: static check of the report definition plus contrast arithmetic. No screen-reader session was run.
| Check | Result |
|---|---|
| Alt text on data/image visuals | Was 0/101; added generated alt text to all 101 (cards, tables, charts, slicers, navigators, images) by `tools/premium/add_alt_text.py`. Opening in Power BI Desktop to confirm the files load: Report opened normally with all 8 pages after the change (alt text content not inspected visually in the Format pane) |
| Text contrast on card/background | body 14.2:1, muted 6.1:1, cyan 8.6:1, amber 9.3:1 (all >= 4.5:1) |
| Small print | "Illustration only, not data" caption in the page background images was #64748B on #111C36 (about 3.7:1). Changed to #94A3B8 (about 6:1) in tools/premium/bgdark.py and all 8 backgrounds regenerated; only those caption pixels changed (pixel diff checked on 2 pages). Visual confirmation in Desktop: PENDING |
| Colour not the only signal | Health status uses text ("Updated", "Healthy") as well as colour |
| Keyboard / tab order, screen reader | NOT tested |

## Keyboard and screen-reader attempt (2026-12-09 15:45 IST)
- Keyboard: in Power BI Desktop, Ctrl+F6 then Tab moved focus across the ribbon/pane/status-bar controls; no focus ring was seen on report visuals. Inconclusive: Desktop's authoring canvas is not representative of keyboard use of a published or Reading-view report. Not marked as pass.
- Screen reader: not tested (no Narrator/NVDA session).
- Recommended manual check: open the report in Reading view, press Tab and confirm the order page navigator > slicer > KPIs > charts > table; then run Narrator.

## Static tab-order check (2026-12-09, no screen needed)
Every visual on all 8 pages has an explicit `tabOrder` (31, 10, 2, 17, 15, 25, 10, 1 visuals). On the main pages the order starts with the KPI cards; the page navigator is not first, so a keyboard user passes the KPIs before the navigation buttons. Not changed (scope freeze). Still not tested with a real keyboard or screen reader. Resolution: in Power BI Service or a published Reading view press Tab through a page, then run Windows Narrator (Win+Ctrl+Enter).

## Keyboard and screen-reader tests, Power BI Desktop (2026-12-10 00:00-00:10 IST)
Environment: original `pbip_premium_live`, Power BI Desktop authoring view (Reading view and Power BI Service not available; no work account).

| Test | Result | Evidence |
|---|---|---|
| Tab moves focus through visuals with a visible focus outline | PASS (visible outline) | Focus outline seen on the hero image, caption text and category slicer. Tab order is not a clean top-to-bottom sequence (left panel elements come first); not corrected |
| Navigation buttons via keyboard (select button, Ctrl+Enter) | PASS | Opportunities (page 2), Live Monitor (page 1), Review Queue (page 6) |
| Category slicer via keyboard (open, Up, Enter) | PASS | Selected Consultant Services (notices 3,994) then All (47,711) with arrow keys and Enter |
| Drill-through via keyboard (Shift+F10, Down, Right, Enter) | PASS | Review Queue row to Organisation Detail (117 awards, page 7 of 8) |
| Back navigation via keyboard (select Back, Ctrl+Enter) | PASS | Returned to Review Queue (page 6) |
| Screen reader (Windows Narrator), mouse hover | PASS, human-verified | The report owner confirmed on 2026-12-10 that Narrator read the dashboard elements aloud correctly and in detail as the mouse moved across them. The automation session cannot hear Narrator, so this rests on the owner's confirmation |
| Narrator with keyboard-only navigation | PASS, human-verified | The report owner confirmed on 2026-12-10 00:08 IST that, navigating by keyboard in Power BI Desktop with Windows Narrator running, Narrator announced the focused dashboard elements correctly. Rests on the owner's confirmation; the automation session cannot hear Narrator |
| Reading view and Power BI Service accessibility checks | BLOCKED | Not available in Desktop; no Service sign-in |
