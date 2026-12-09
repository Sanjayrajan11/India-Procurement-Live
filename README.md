# India Procurement Intelligence Monitor

**A near-real-time Power BI "command centre" for procurement under World Bank-financed projects in India: what can still be bid for, who wins, how competitive the market is, and whether the data is fresh.**

Personal portfolio project built end to end: API ingestion, validation, PostgreSQL, a DirectQuery semantic model, and an 8-page dark-theme report with a synced category selector. Data is public (World Bank Finances One, CC BY 4.0). No employer or client data.

![Premium Live: Live Monitor](docs/screenshots/premium_live/p01_live_monitor_all.png)

**Demo video (61 s):** [docs/demo/India_Procurement_Premium_Live_Demo.mp4](docs/demo/India_Procurement_Premium_Live_Demo.mp4) (open the file on GitHub to play it).

> All screenshots are real captures of the **Premium Live** project (`pbip_premium_live`, PostgreSQL DirectQuery) in Power BI Desktop on 09 Dec 2026.

## At a glance

| | |
|---|---|
| **Data** | World Bank Finances One: procurement notices (DS00979) and contract awards since FY2020 (DS00005), India only. Plus a historical CPPP competition snapshot (26 Jun 2026) published as privacy-safe aggregates |
| **Scale (09 Dec 2026)** | 47,711 notices, 35,175 award rows, 34,673 contracts, USD 9.27 bn awarded, 5.76 lakh historical CPPP awards |
| **Stack** | Python (standard library), PostgreSQL 17, Power BI Desktop (PBIP/TMDL/PBIR), DAX, Power Query (M), GitHub Actions, Windows Task Scheduler |
| **Report** | 8 pages: 4 live World Bank pages + 4 historical CPPP pages, synced category slicer, drill-through, sidebar navigation |
| **Editions** | Premium Live (DirectQuery, automatic refresh), Premium (Import), Live and Import originals |

## Business problems it addresses

Suppliers, consultants and analysts who follow World Bank-financed projects in India otherwise search notice by notice. This monitor puts four questions on one screen:

- **Opportunities:** which invitations are potentially open, and which close first, with links to the official notices.
- **Competition and suppliers:** who wins contracts, how concentrated each project's awards are (HHI, top-supplier share), how often direct selection is used, and what typical contract sizes are.
- **Category focus:** one selector (Works, Goods, Consultant Services, Non-consulting Services) switches KPIs and charts across pages.
- **Data trust:** three freshness clocks, a change log and a reconciliation panel show whether the numbers are current and complete.

Decision-making benefit: a bid manager can prioritise by deadline and category, and a market analyst can see where awards are concentrated. These are **review signals, not findings**. The project does not detect fraud and makes no claim of savings or business outcomes.

## Architecture

```mermaid
flowchart LR
  WB[World Bank Finances One API] --> ING[src/ingest.py<br/>validate + diff]
  ING -->|Windows Task Scheduler, hourly fallback| GH[(GitHub repo<br/>data/*.csv + refresh_status.json)]
  GA[GitHub Actions<br/>ipm-scheduled-refresh<br/>cron 9,39 * * * *] -.->|pending verification| GH
  GH -->|raw CSV over HTTPS, every 15 min| LOC[local/local_ingest.py<br/>Task Scheduler]
  LOC --> PG[(PostgreSQL 17)]
  PG -->|DirectQuery| PBI[Power BI Premium Live<br/>1-minute automatic page refresh]
  GH -->|Import editions: Home - Refresh| PBI2[Power BI Import editions]
```

Solid arrows are verified; the dashed GitHub Actions schedule is not yet verified (see below). Full diagram: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## How refresh works (and what is verified)

