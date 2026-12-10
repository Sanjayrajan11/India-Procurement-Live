# Project 1 acceptance gate (state at commit 5981d7c plus pending push)
Overall: NOT COMPLETE. Items marked FAIL/PENDING are real; none were faked.
| # | Requirement | Status | Evidence / exact dependency |
|---|---|---|---|
| 1 | Five unique photoreal images + switching | **PASS** | md5 all five distinct (hero_goods 3a8cfef0). In Desktop: All, Goods (warehouse photo, 12,398 notices) and Non-consulting (763 notices) seen on the final load; Works and Consultant Services seen on the earlier load with the same embedded data (unchanged since). Synced across pages |
| 2 | P9 scheduled Actions run | **PENDING (external)** | 15:13 IST check: still only runs #1-#4, all `workflow_dispatch`; zero `schedule` runs ~7 h after the hourly cron commit (7a5a286, 02:51Z). Workflow state is `active`, file is on main with `cron: 17 * * * *`, repo is public. Cause not determinable from here; GitHub documents that scheduled runs can be delayed or dropped under load, and there is nothing in the repo to change. Manual runs are not counted | **Fallback scheduler now exists and ran (see docs/SCHEDULING.md); it does not count as P9.**
| 3 | P10 genuine change, local PG ingest, Power BI update | **PASS (user-attested no interaction; see note)** | 2026-12-09 18:04 IST fallback run (data 270 min old): official World Bank API: DS00979 47,711 rows, DS00005 35,175; status `notices added 11, changed 0, removed 0`; latest notice 07 Dec (was 06 Dec). Pushed as 77d9219 12:35:18Z. Local ingest.log `12:36:28 loaded 47711 notices, 35175 award rows` (70 s later). Power BI (single instance, no Refresh click by the assistant since the first refresh at ~15:33 IST) later showed 'Latest notice 07 Dec 2026' and 'Source checked 09 Dec 2026, 18:03 IST' on page 1. The report owner then attested (2026-12-09 18:35 IST) that he did not click Refresh, change slicers or apply filters after ~15:33 IST (the 'Multiple selections' state was set before that). The new rows did not exist anywhere before the 18:05 IST push and were on screen by ~18:15 IST, so only automatic page refresh (PT1M) could have fetched them. Caveat: the no-interaction fact rests on the owner's attestation; the assistant cannot independently log mouse/keyboard activity |
| 4 | APR, DirectQuery, filtering, sync, nav, drill-through, 8 pages | **PASS (APR mechanism observed; data propagation pending)** | 8 pages, DirectQuery filtering, sync, drill-through observed. APR on Premium Live: Performance Analyzer recorded from 14:57:31 on WB Opportunities with no user action for ~2.5 min and showed at least 3 complete visual re-query batches (page navigator, cards, slicers, image, table), consistent with the PT1M setting. A visible value change through APR still needs a real source change (see row 3) |
| 5 | Known errors, overlaps, labels, warnings | **PASS with documented first-open steps** | Duplicate-relationship error fixed (tools/check_model.py, 0 problems x4). Two one-time refreshes on first open are legitimate (calculated dim_category; CPPP imports). The "Some tables have incomplete or no data" banner shows until the CPPP refresh. Visual overlap review: none seen on 8 pages, no formal audit |
| 6 | Performance, memory, accessibility | **PARTIAL (performance+RAM done; keyboard inconclusive; screen reader not done)** | Performance Analyzer on all 8 pages (docs/PERFORMANCE.md); page 1 slowest (~3.0 s per card first load). RAM: Desktop 1.9-2.0 GB; system 81-84%, hit 88% while Brave (1.5 GB) was open. Accessibility: alt text on 101 visuals, report opens, contrast fixed. Keyboard-only: Ctrl+F6/Tab in Desktop moved focus through ribbon and status-bar controls, no visual focus ring observed on report visuals, so the result is INCONCLUSIVE (Desktop authoring view; needs Reading view/Service). Screen reader (Narrator/NVDA) NOT tested |
| 7 | Clean fresh-clone test of Premium + Live | **PASS** | GitHub main downloaded as a zip into a new folder (no cache.abf, no localSettings, no stale files), opened in Desktop on a single instance. Clone-only change: CPPP_DataFolder pointed at a non-existent path so CPPP had to use the GitHub web fallback. First-open banners appeared as documented; after one "Refresh now" and one Home > Refresh: WB pages loaded over DirectQuery (47,700 notices, 34,673 contracts, 35,175 award rows, USD 9,267.6 M, +56 awards on Data Health, reconciliation Match), CPPP Overview loaded from the web fallback (5.76 lakh awards, 6.59% single-bid), identical to the original. Page-by-page review of all 8 pages was done on the original; on the clone pages 1, 4 and 5 were viewed |
| 8 | Docs, diagrams, screenshots, demo video, resumes | **PASS (screenshots + video added)** | Docs, mermaid diagram (docs/ARCHITECTURE.md), 10 premium screenshots (earlier Import edition), resume text exist. Premium Live screenshots (8 pages + 4 categories) and a 61 s demo video were captured by the owner 09 Dec 23:14 IST and added; resume text updated to 47,711 / 35,175 |
| 9 | No test artifacts / credentials / broken refs | **PASS** | scan of fresh clone: no `_anim`, cache.abf, localSettings, credentials |
| 10 | Final commit and integrity | **PENDING** | After the next push |

