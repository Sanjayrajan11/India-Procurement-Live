# Test results (08–09 Dec 2026)

Screenshots referenced below are in `docs/screenshots/`.

Status key: **PASS** verified with evidence · **PENDING** cannot be tested yet · **NOT DONE** out of scope / needs user.

## Pipeline

| # | Test | Result | Evidence |
|---|---|---|---|
| P1 | Daily workflow runs and publishes 3 files | PASS | `refresh_status.json`: last_check 2026-12-08T15:11:29Z, status success |
| P2 | Pagination complete | PASS | notices 47,700 rows = API count; awards 35,119 rows |
| P3 | Duplicates collapsed | PASS | `duplicates_collapsed: 0` for both files (no exact repeats in source today) |
| P4 | India-only filter | PASS | validation: every row `country_name`/`borrower_country` = India |
| P5 | First run labelled initial load | PASS | `initial_load: true`; report shows *Healthy - initial load* |
| P6 | Repeat run: no duplication, change detection, `initial_load` cleared | PASS | Manual run #2, 09 Dec 07:08 IST, success in 51 s. `initial_load: false`, notices 47,700, awards 35,119, 34,618 distinct contracts, $9,221,427,987.41, added/changed/removed 0/0/0, duplicates 0. Both CSVs byte-identical to run #1 (git diff: only refresh_status.json changed); pandas check: 0 duplicate ids, 0 duplicate contract-supplier pairs, 0 non-India rows |
| P8 | Power BI after repeat run | PASS | Home → Refresh 07:10 IST: Source status *No change*, last good check 09 Dec 07:08 IST, reconciliation 3/3 Match (screenshot 10) |
| B18 | Full Home → Refresh with the four CPPP aggregate tables included | PASS | 09 Dec 07:21 IST, no errors; CPPP KPIs unchanged |
| B19 | HD screenshots | PASS | 1419×802 px canvas captures, 09 Dec |
| B20 | Fresh clone (commit b327119): open PBIP without cache, CPPP folder absent, Home → Refresh | PASS | 09 Dec 07:32 IST. World Bank reconciliation 3/3 Match. CPPP Overview loads from `cppp_snapshot/` with identical KPIs (5.76 lakh, ₹5,22,508 Cr, 6.59%, 29.75%, 41.35%, 648); Review Queue rows match master. Organisation Detail blank as documented |
| B21 | CPPP cyclic-reference root cause | PASS | Parallel table loading; `maxParallelismPerRefresh: 1` → full refresh incl. 274 MB award table succeeds (09 Dec) |
| B22 | Org Detail aggregates exactness | PASS | Script check: 648 orgs, 56,916 awards; counts and single-bid counts identical; max value diff 8e-6 |
| B23 | Org Detail on master after measure change | PASS | Bankura INDASDIGHALGRAM: 56 / ₹0.95 Cr / 0.00% / 70.97%, unchanged |
| B24 | Fresh clone (b4778a2 + auto-date fix), all 8 pages, Org Detail from aggregates | PASS | 09 Dec 10:30 IST: Org Detail 56 / ₹0.95 Cr / 0.00% / 70.97% (= master), Supplier #1/#2, aggregated row (screenshot 13); WB reconciliation 3/3; all pages render |
| B26 | Change-detection logic, offline (`tests/test_change_detection.py`) | PASS | 09 Dec 11:36 IST. Real committed CSVs served to `ingest.main(fetch=…)`; previous files = same real rows with known edits. Got notices added 3 / changed 1 / removed 1, awards added 2 / 0 / 0 = expected; offline FX fell back to stored rate (`stale: true`); `data/` untouched. Proves the diff code, not a real source change |
| B25 | publish.sh hang root cause | FIXED | `tar -xzf` hung after extracting in Git Bash (no index.lock = git add never started); now `gzip -dc \| tar -xf -` |
| L1 | Local loader (cloud PostgreSQL 16 test) | PASS | 47,700 / 35,119 / 34,618 / $9,221,427,987.41; 8 open, 2 within 7 days; 239 projects; repeat → "no new published run" |
| L2 | Setup on owner's PC (PostgreSQL 17) | PASS | "Setup complete"; first load 08:42 IST |
| L3 | Live edition DirectQuery | PASS | Composite model ("Mixed"); Data Health reconciliation 3/3 Match from PostgreSQL; Suppliers median $5,380 |
| L4 | Automatic Page Refresh | PASS | 4 WB pages, `duration 'PT1M'` in page.json |
| L5 | End-to-end automatic update, **no Refresh click** | PASS | GitHub run #3 (09:14:48 IST) → local task load 09:35 → dashboard changed Last good check 07:08→09:14 and local load 08:42→09:35 (screenshots 11, 12) |
| L6 | Recurring local task | PASS | Automatic runs 09:36, 09:51 (log); LastTaskResult 0; next 10:06; battery restrictions off |
| P9 | Scheduled 07:00 IST cron run | PENDING | Cron changed to hourly `17 * * * *` (07:00 IST daily before). No `schedule`-event run yet by 11:36 IST 09 Dec (daily slot 07:00 and hourly slots 08:47, 09:47, 10:47 IST missed; workflow `active` since 08 Dec 20:37 IST; Actions API lists only workflow_dispatch runs #1–#3). Config verified: public repo, default branch `main`, workflow `active`, UTC cron. GitHub documents schedule as best-effort; new repos have lowest priority |
| P10 | Change detection with a real source change | PENDING | needs the World Bank to publish new or corrected records; the diff in `ingest.py` compares each run with the previous successful files; logic verified offline with known edits (B26); a real World Bank change has not occurred yet (latest notice 06 Dec, run #3 = 0/0/0). Source API not reachable from this machine's sandbox, only from GitHub Actions |
| P7 | Failure keeps previous data | PASS (code path) | `ingest.py` writes to temp files and replaces only after both validate; not yet observed live |

## Power BI

| # | Test | Result | Evidence |
|---|---|---|---|
| B1 | Home → Refresh pulls from GitHub over HTTPS | PASS | Full refresh 22:10 IST, no errors; Data Health "Power BI refreshed" updated |
| B2 | Historical CPPP tables do not block or change on refresh | PASS | Before fix: 2 CPPP queries raised "cyclic reference"; after excluding them, full refresh clean |
| B3 | Notices reconcile with pipeline | PASS | Match: 47,700 loaded vs 47,700 published |
| B4 | Distinct contracts reconcile | PASS | Match: 34,618 loaded vs 34,618 published |
| B5 | Award value reconciles | PASS | Match: $9,221,427,987 loaded vs $9,221,427,987 published |
| B6 | KPIs render with full numbers (no "48K") | PASS | screenshots 01–04 |
| B7 | Dynamic insight text readable (no truncation) | PASS | screenshot 01 (Executive intelligence), 04 (What changed) |
| B8 | Opportunity slicer filters KPIs, charts and table together | PASS | screenshot 05: *Closing within 7 days* → 2 rows, KPIs = 2 |
| B9 | Page navigation buttons (Ctrl+click in Desktop) | PASS | all 7 visible pages reached via sidebar |
| B9b | Independent recalculation in pandas from published CSVs | PASS | open 8 / 7-day 2 / 30-day 8; last-30 233 vs 89 (+162%); 12-month 664 contracts $676.4 M; 11,094 suppliers; median $5,380; INR ₹85,335 Cr |
| B10 | Notice / project hyperlinks | PASS (render) | link icons shown in tables; opening the external page not clicked |
| B11 | CPPP drill-through Review Queue → Organisation Detail | PASS | screenshot 07 (names blurred) |
| B14 | CPPP queries individually refreshable | PASS | monthly_trend 22:29:59, supplier_org_pairs 22:30:45 IST |
| B15 | Portable CPPP parameter, all 6 CPPP tables reloaded together | PASS | Apply changes 22:37 IST; KPIs unchanged (5.76 lakh, ₹5,22,508 Cr, 6.59%) |
| B16 | Model opens with CPPP folder missing | PASS | default path absent → CPPP visuals blank, no refresh error |
| B17 | Reproducibility: publish bundle extracted to a new folder, opened without cache, Home → Refresh | PASS | 22:50 IST: 47,700 notices, 34,618 contracts, $9,221.4 M loaded from GitHub; CPPP pages blank as documented |
| B12 | INR equivalent labelled as latest-rate conversion | PASS | "approx. Rs 85,335 Cr at latest rate"; FX card 1 USD = Rs 92.54 (frankfurter, 08 Dec 2026) |
| B13 | Saved as `India_Procurement_Monitor.pbix` and PBIP | PASS | pbix 22:11, PBIP 22:12; backups in `Documents\pbix_backups\` |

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

## Known limitations

- Fixed: "Power BI refreshed" now comes from Power Query (`DateTime.LocalNow()` in the wb_status query), so it changes only on an actual refresh.
- Notice activity % is blank when a slicer leaves no notices in the comparison window (shown as "--").
- Recent months of awards are incomplete because the World Bank publishes awards with a lag; the insight text says so.
- Not published to Power BI Service (needs licence + sign-in).
