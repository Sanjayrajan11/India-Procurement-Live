# India Procurement Monitor — World Bank-financed procurement in India (daily)

A pipeline that refreshes itself every day, plus a Power BI report built on it. Every day, a GitHub Action pulls the
official World Bank procurement records for India, checks them and publishes three files.
The Power BI report reads those files over HTTPS, so **Home → Refresh** loads the latest data
even if the PC was off when the data changed.

**Scope:** procurement under **World Bank-financed projects in India** only. It is not all
Indian government procurement. The historical CPPP competition analysis (snapshot dated
26 June 2026) is a separate section of the report:
[procurement-competition-review](https://github.com/Sanjayrajan11/procurement-competition-review).

## Data

| File | Rows | Key | Source |
|---|---|---|---|
| `data/india_procurement_notices.csv` | one per notice | `id` | [DS00979 Procurement Notices](https://financesone.worldbank.org/api-explorer?id=DS00979), filter `country_name = 'India'` |
| `data/india_contract_awards.csv` | one per contract × supplier | `wb_contract_number` + `supplier_id` | [DS00005 Contract Awards in IPF since FY2020](https://financesone.worldbank.org/api-explorer?id=DS00005), filter `borrower_country = 'India'` |
| `data/refresh_status.json` | one | — | run log: last check, last success, latest dates, changes, USD/INR rate |

- **Amounts:** `supplier_contract_amount_usd` is in **US dollars**, as published. The report
  also shows **approximate INR** using the USD/INR reference rate stored with each run
  (ECB via frankfurter.app). Both are labelled.
- **Joint ventures:** one contract can have several supplier rows. Contract counts use
  `DISTINCTCOUNT(wb_contract_number)`, so a joint venture is not counted twice.
- **Blank fields** mean the World Bank did not publish a value. They are left blank.
- **Supplier country** is the supplier's nationality. It does not decide whether a contract
  is in India. Only `borrower_country` decides that.

Data © World Bank, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Transformations: India filter, dates converted to ISO format, line breaks in text flattened,
exact repeats of the same id collapsed.

## How the daily run works

`.github/workflows/daily-refresh.yml` runs at **01:30 UTC = 07:00 IST** every day. It can also
be started by hand: **Actions → Daily refresh → Run workflow**.

1. Download every India notice and award, page by page, retrying failed requests.
2. Check each extract: the row count must match the API's count, every row must be India,
   every row must have an id, and amounts must be numbers.
3. Only after **both** extracts pass, replace both files together.
4. Compare with the previous successful run and record what was added, corrected and removed.
   The first run is labelled `initial_load`.
5. If anything fails, the previous data stays as it was, `refresh_status.json` records
   `"status": "failed"` with the error, and the run is marked red in the Actions tab.
   "Checked, no changes" and "retrieval failed" are recorded as different results.

## Power BI

- `powerbi/wb_awards.m`, `wb_notices.m`, `wb_status.m`: Power Query sources (Web connector, anonymous)
- `powerbi/measures.dax`: KPIs, approximate INR value, freshness line, change summary

## Run locally

```
python src/ingest.py        # writes data/ ; standard library only
```