## P9 investigation (2026-12-09 15:20 IST)
Checked, all fine: workflow file valid and on default branch main; state `active`; repo public, not a fork, not archived/disabled; cron `17 * * * *` (not on the busy :00 mark); no `if:` guard on the trigger. Repo is only ~19 h old and has had 4 manual runs and no scheduled one. No defect found in the repo; the cause is outside what can be changed from here (GitHub schedules are best-effort and are often late on new repos). The only edit made was correcting a stale header comment in the workflow that still said "01:30 UTC every day". P9 remains PENDING until a run with event=schedule succeeds.

### Unattended check #1, 16:43 IST
- P9: still 4 runs, all workflow_dispatch; no schedule run (about 14 h since the first cron, 8.5 h since the last cron change). PENDING.
- P10: no new source change (refresh_status last check 08:03Z, awards 35,175 / notices 47,700). Local task still alive: ingest.log 'no new published run' at 11:06Z. No Power BI observation was possible or claimed. PENDING.

### Unattended check, 17:30 IST
P9: still only 4 manual runs (no schedule run about 9 h after the last cron change). P10: no new source change; local task alive (11:51Z). Both PENDING.

### Unattended check #2, 17:38 IST (final for this session)
P9: 4 runs total, all workflow_dispatch; no schedule run (about 15 h after the first cron, ~9 h after the last cron change). PENDING.
P10: no new source change since 08:03Z (47,700 notices, 35,175 awards). Local ingestion alive (last 'no new published run' 12:06Z). No automatic Power BI propagation was observable. PENDING.
Pushed checkpoint at this time: bdbbf0f. Unpushed: only these status notes.


**P9 corrective action (19:30 IST):** workflow recreated as `ipm-scheduled-refresh.yml` with cron `9,39 * * * *`; old file removed (single workflow). Still PENDING until event=schedule and conclusion=success is seen. See docs/SCHEDULING.md.

**P9 final status (23:07 IST):** PENDING. No `schedule` run on workflow IPM Scheduled Refresh after recreation; documented as an unresolved GitHub scheduling issue. Fallback and P10 unchanged.

**Final P9 check (23:12 IST):** 4 runs, all workflow_dispatch; no `schedule` run after 22:39 and 23:09 IST slots. P9 PENDING, unresolved GitHub scheduling issue.

**Local automation check (23:40 IST):** 15-min loader operational; hourly fallback ran 18:04-22:04 with logged results, 23:04 run started (FETCH_HEAD 23:04:49) but wrote no log line; Task Scheduler LastRunResult unverified. Local file diffs after the accidental Ctrl+S (7 files) are formatting/ordering only (TMDL expression fences, theme list order, diagram node, blank line); DAX and images identical.

**Controlled fallback test (manual, 23:39 IST): PASS.** LastTaskResult 0, official API 47,711 notices / 35,175 awards, 0 added/changed/removed, pushed 23:41:06 IST (commit ea8c7b7). The earlier scheduled 23:04 run was interrupted (0xC000013A, external termination, root cause unconfirmed, no config change). This manual test is not a scheduled execution. Known limitations unchanged: P9 pending; keyboard/screen-reader accessibility not completed.

**Final checks 2026-12-10 00:08 IST**
- Windows fallback scheduled run 00:04:46: completed ("nothing to do", log 00:04:49), data not overwritten, next run 01:04:46. **PASS**: owner-read Task Scheduler values LastRunTime 00:04:47, LastTaskResult 0, NextRunTime 01:04:46. The 23:04 interruption did not recur.
- P9: still PENDING. Live API shows 4 runs, all workflow_dispatch; no schedule run.
- Accessibility (Power BI Desktop, authoring view): keyboard Tab focus, nav buttons, slicer, drill-through and back all PASS; Windows Narrator with mouse hover PASS (human-verified); Narrator with keyboard-only navigation PASS (human-verified); Tab order is not top-to-bottom (noted, not changed). Reading view and Power BI Service accessibility: NOT TESTED / BLOCKED (no Service sign-in). Details: docs/ACCESSIBILITY.md.

## P9 update (2026-12-10 09:50 IST)
Isolated diagnostic schedule workflow also produced no `schedule` run (API 04:17Z, total_count 4, all workflow_dispatch). IPM YAML is valid and active, so the blocker is GitHub-side (repo/account level). **P9: PENDING, external.** Data intact (47,711 / 35,175, fallback commit dd96c7f). Evidence and next actions: docs/SCHEDULING.md.
