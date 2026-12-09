# Project 1 acceptance gate (state at commit 5981d7c plus pending push)
Overall: NOT COMPLETE. Items marked FAIL/PENDING are real; none were faked.
| # | Requirement | Status | Evidence / exact dependency |
|---|---|---|---|
| 1 | Five unique photoreal images + switching | **FAIL (4/5)** | md5: hero_googs.png == hero_consulting.png (fbecb8fa...). Unique Goods file must be supplied by the owner as assets/premium/hero/hero_goods.png. Switching verified for All, Works, Consulting, Goods(SVG fallback) in PBI (PREMIUM_TEST_RESULTS L5-L7) |
| 2 | P9 scheduled Actions run | **PENDING (external)** | Runs #1-#4 all workflow_dispatch; no `schedule` run since cron committed. Cron `17 * * * *` is on main; GitHub starts scheduled runs best-effort |
| 3 | P10 genuine change + local PG ingest + auto PBI update | **PARTIAL** | Source +56 awards (55a606f), ingest.log 08:06Z loaded 35,175: PASS. Automatic visual update without refresh on Premium Live not observed: PENDING a future real change |
| 4 | APR, DirectQuery, filtering, sync, nav, drill-through, 8 pages | **PASS except APR on Premium** | DirectQuery/filter/sync/drill/8 pages observed 14:00 IST. APR proven on the Live edition (screenshots 11 and 12, no refresh click) but not re-observed on Premium Live |
| 5 | Known errors, overlaps, labels, warnings | **PASS with documented first-open steps** | Duplicate-relationship error fixed (tools/check_model.py, 0 problems x4). Two one-time refreshes on first open are legitimate (calculated dim_category; CPPP imports). The "Some tables have incomplete or no data" banner shows until the CPPP refresh. Visual overlap review: none seen on 8 pages, no formal audit |
| 6 | Performance, memory, accessibility | **FAIL / PENDING** | Performance NOT measured (docs/PERFORMANCE.md). Accessibility: alt text added to 101 visuals but not yet opened in Desktop; contrast issue on small print; no screen-reader/keyboard test (docs/ACCESSIBILITY.md) |
| 7 | Clean fresh-clone test of Premium + Live | **PARTIAL** | Fresh clone of 5981d7c: 745 files, 0 invalid JSON, 0 model problems, no secrets, no animation files. Opening the clone in Desktop and loading from scratch not done |
| 8 | Docs, diagrams, screenshots, demo video, resumes | **PARTIAL** | Docs, mermaid diagram (docs/ARCHITECTURE.md), 10 premium screenshots (earlier Import edition), resume text exist. No screenshots of Premium Live or the photoreal heroes; **no demo video** |
| 9 | No test artifacts / credentials / broken refs | **PASS** | scan of fresh clone: no `_anim`, cache.abf, localSettings, credentials |
| 10 | Final commit and integrity | **PENDING** | After the next push |
