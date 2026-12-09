# Live edition: automatic Power BI Desktop updates without a paid or organisational account

```
World Bank Finances One API
        │  GitHub Actions, hourly cron "17 * * * *" (+ manual runs)
        ▼
GitHub data/ (CSV + refresh_status.json)          ← validated, de-duplicated, change-logged
        │  Windows Task Scheduler "IPM Local Ingestion", every 15 min (local/run_ingest.ps1 → local_ingest.py)
        ▼
PostgreSQL 17 on this PC (database ipm: notices, awards, status, ingestion_log; views v_notices, v_awards, v_projects, v_status)
        │  Power BI DirectQuery (pbip_live/India_Procurement_Monitor_Live.pbip)
        ▼
Report pages with Automatic Page Refresh = 1 minute → visuals re-query the database on their own
```

## Why this design
- Power BI Desktop cannot schedule an *import* refresh. Automatic Page Refresh can re-query the source on a fixed interval, but only for DirectQuery sources, and DirectQuery needs a database (CSV and Web sources are import-only).
- PostgreSQL is free and open source, runs locally, and has a built-in Power BI connector that supports DirectQuery. No Service account, gateway or licence is needed.
- The original import edition (`pbip/`, `India_Procurement_Monitor.pbix`) is unchanged and still works on any PC with one Home → Refresh.

## Components
| File | Role |
|---|---|
| `local/schema.sql` | Tables and views. The report's former calculated columns now live in the views (deadline days, opportunity status, contract value bands, project list) |
| `local/local_ingest.py` | Loads a newly published GitHub run in one transaction, checks row counts against `refresh_status.json`, and logs every check in `ingestion_log` ("no new published run" when nothing changed) |
| `local/run_ingest.ps1` | Reads the DPAPI-encrypted database password for the current Windows user and runs the loader |
| `local/setup_local.ps1` | One-time setup: role, database, schema, encrypted credential, `psycopg`, scheduled task, first load |
| `tools/live_patch.py` | Builds the Live edition from the master PBIP: DirectQuery partitions on the views, calculated columns moved to source columns, auto date/time relationships removed (not allowed in DirectQuery) |

## Live-edition differences
- World Bank tables are DirectQuery; the CPPP snapshot and calendar stay Import, so this is a composite model ("Storage mode: Mixed").
- **"Power BI refreshed" on Data Health** shows when the local database last loaded a run (IST).
- Two measures were rewritten so that PostgreSQL can evaluate them in DirectQuery ("fold"): `INT(boolean)` became a `COUNTROWS` filter.
- Days remaining are computed by the database at query time (`current_date`), so they move on by themselves at midnight.

## Limits
- Works while the PC is on and you are logged in (the task runs at user level). If the PC is off, the next run after logon catches up (`StartWhenAvailable`).
- Delay from World Bank to screen: up to the GitHub schedule + 15 min (local task) + 1 min (page refresh).
