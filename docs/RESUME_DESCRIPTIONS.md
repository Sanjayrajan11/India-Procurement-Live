# Resume-ready project descriptions

Personal portfolio project (not client or employer work). All numbers below are measured from the
project's own data and tests; none are business outcomes.

## Business Analyst version
**India Procurement Intelligence Monitor** | Power BI, Python, PostgreSQL, GitHub Actions
- Built a procurement intelligence dashboard on public World Bank data (47,711 notices, 35,175 award rows for India) and a 5.76-lakh-award CPPP competition snapshot, written up with a BRD, data dictionary and business-value notes.
- Defined explainable review signals (single-bid share, exactly-3-bid share, supplier concentration, repeat bidder groups) and ranked 648 organisations for review, framed as signals, not findings.
- Documented requirements, assumptions, limitations and test evidence (35+ logged test cases) so a reviewer can verify every figure.

## Data Analyst version
**India Procurement Intelligence Monitor** | Power BI (DAX, Power Query), Python, PostgreSQL
- Automated ingestion from the World Bank Finances One API with validation, change detection (added/changed/removed rows) and an offline unit test; reconciled Power BI totals with the pipeline's own counts (3/3 match: 47,711 notices, 34,673 contracts, USD 9.27 bn).
- Wrote 110+ DAX measures (competition rates, concentration, Wilson lower bounds, freshness status) and published privacy-safe CPPP aggregates (k >= 5, suppliers as rank codes) after a re-identification review.
- Verified reproducibility: a fresh clone of the repository refreshes all 8 report pages with no local data.

## Business Intelligence Analyst version
**India Procurement Intelligence Monitor** | Power BI (PBIP/TMDL), PostgreSQL DirectQuery, GitHub Actions
- Built an 8-page Power BI report in source-controlled PBIP format with three editions: portable Import, Live (PostgreSQL DirectQuery with 1-minute automatic page refresh fed by a 15-minute Windows Task Scheduler loader) and a dark "command centre" Premium edition.
- Implemented a category selector that is synced across pages and drives KPIs, charts and a DAX-selected SVG illustration through a category dimension related to both fact tables.
- Showed the live chain working end to end: the dashboard updated without a manual refresh (before/after screenshots), and an hourly Windows Task Scheduler fallback verified publishing 11 new official World Bank notices that reached the live report without a manual refresh. (GitHub Actions scheduling is configured but its first scheduled run is not yet verified.)

## One-line summary
Built an automated India procurement intelligence platform in Power BI (World Bank API to GitHub Actions to PostgreSQL DirectQuery) with explainable competition signals, privacy-safe aggregates and documented, reproducible validation.
