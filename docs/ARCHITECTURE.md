# Architecture (Premium + Live edition)

```mermaid
flowchart LR
  WB[World Bank Finances One API] -->|hourly cron, best-effort| GA[GitHub Actions: src/ingest.py]
  GA -->|validated CSV + refresh_status.json| REPO[(GitHub repo /data)]
  REPO -->|HTTPS poll every 15 min| TS[Windows Task Scheduler: local/local_ingest.py]
  TS -->|upsert + reconciliation| PG[(PostgreSQL 17: ipm)]
  PG -->|DirectQuery views| PBI[Power BI Premium Live model]
  CPPP[cppp_snapshot CSVs: historical, Jun 2026] -->|Import| PBI
  PBI -->|Automatic page refresh PT1M| DASH[8-page dashboard]
  DIM[dim_category DATATABLE] -->|synced slicer + hero image measure| DASH
```
- WB pages (4) are DirectQuery with 1-minute automatic page refresh; CPPP pages (4) are an imported historical snapshot and never change without a re-run of the CPPP pipeline.
- Category selector: `dim_category` (static DATATABLE in Live, calculated DISTINCT in Import) filters `wb_notices` and `wb_awards`; slicer is synced across the 3 WB pages; `Hero Scene` returns a data-URI image per category.
- Credentials: PostgreSQL password is entered by the user and stored DPAPI-encrypted locally; no secret is in the repo (scan on a fresh clone of 5981d7c: none found).
