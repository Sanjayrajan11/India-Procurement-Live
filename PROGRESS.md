# PROGRESS — India Procurement Intelligence Monitor

_Last updated: 09 Dec 2026, 10:40 IST_

## Completion: ~96% (evidence-based score 96/100). Remaining 4 points depend on GitHub's scheduler and a real World Bank data change
All mandatory build, deployment and validation items are done and verified. Still open:
- The first **scheduled** (cron) run has not yet been observed. Two manual runs succeeded.
- Change detection has only been seen with zero changes (the source did not change).
- Power BI refresh stays manual. Automatic refresh needs the Power BI Service and the owner's sign-in.

## Done and verified
- GitHub deployment: commit `2e947bf` (PBIP, docs, screenshots, tools). `data/` and `.github/` untouched.
- Fresh-clone PBIP is identical in content to the bundle that passed the clean-open + Home → Refresh test.
- Run #2 (manual, 09 Dec 07:08 IST, 51 s, success). Data commit `3b3cd7a`.
  - `initial_load: false`
  - notices 47,700; awards 35,119; 34,618 contracts; $9,221,427,987.41
  - duplicates 0; changes 0/0/0
  - CSVs byte-identical to run #1
- Power BI after run #2: Source status *No change*; reconciliation 3/3 Match.
- CPPP historical pages keep their data in the working copy. Fresh-install restore steps: `docs/CPPP_RESTORE.md`.
- Earlier work (8 Dec) is listed in `docs/TEST_RESULTS.md`, B1–B17 and P1–P8.

- 09 Dec: HD screenshots; PBIX files organised; CPPP aggregates published in `cppp_snapshot/`; fresh-clone test passed (commit b327119); every free option for automatic refresh evaluated, none adopted.

- 09 Dec (2): Live edition built and verified end-to-end. Local PostgreSQL + 15-min Windows task + DirectQuery + 1-min page refresh; dashboard updated with no click. Org Detail privacy-safe aggregates; CPPP parallel-load fix; HD screenshots 09/10; hourly cron.

## Pending / next task
1. Confirm a run with event `schedule` appears in Actions (cron `17 * * * *` hourly; GitHub can delay or skip it).
2. Optional: publish a World Bank-only copy to Power BI Service My workspace with a daily schedule (free licence, work/school account).

## Locations
- PBIP (master): `Documents\india-procurement-live\pbip\India_Procurement_Monitor.pbip`
- PBIX: `Documents\India_Procurement_Monitor.pbix` (current). Older versions are in `Documents\pbix_backups\`.
- Repository: https://github.com/Sanjayrajan11/india-procurement-live
- Backups: `Documents\pbix_backups\`

## SAFE CHECKPOINT — 09 Dec 2026, 10:38 IST

**Master PBIX:** `Documents\India_Procurement_Monitor.pbix` re-saved 10:35 IST (106.7 MB) from master PBIP (Org Detail aggregates + autodate fix). Backup of the earlier version: `pbix_backups\India_Procurement_Monitor_0723_before_orgdetail.pbix`.

**Latest GitHub commit (remote main):** `b4778a2` — Live edition: PostgreSQL DirectQuery + auto page refresh, Org Detail aggregates, docs.

**Completed & verified**
- Live edition: PostgreSQL 17 DirectQuery + 1-min Automatic Page Refresh; dashboard updated without a click (screenshots 11/12).
- Local Task Scheduler ingestion every 15 min (LastTaskResult 0; idempotent re-runs, 0 duplicates).
- Org Detail portable via privacy-safe aggregates (k>=5, supplier rank codes).
- Fresh-clone 8-page regression PASS after autodate fix (screenshot 13); reconciliation 3/3.
- workflow_dispatch runs #1-#3 succeeded.

**Pending (not yet pushed)** — `_repo` has uncommitted: autodate fix (pbip + pbip_live), tools/autodate_fix.py, screenshot 13, TEST_RESULTS B24/B25, README, PROGRESS, SESSION report.
  → Resume step 1: user types `bash Documents/india-procurement-live/push_now.sh` (do not paste), returns DONE line; verify on GitHub.

**Pending tests (external, not repeatable on demand)**
- P9: first GitHub `schedule`-event run (cron `17 * * * *`) — none observed yet. Manual runs do NOT count.
- P10: real World Bank source change (non-zero added/changed/removed) with dashboard before/after.

**Blockers:** GitHub schedule runs are best-effort (new repo, low priority); WB data unchanged since 06 Dec. Git Bash paste glitch → commands must be typed.

**Score:** 96/100 (evidence-based), ~96% complete. Remaining 4 points depend on P9 + P10.
**Remaining time estimate:** ~20-30 min active work after resume (push + verify + reopen Live demo + final report); P9/P10 depend on external events.

## Resume 09 Dec 11:36 IST
- GitHub main = 462a687 (user pushed checkpoint). Added B26 offline change-detection test (PASS), schedule docs corrected. Awaiting push_now.sh for these.
- P9 (schedule run) and P10 (real WB change) still external; not polled repeatedly.

## Premium edition 09 Dec 12:00-12:50 IST
- Backup `pbix_backups/premium_start_20261209_1159` (PBIX verified identical, pbip, pbip_live, commit f6b3a8b).
- Built `pbip_premium/` (dark theme, 8 pages, synced category selector, SVG scenes by category) and tested in Power BI Desktop: PR1-PR14 PASS, PR15 (fresh clone of Premium) pending, PR16 not implemented. See docs/PREMIUM_TEST_RESULTS.md.
- Not done: photoreal 3D / realistic people (no image generator), HD (1920 px) screenshots, performance profiling, demo video.
- P9, P10 still pending (checked 12:31 IST).