1. **Ingestion** (`src/ingest.py`): pages through the API with retries, checks row counts, India filter, ids and amounts, and replaces both files only if both pass. Each run records rows added, changed and removed. A failed run keeps the previous data and is marked failed.
2. **GitHub Actions** (`.github/workflows/ipm-scheduled-refresh.yml`, cron `9,39 * * * *`, plus manual run). Manual runs succeed (4 of 4). **A genuine `schedule`-triggered run has not yet been observed**, so scheduled GitHub automation is **pending**, not verified. GitHub schedules are best-effort. Tracked in [docs/SCHEDULING.md](docs/SCHEDULING.md).
3. **Windows fallback** (`local/run_fallback_refresh.ps1`, hourly Task Scheduler): if the published data is more than 90 minutes old it runs the same ingestion and pushes to this repo. **Verified** on 09 Dec 2026: it fetched 11 new official notices (47,700 to 47,711) and published them as commit `77d9219`. It does not count as the GitHub schedule.
4. **Local load** (`local/local_ingest.py`, every 15 min): loads the published CSVs into PostgreSQL. Verified: the 11 new notices were in PostgreSQL about 70 seconds after publication.
5. **DirectQuery + automatic page refresh**: the Premium Live report queries PostgreSQL directly with a 1-minute page refresh. Verified on 09 Dec: the report showed "Latest notice 07 Dec 2026" without a Refresh click (owner-attested no interaction; see [acceptance report](docs/ACCEPTANCE_REPORT.md)).

Requirements for automatic updates: a PC that is on, local PostgreSQL, and the two Task Scheduler jobs from `local/`. The Import editions need one click (Home, Refresh).

## Report pages

| Page | Answers |
|---|---|
| Live Monitor | What is the headline picture today? |
| Opportunities | What can still be bid for, and what closes first? |
| Suppliers & Market | Who wins, how concentrated, how often direct selection, what contract sizes? |
| Data Health | Is the data fresh and complete? Reconciliation and change log |
| CPPP Overview, Review Queue, Organisation Detail (drill-through), Method | Historical competition analysis of 5.76 lakh CPPP awards, a 26 Jun 2026 snapshot |

### All eight pages (Premium Live)

| | |
|---|---|
| ![](docs/screenshots/premium_live/p01_live_monitor_all.png)<br>**1. Live Monitor** | ![](docs/screenshots/premium_live/p02_wb_opportunities.png)<br>**2. Opportunities** |
| ![](docs/screenshots/premium_live/p03_wb_suppliers_market.png)<br>**3. Suppliers & Market** | ![](docs/screenshots/premium_live/p04_wb_data_health.png)<br>**4. Data Health** |
| ![](docs/screenshots/premium_live/p05_cppp_overview.png)<br>**5. CPPP Overview** | ![](docs/screenshots/premium_live/p06_cppp_review_queue.png)<br>**6. CPPP Review Queue** |
| ![](docs/screenshots/premium_live/p07_cppp_organisation_detail.png)<br>**7. Organisation Detail (drill-through)** | ![](docs/screenshots/premium_live/p08_cppp_method.png)<br>**8. CPPP Method** |

### Category focus (synced slicer switches KPIs, charts and the scene image)

| | |
|---|---|
| ![](docs/screenshots/premium_live/c1_works.png)<br>**Works** | ![](docs/screenshots/premium_live/c2_goods.png)<br>**Goods** |
| ![](docs/screenshots/premium_live/c3_consulting.png)<br>**Consultant Services** | ![](docs/screenshots/premium_live/c4_nonconsulting.png)<br>**Non-consulting Services** |

Automatic update evidence (Live edition, before and after, no Refresh click): [before](docs/screenshots/11_live_before_auto_update.jpg), [after](docs/screenshots/12_live_after_auto_update_no_refresh_click.jpg).

## Data sources

- **World Bank Finances One**, procurement notices DS00979/RS00909 and contract awards DS00005/RS00005, CC BY 4.0. Transformations: India filter, ISO dates, flattened line breaks, collapsed exact repeats.
- **CPPP** (Central Public Procurement Portal) snapshot of 26 Jun 2026, published only as name-free aggregates in `cppp_snapshot/` (k>=5 suppression; supplier names, item text and record rows withheld). See [CPPP restore](docs/CPPP_RESTORE.md).
- **INR equivalent** uses the latest ECB rate via frankfurter.app; it is not a historical rupee amount.

## Installation

Import edition (works on any PC, no credentials):
1. Install Power BI Desktop (free), open `pbip_premium/` or `pbip/` project, click **Home, Refresh**.

