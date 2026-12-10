# P9 status: GitHub scheduled execution

**Status: PENDING (external blocker). PASS only when the original workflow "IPM Scheduled Refresh" (id 447200122) records `event=schedule` and `conclusion=success`.**

- Community report: https://github.com/orgs/community/discussions/215222 (published 2026-12-10 11:05 IST).
- Support ticket draft: [GITHUB_SUPPORT_TICKET_P9.md](GITHUB_SUPPORT_TICKET_P9.md). Investigation details: [SCHEDULING.md](SCHEDULING.md).
- Repo id 1488608773. Original workflow 447200122 and temporary diagnostic workflow 447843382 are both active with valid cron; neither has any run.
- Live API recheck 2026-12-10T05:32Z: `total_count` 4, all `workflow_dispatch` (old workflow). No `schedule` event for either workflow. No manual run is counted as scheduled.
- Data intact: 47,711 notices, 35,175 awards, 34,673 contracts (`refresh_status.json`, last check 2026-12-10T03:34:50Z). Hourly Windows fallback keeps it refreshed.
- On PASS: record run id and timestamp here, then `git rm .github/workflows/zz-schedule-diagnostic.yml`.
