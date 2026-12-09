# Data dictionary (World Bank live tables)

Generated from the PBIP semantic model. Source columns come from World Bank Finances One; calculated columns are marked.

## wb_notices

| Column | Type | Kind | Definition / note |
|---|---|---|---|
| id | string | source | |
| notice_type | string | source | |
| publication_date | dateTime | source | |
| deadline_date | dateTime | source | |
| project_id | string | source | |
| procurement_category | string | source | |
| procurement_method | string | source | |
| bid_description | string | source | |
| sector | string | source | |
| country_name | string | source | |
| url | string | source | |
| Is Bid Opportunity | boolean | calculated | `wb_notices[notice_type] IN {"Invitation for Bids", "Request for Expression of Interest", "Invitation for Prequalification"}` |
| Days Remaining | int64 | calculated | `IF(NOT ISBLANK(wb_notices[deadline_date]), INT(wb_notices[deadline_date] - TODAY()))` |
| Opportunity Status | string | calculated | `SWITCH(TRUE(), NOT wb_notices[Is Bid Opportunity], "Not a bid invitation", ISBLANK(wb_notices[deadline_date]), "No deadline published", wb_notices[Days Remaining] < 0, "Deadline passed", wb_notices[Days Remaining] <= 7, "Closing within 7 days", wb_notices[Days Remaining] <= 30, "Closing within 30 da` |
| Primary Sector | string | calculated | `VAR s = wb_notices[sector] RETURN IF(ISBLANK(s) \|\| s = "", "Not stated", IF(SEARCH(";", s, 1, 0) > 0, LEFT(s, SEARCH(";", s, 1, 0) - 1), s))` |
| Notice Title | string | calculated | `IF(ISBLANK(wb_notices[bid_description]) \|\| wb_notices[bid_description] = "", wb_notices[notice_type] & " (no description published)", wb_notices[bid_description])` |

## wb_awards

| Column | Type | Kind | Definition / note |
|---|---|---|---|
| wb_contract_number | string | source | |
| supplier_id | string | source | |
| contract_signing_date | dateTime | source | |
| fiscal_year | string | source | |
| project_id | string | source | |
| project_name | string | source | |
| procurement_category | string | source | |
| procurement_method | string | source | |
| review_type | string | source | |
| supplier | string | source | |
| supplier_country | string | source | |
| supplier_contract_amount_usd | double | source | |
| borrower_contract_reference_number | string | source | |
| contract_description | string | source | |
| borrower_country | string | source | |
| Contract Value USD | double | calculated | `CALCULATE(SUM(wb_awards[supplier_contract_amount_usd]), ALLEXCEPT(wb_awards, wb_awards[wb_contract_number]))` |
| Contract Value Band | string | calculated | `VAR v = wb_awards[Contract Value USD] RETURN SWITCH(TRUE(), v < 10000, "Under $10K", v < 50000, "$10K-50K", v < 250000, "$50K-250K", v < 1000000, "$250K-1M", v < 10000000, "$1M-10M", "$10M and above")` |
| Contract Value Band Order | int64 | calculated | `VAR v = wb_awards[Contract Value USD] RETURN SWITCH(TRUE(), v < 10000, 1, v < 50000, 2, v < 250000, 3, v < 1000000, 4, v < 10000000, 5, 6)` |
| Project Page | string | calculated | `"https://projects.worldbank.org/en/projects-operations/project-detail/" & wb_awards[project_id]` |

## wb_status

| Column | Type | Kind | Definition / note |
|---|---|---|---|
| last_check_utc | dateTime | source | |
| source | string | source | |
| datasets.notices | string | source | |
| datasets.awards | string | source | |
| status | string | source | |
| initial_load | boolean | source | |
| last_successful_check_utc | dateTime | source | |
| source_as_of_date | dateTime | source | |
| notices.rows | int64 | source | |
| notices.duplicates_collapsed | int64 | source | |
| notices.latest_publication_date | dateTime | source | |
| notices.changes_since_previous_success.added | int64 | source | |
| notices.changes_since_previous_success.changed | int64 | source | |
| notices.changes_since_previous_success.removed | int64 | source | |
| awards.rows | int64 | source | |
| awards.duplicates_collapsed | int64 | source | |
| awards.distinct_contracts | int64 | source | |
| awards.latest_signing_date | dateTime | source | |
| awards.total_usd | decimal | source | |
| awards.changes_since_previous_success.added | int64 | source | |
| awards.changes_since_previous_success.changed | int64 | source | |
| awards.changes_since_previous_success.removed | int64 | source | |
| fx.usd_inr | double | source | |
| fx.date | dateTime | source | |
| fx.source | string | source | |
| error | string | source | |
| PBI Refreshed At | dateTime | source | |

## wb_calendar

| Column | Type | Kind | Definition / note |
|---|---|---|---|
| Date | dateTime | source | |
| Year | int64 | source | |
| Month | dateTime | source | |

## wb_projects

| Column | Type | Kind | Definition / note |
|---|---|---|---|
| project_id | string | source | |
| project_name | string | source | |

_Total: 67 columns._