Premium Live edition (automatic updates):
1. Install PostgreSQL 17. Run `local/setup_local.ps1` (schema, loader, 15-minute Task Scheduler job).
2. Optionally run `local/register_fallback_task.ps1` for the hourly fallback publisher.
3. Open `pbip_premium_live/*.pbip`. On first open: click **Refresh now** for the calculated objects, then **Home, Refresh** once to load the CPPP imports. Details: [docs/PREMIUM_EDITION.md](docs/PREMIUM_EDITION.md).
4. Pipeline only: `python src/ingest.py` (standard library, writes `data/`).

## Methodology notes

- **Opportunity** = Invitation for Bids, Expression of Interest or Prequalification with a deadline on or after today. The source has no status field, so the report says "potentially open".
- **Joint ventures** create several supplier rows per contract, so contracts use `DISTINCTCOUNT(wb_contract_number)`.
- **Concentration** (HHI, top-supplier share) is computed only for projects with 20+ contracts. Prompts for review, not evidence of wrongdoing.
- Hero images per category are illustrative, generated externally, and carry no data.

## Validation status

| Area | Status |
|---|---|
| Five unique category images, synced category switching | Passed |
| 8 pages, navigation, drill-through, DirectQuery, automatic page refresh | Passed |
| Fresh-clone test (clone opens, data loads, pages verified) | Passed (pages 1, 4, 5 viewed on the clone) |
| Totals reconcile with pipeline counts (notices, contracts, value) | Passed |
| Real data change reaches visuals with no manual refresh | Passed (owner-attested no interaction) |
| Windows fallback publishes official data automatically | Passed |
| Performance (Performance Analyzer on 8 pages) and RAM | Measured; page 1 slowest (~3 s per card on first load). [docs/PERFORMANCE.md](docs/PERFORMANCE.md) |
| Accessibility: alt text on 101 visuals, contrast, tab order | Done. Keyboard-only and screen-reader walkthroughs **not completed** (need Power BI Service or Reading view). [docs/ACCESSIBILITY.md](docs/ACCESSIBILITY.md) |
| GitHub `schedule` run (P9) | **Pending**: no scheduled run observed yet |
| Premium Live screenshots (8 pages + 4 categories + All) and 61 s demo video | Captured and included in this repository |

Details: [Acceptance report](docs/ACCEPTANCE_REPORT.md) · [Premium test results](docs/PREMIUM_TEST_RESULTS.md) · [Test results](docs/TEST_RESULTS.md).

## Limitations

- Automatic updates depend on the local PostgreSQL setup and a running PC; GitHub's schedule is unverified.
- Awards are published with a lag, so recent months are understated.
- Scope is World Bank-financed procurement in India, not all Indian public procurement. CPPP pages are a historical snapshot.
- Premium Live's first open needs two manual refresh steps because of the composite model.

## Repository layout

| Path | Contents |
|---|---|
| `src/ingest.py` | extraction, validation, diff, status file |
| `.github/workflows/ipm-scheduled-refresh.yml` | scheduled and manual ingestion workflow |
| `data/` | published CSVs and `refresh_status.json` |
| `local/` | PostgreSQL schema, loader, fallback publisher, Task Scheduler scripts |
| `pbip_premium_live/`, `pbip_premium/`, `pbip_live/`, `pbip/` | Power BI projects (TMDL + PBIR) |
| `cppp_snapshot/` | name-free CPPP aggregates |
| `assets/premium/` | category hero images and page backgrounds |
| `tools/`, `tests/` | generators, model check, offline change-detection test |
| `docs/` | [BRD](docs/BRD.md) · [Business value](docs/BUSINESS_VALUE.md) · [Data dictionary](docs/DATA_DICTIONARY.md) · [DAX catalogue](docs/DAX_CATALOGUE.md) · [Architecture](docs/ARCHITECTURE.md) · [Scheduling](docs/SCHEDULING.md) · [Interview walkthrough](docs/INTERVIEW_WALKTHROUGH.md) · [Resume text](docs/RESUME_DESCRIPTIONS.md) |

Data © World Bank, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
