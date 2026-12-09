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
| P9 | First GitHub `schedule` run | PENDING | 12:31 IST check: Actions list still shows only workflow_dispatch #1-#3 |
| P10 | Real World Bank change | PENDING | Latest run 03:44 UTC: 0/0/0 added/changed/removed; latest notice 06 Dec |

Not tested: performance profiling (Performance Analyzer), screen-reader accessibility, mobile layout, video recording.
