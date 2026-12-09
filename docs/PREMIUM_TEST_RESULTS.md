## Premium edition regression (09 Dec 2026, 12:20-12:45 IST, Power BI Desktop, master data)

| # | Test | Result | Evidence |
|---|---|---|---|
| PR1 | Premium PBIP opens, Refresh succeeds | PASS | Model loads incl. new `dim_category`; all queries refresh |
| PR2 | All 8 pages render, no broken visuals | PASS | `docs/screenshots/premium/p01-p08` |
| PR3 | Key KPIs unchanged vs master | PASS | Notices 47,700; contracts 34,618; award rows 35,119; $9,221.4 M; CPPP 5.76 lakh / ₹5,22,508 Cr / 6.59% / 29.75% / 41.35% / 648; Org Detail 56 / ₹0.95 Cr / 0.00% / 70.97% |
| PR4 | Data reconciliation on Data Health | PASS | 47,700 / 34,618 / $9,221,427,987 loaded = published |
| PR5 | Category selector, Works | PASS | Notices 29,125; contracts 22,408; awards 22,534; $7,040.1 M; open opportunities 4; scene = construction (p09) |
| PR6 | Category selector, Goods | PASS | Notices 12,398; award rows 10,261; scene = warehouse; Suppliers page KPIs change (4,322 suppliers) |
| PR7 | Selector sync across pages | PASS | Works selected on Live Monitor persisted on Suppliers & Market (p10); Opportunities category filter showed Goods after change |
| PR8 | Reset to All | PASS | Counts back to 47,700 / 35,119; combined scene |
| PR9 | Navigation (buttons and tabs) | PASS | All 7 visible pages reached; active page highlighted |
| PR10 | Drill-through + back | PASS | Review Queue > right-click > Organisation Detail (Bankura INDASDIGHALGRAM) > back to Review Queue |
| PR11 | Hidden page behaviour | PASS | Organisation Detail hidden in the page list (icon), reachable only by drill-through |
| PR12 | Original and Live editions open and still work | PASS | Live edition reopened, Data Health reconciled (47,700 / 34,618 / $9,221,427,987, Healthy) |
| PR13 | Ingestion task still running | PASS | `ingest.log` shows 15-minute runs through 12:21 IST |
| PR14 | Image assets portable | PASS | Scenes embedded as SVG data URIs; background PNGs inside the PBIP; no file paths |
| PR15 | Fresh clone of Premium | PENDING | Not run (push pending). Expect the same behaviour as the Import edition (B24); `CPPP_DataFolder` is sanitised before publishing |
| PR16 | Dynamic selection on the Live (DirectQuery) edition | NOT IMPLEMENTED | Premium is built on the Import edition only |
| P9 | First GitHub `schedule` run | PENDING | 13:43 IST check: Actions shows runs #1-#4, all `workflow_dispatch` (manual). Run #4 (08:03Z) succeeded but is NOT a scheduled run, so it does not count |
| P10 | Real World Bank change | PASS (detection + ingestion); dashboard propagation user-reported | Source log (data/refresh_status.json, commit 55a606f, 08:03Z): awards 35,119 -> 35,175 (added 56, changed 0, removed 0), notices 47,700 unchanged, source_as_of 2026-12-09. Local ingest.log: `2026-12-09T08:06:29 loaded 47700 notices, 35175 award rows` (task picked it up ~2 min after the commit). Power BI showed 35,175 (user-reported); whether that was a manual refresh or automatic page refresh was not recorded, so automatic propagation is NOT claimed. The workflow run itself was manual dispatch, but the 56 new rows are genuine World Bank data |

Not tested: performance profiling (Performance Analyzer), screen-reader accessibility, mobile layout, video recording.

## Recovery check, 2026-12-09 13:50 IST (after Power BI hang on Ctrl+S)
- Last verified checkpoint 37b889e unchanged on GitHub; remote has a later bot data commit 55a606f.
- All JSON in pbip, pbip_live, pbip_premium, pbip_premium_live parses (0 bad). No animation test objects in any deliverable folder (`_anim_test/` is separate and not to be pushed).
- pbip_premium restored byte-equal (ignoring line endings) to the committed Power-BI-saved version, except the Hero Scene images (4 photoreal JPEG URIs). No save from the hung session was relied on.
- Image check (md5): Goods and Consulting supplied files are IDENTICAL, so Goods has no unique photo yet (SVG fallback). All, Works, Consulting, Services are unique.

