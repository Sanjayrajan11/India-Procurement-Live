# PROGRESS — India Procurement Intelligence Monitor

_Last updated: 09 Dec 2026, 10:05 IST_

## Completion: ~94% (evidence-based score 95/100; see SESSION_COMPLETION_REPORT.md)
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
1. Confirm a run with event `schedule` appears in Actions (cron 01:30 UTC = 07:00 IST; GitHub can delay or skip it).
2. Optional: publish a World Bank-only copy to Power BI Service My workspace with a daily schedule (free licence, work/school account).

## Locations
- PBIP (master): `Documents\india-procurement-live\pbip\India_Procurement_Monitor.pbip`
- PBIX: `Documents\India_Procurement_Monitor.pbix` (current). Older versions are in `Documents\pbix_backups\`.
- Repository: https://github.com/Sanjayrajan11/india-procurement-live
- Backups: `Documents\pbix_backups\`
