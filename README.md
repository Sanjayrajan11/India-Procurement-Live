# India Procurement Intelligence Monitor

**A daily-updated Power BI monitor of procurement under World Bank-financed projects in India.**
A GitHub Action pulls the official World Bank data every morning, validates it and publishes it here.
Power BI reads the published files over HTTPS, so one refresh shows the latest data.

![Live monitor](docs/screenshots/01_wb_live_monitor.jpg)

| | |
|---|---|
| **Data** | World Bank Finances One: procurement notices (DS00979) and contract awards since FY2020 (DS00005), India only |
| **Scale** | 47,700 notices · 35,119 award rows · 34,618 contracts · USD 9.22 bn awarded (status of 08 Dec 2026) |
| **Stack** | Python (standard library) · GitHub Actions · Power Query (M) · DAX · Power BI (PBIP / TMDL) |
| **Refresh** | GitHub Actions (hourly cron + manual) → **Live edition**: local PostgreSQL loaded every 15 min by Windows Task Scheduler → Power BI DirectQuery with 1-minute Automatic Page Refresh. **The dashboard updates with no click** (verified 09 Dec). Import edition: one-click Home → Refresh. See [Live architecture](docs/LIVE_ARCHITECTURE.md) |

## Premium edition

A dark "command centre" version with a category selector (synced across pages) that switches KPIs, charts and a scene illustration: [`pbip_premium/`](pbip_premium/), described in [docs/PREMIUM_EDITION.md](docs/PREMIUM_EDITION.md). Tested in Power BI Desktop ([results](docs/PREMIUM_TEST_RESULTS.md)). Illustrations are original code-drawn art, not photoreal renders.

| Live Monitor, all categories | Works selected |
|---|---|
| ![](docs/screenshots/premium/p01_wb_live_monitor_all.jpg) | ![](docs/screenshots/premium/p09_dynamic_works_live_monitor.jpg) |

## Two editions

| Edition | File | Data path | Updates |
|---|---|---|---|
| **Live** | `pbip_live/India_Procurement_Monitor_Live.pbip` | GitHub → local PostgreSQL (`local/`) → DirectQuery | Automatically. Page refresh every minute; local load every 15 min |
| Import (portable) | `pbip/India_Procurement_Monitor.pbip` | GitHub raw files over HTTPS | Home → Refresh. Runs on any PC with no setup |

![Automatic update, no Refresh click](docs/screenshots/12_live_after_auto_update_no_refresh_click.jpg)

## Business problem

Suppliers, consultants and analysts who follow World Bank-financed projects in India search notice by notice.
There was no single view of **what is still open, what closes this week, who wins contracts, and whether the data is current**.

## Solution

1. **Pipeline** (`src/ingest.py`, `.github/workflows/ipm-scheduled-refresh.yml`): downloads every India notice and award page by page, with retries.
   It checks row counts against the API, the India filter, ids and amounts. Both files are replaced only if both pass.
   Every run records what was added, corrected and removed. A failed run keeps the previous data and is marked failed.
2. **Semantic model** (`pbip/`): star-style model with a calendar table and a project dimension, plus 112 documented DAX measures ([catalogue](docs/DAX_CATALOGUE.md)).
3. **Report**: four live pages plus the earlier CPPP competition review, kept as a **historical snapshot (26 Jun 2026)**.

## Dashboard pages

| Page | Answers | Screenshot |
|---|---|---|
| Live Monitor | What is the headline picture today? | [01](docs/screenshots/01_wb_live_monitor.jpg) |
| Opportunities | What can still be bid for, and what closes first? (slicers, links to official notices) | [02](docs/screenshots/02_wb_opportunities.jpg) |
| Suppliers & Market | Who wins, how concentrated (HHI), how often direct selection, what contract sizes? | [03](docs/screenshots/03_wb_suppliers_market.jpg) |
| Data Health | Is the data fresh and complete? Three clocks, change log, reconciliation | [04](docs/screenshots/04_wb_data_health.jpg) |
| CPPP Overview / Review Queue / Organisation Detail ([fresh clone](docs/screenshots/13_org_detail_fresh_clone_aggregates.jpg)) / Method | Historical competition analysis of 5.76 lakh CPPP awards (drill-through) | [05](docs/screenshots/05_cppp_overview_historical.jpg) · [06](docs/screenshots/06_cppp_review_queue_historical.jpg) · [07](docs/screenshots/07_cppp_organisation_detail_drillthrough.jpg) · [08](docs/screenshots/08_cppp_method_historical.jpg) |

<p>
<img src="docs/screenshots/02_wb_opportunities.jpg" width="49%"> <img src="docs/screenshots/03_wb_suppliers_market.jpg" width="49%">
<img src="docs/screenshots/04_wb_data_health.jpg" width="49%"> <img src="docs/screenshots/05_cppp_overview_historical.jpg" width="49%">
</p>

## Verified results (08 Dec 2026)

- Power BI totals reconcile with the pipeline: **notices 47,700 = 47,700; contracts 34,618 = 34,618; value $9,221,427,987 = $9,221,427,987**.
- KPIs and insight text were rechecked independently in pandas against the published CSVs. These all matched:
  - 8 potentially open invitations, 2 closing within 7 days, next deadline 11 Dec 2026
  - 233 notices in the last 30 days vs 89 before (+162%)
  - 664 contracts / $676.4 M signed in the last 12 months
  - 11,094 suppliers; median contract $5,380
  - INR equivalent ≈ ₹85,335 Cr at 92.54