## Defect: ambiguous relationship on Premium Live (found 13:51 IST)
- Power BI error: "ambiguous paths between 'wb_awards' and 'dim_category'".
- Cause: `premium_patch.py` appended the two dim_category relationships again when re-run with MODEL_ONLY=1 (images regenerated), leaving 2 identical wb_notices->dim_category and 2 wb_awards->dim_category rows in pbip_premium_live relationships.tmdl.
- Fix: removed the duplicate pair only (12 relationships remain, one per table pair); patch script is now idempotent; new `tools/check_model.py` flags duplicate active relationships and missing `ref table` entries. All four projects (pbip, pbip_live, pbip_premium, pbip_premium_live) report 0 problems. pbip_premium was restored from the committed version beforehand and never had the duplicates.
- Status of the fix inside Power BI Desktop: NOT YET VERIFIED (awaiting open test).

## Premium Live (DirectQuery + photoreal heroes): opened and exercised in Power BI Desktop, 2026-12-09 ~14:00 IST
Single Power BI instance. Evidence = on-screen observation by the assistant during the session (screenshots reviewed, not all archived). The project was NOT saved from Desktop (unsaved changes discarded) so the files on disk are exactly the validated definitions.
| Test | Result | Notes |
|---|---|---|
| L1 Opens after relationship fix | PASS | Security prompt for mixed sources accepted by the owner; Storage Mode: Mixed; 8 pages |
| L2 Calculated objects | PASS after one "Refresh now" | Calculated dim_category (DATATABLE) must be refreshed once after open |
| L3 CPPP imports | PASS after one Home > Refresh | CPPP overview was blank (tables empty) until the first refresh; then 5.76 lakh awards, 6.59% single-bid, review queue and findings populated |
| L4 KPIs and charts (WB Live Monitor) | PASS | 47,700 notices, 34,673 contracts, 35,175 award rows, USD 9,267.6 M, 8 open |
| L5 Hero image switching | PASS | All, Works, Consultant Services show distinct photoreal images with captions; Goods shows the SVG fallback (no unique Goods photo supplied) |
| L6 DirectQuery category filtering | PASS | Works 29,125 notices / 22,575 awards; Consultant Services 3,993 / 1,859; Goods 12,398 / 10,273 |
| L7 Synced slicer | PASS | Goods selected on page 1 carried to WB Opportunities and WB Suppliers & Market |
| L8 Data Health | PASS | Reconciliation matches 47,700 / 34,673 / USD 9,267,647,312; "56 award rows added" shown |
| L9 Review Queue, drill-through, Org Detail | PASS | Right-click > Drill through > CPPP Organisation Detail opened with the selected organisation |
| L10 CPPP Method | PASS | Renders |
| L11 Automatic page refresh | NOT re-observed in this session | `pageRefresh` PT1M is present in page.json on the 4 WB pages (file check); behaviour was verified in the earlier Live edition test |
| L12 Performance Analyzer / accessibility | NOT done | Skipped to protect RAM after the earlier freeze |
Known issue: first-open requires the two one-time refreshes above (L2, L3); the README must say so.

## Goods image integration (2026-12-09 14:50 IST)
- md5 of the five heroes: all 3a8cfef0 / 4405c2c3 / 886582314 / d5f4b25b / fbecb8fa: pairwise distinct (PASS).
- Goods JPEG derivative (448x299, 21,679-char data URI) spliced into dim_category.tmdl of pbip_premium and pbip_premium_live; check_model 0 problems. Five-category switching in Power BI: PENDING the final session.


## P10 update (2026-12-09 18:35 IST)
Fallback run pushed notices 47,700 -> 47,711 (77d9219, 12:35Z); loaded to PostgreSQL 12:36:28Z; page 1 showed 'Latest notice 07 Dec 2026' by ~18:15 IST. Owner attests no Refresh/slicer/filter interaction after ~15:33 IST. Data did not exist before 18:05 IST, so the update arrived through automatic page refresh. Status: PASS (attestation-based; not independently logged).
