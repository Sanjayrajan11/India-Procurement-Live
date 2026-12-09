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
| P9 | Scheduled 07:00 IST cron run | PENDING | Not yet started at 07:35 IST (GitHub delays scheduled runs); check the Actions tab for a run with event `schedule` |
| P10 | Change detection with a real source change | PENDING | needs the World Bank to publish new or corrected records; the diff in `ingest.py` compares each run with the previous successful files; so far it has only been exercised with zero changes |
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

## Known limitations

- Fixed: "Power BI refreshed" now comes from Power Query (`DateTime.LocalNow()` in the wb_status query), so it changes only on an actual refresh.
- Notice activity % is blank when a slicer leaves no notices in the comparison window (shown as "--").
- Recent months of awards are incomplete because the World Bank publishes awards with a lag; the insight text says so.
- Not published to Power BI Service (needs licence + sign-in).
