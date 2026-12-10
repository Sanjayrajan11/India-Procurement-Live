# GitHub Support ticket draft: scheduled workflows never trigger (P9)

**Subject:** `schedule` workflows never fire in public repo Sanjayrajan11/India-Procurement-Live (repo id 1488608773)

**Summary:** No workflow run with `event: schedule` has ever been recorded in this repository since it was created (2026-12-08T14:50:54Z), including an isolated minimal diagnostic workflow. Manual runs (`workflow_dispatch`) of an earlier workflow succeeded on ubuntu-latest, so Actions itself runs.

**Repository:** public, not a fork, not archived, not disabled, default branch `main`, owner `Sanjayrajan11` (user id 132475488, created 2023-05-03). Actions enabled; all actions and reusable workflows allowed (owner-verified in Settings). Paid-usage budget is USD 0 (no evidence this blocks free standard-runner minutes for a public repo).

**Workflows (both `state: active`, files on `main`, valid YAML):**
| Workflow | ID | Registered | Cron | Slots elapsed at check |
|---|---|---|---|---|
| IPM Scheduled Refresh (`.github/workflows/ipm-scheduled-refresh.yml`) | 447200122 | 2026-12-09T16:42:00Z | `9,39 * * * *` | ~26 by 05:20Z on 2026-12-10 |
| ZZ Schedule Diagnostic (`.github/workflows/zz-schedule-diagnostic.yml`, commit f9c9f69, no checkout, `permissions: {}`) | 447843382 | 2026-12-10T03:02:39Z | `7,22,37,52 * * * *` | ~8 by 05:20Z |
Earlier workflow "Daily refresh" (deleted) also never fired on its cron, only 4 `workflow_dispatch` runs (ids 48090442765, 48206567834, 48223180716, 48257308210, all success).

**API evidence:** `GET /repos/Sanjayrajan11/India-Procurement-Live/actions/runs?per_page=30` at 2026-12-10T05:20:35Z returned `total_count: 4`, all `workflow_dispatch`. Zero runs for workflows 447200122 and 447843382. Same result at 2026-12-10T02:56Z and 04:17Z. Default-branch pushes continued normally (latest commit 25d4d21).

**Request:** Please check whether scheduled (`schedule`) triggers are suppressed or not registered for this repository or account, and enable them or tell us the reason. No manual runs have been used to stand in for schedule events.