- **Repeat ingestion (09 Dec, run #2):** `initial_load: false`, row counts unchanged, 0 duplicates, 0 added/corrected/removed, data files byte-identical; the report shows *No change* with 3/3 reconciliation ([screenshot](docs/screenshots/10_data_health_after_repeat_run.jpg)).
- Full **Home → Refresh** from GitHub completes without errors. Slicers, navigation and drill-through were tested ([test results](docs/TEST_RESULTS.md)).

## Methodology notes

- **Opportunity** = Invitation for Bids, Request for Expression of Interest or Invitation for Prequalification with a deadline on or after today. The source has no status field, so the report says *potentially open*.
- **Joint ventures**: one contract can have several supplier rows, so contracts are counted with `DISTINCTCOUNT(wb_contract_number)`.
- **Money**: amounts are USD as published. INR is an *equivalent at the latest available exchange rate* (ECB via frankfurter.app). It is not the historical rupee amount.
- **Concentration**: HHI and top-supplier share are computed only for projects with 20+ contracts. They are review prompts, not findings of wrongdoing.

## Limitations

- Automatic updates need the Live edition's local setup (PostgreSQL + one setup script) and a PC that is on. The Import edition still needs one click.
- GitHub's `schedule` trigger is best-effort and lowest priority for new repositories. Manual and automated runs succeed; the first cron run is still awaited (see TEST_RESULTS P9).
- Awards are published with a lag, so recent months are understated.
- Scope is World Bank-financed procurement in India, not all Indian public procurement.
- CPPP pages load on a fresh clone from privacy-safe aggregates in `cppp_snapshot/`:
  - Organisation Detail shows exact counts, values, single-bid share and bid groups.
  - Supplier names, item descriptions and record-level rows are withheld (k≥5 suppression).
  - See [CPPP restore](docs/CPPP_RESTORE.md).

## Run it yourself

```
python src/ingest.py                 # writes data/ ; standard library only
```

1. Install Power BI Desktop (free). Open `pbip/India_Procurement_Monitor.pbip` and click **Home → Refresh**. The World Bank pages load from this repo; no credentials are needed.
2. *(Optional)* Set **Transform data → Edit parameters → CPPP_DataFolder** to your rebuilt CPPP data folder.

## Repository layout

| Path | Contents |
|---|---|
| `src/ingest.py` | extraction, validation, diff, status file |
| `.github/workflows/ipm-scheduled-refresh.yml` | schedule every 30 min (`9,39 * * * *`, best-effort) and manual run |
| `data/` | published CSVs and `refresh_status.json` (written by the Action) |
| `pbip/` | Power BI project (TMDL model and PBIR report) |
| `powerbi/` | stand-alone Power Query and DAX sources |
| `cppp_snapshot/` | name-free CPPP aggregates (26 Jun 2026 snapshot) for the historical pages |
| `local/` | Live edition: PostgreSQL schema/views, 15-minute loader, setup and task scripts |
| `pbip_live/` | Live edition (DirectQuery + Automatic Page Refresh) |
| `tools/` | scripts that generated the report pages and documentation |
| `pbip_premium/` | Premium dark edition (Import, category selector, SVG scenes) |
| `tests/` | offline test of the change-detection logic (`python tests/test_change_detection.py`, no network) |
| `docs/` | [BRD](docs/BRD.md) · [Business value](docs/BUSINESS_VALUE.md) · [Data dictionary](docs/DATA_DICTIONARY.md) · [DAX catalogue](docs/DAX_CATALOGUE.md) · [Refresh architecture](docs/REFRESH_ARCHITECTURE.md) · [Test results](docs/TEST_RESULTS.md) · [Interview walkthrough](docs/INTERVIEW_WALKTHROUGH.md) · [Live architecture](docs/LIVE_ARCHITECTURE.md) · [CPPP restore](docs/CPPP_RESTORE.md) |

Data © World Bank, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Transformations: India filter, ISO dates, flattened line breaks and collapsed exact repeats.

## Premium editions (dark "command centre" look)
- `pbip_premium/` (Import) and `pbip_premium_live/` (PostgreSQL DirectQuery + automatic page refresh) add a category selector (synced across the 3 WB pages) with a hero image per procurement category. Originals `pbip/` and `pbip_live/` are unchanged.
- Hero images: 4 photoreal stills (All, Works, Consultant Services, Non-consulting Services) generated externally by the author; Goods currently uses a code-drawn SVG scene until a distinct `assets/premium/hero/hero_goods.png` exists. Illustrative only, not data.
- First open of the Live edition needs one "Refresh now" (calculated category table) and one Home > Refresh (CPPP imports).
- Details, honest limitations and test evidence: `docs/PREMIUM_EDITION.md`, `docs/PREMIUM_TEST_RESULTS.md`. Static model check: `python tools/check_model.py pbip_premium_live`.
- Pending external checks: P9 (first genuine scheduled Actions run) and automatic dashboard propagation of a real data change.
- Scheduling: if the GitHub cron does not fire, `local/register_fallback_task.ps1` adds an hourly local fallback (see `docs/SCHEDULING.md`). P9 (a genuine scheduled GitHub run) is tracked separately and is still pending.
