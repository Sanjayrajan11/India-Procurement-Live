# DAX catalogue (World Bank live pages)

Generated from the PBIP semantic model (`tools/make_catalogue.py`). CPPP historical measures are unchanged and not listed.

## wb_notices

| Measure | Folder | Format | Expression |
|---|---|---|---|
| WB Notices | Notices | `#,0` | `COUNTROWS(wb_notices) + 0` |
| WB Opportunity Notices | Notices | `#,0` | `CALCULATE(COUNTROWS(wb_notices), wb_notices[Is Bid Opportunity] = TRUE())` |
| WB Open Opportunities | Notices | `#,0` | `CALCULATE(COUNTROWS(wb_notices), wb_notices[Is Bid Opportunity] = TRUE(), wb_notices[Days Remaining] >= 0) + 0` |
| WB Closing 7 Days | Notices | `#,0` | `CALCULATE(COUNTROWS(wb_notices), wb_notices[Is Bid Opportunity] = TRUE(), wb_notices[Days Remaining] >= 0, wb_notices[Days Remaining] <= 7) + 0` |
| WB Closing 30 Days | Notices | `#,0` | `CALCULATE(COUNTROWS(wb_notices), wb_notices[Is Bid Opportunity] = TRUE(), wb_notices[Days Remaining] >= 0, wb_notices[Days Remaining] <= 30) + 0` |
| WB Days Left | Notices | `0` | `IF([WB Opportunity Notices] > 0, MIN(wb_notices[Days Remaining]))` |
| WB Days Left Open | Notices | `0` | `IF([WB Open Opportunities] > 0, MIN(wb_notices[Days Remaining]))` |
| WB Notices Last 30 Days | Notices | `#,0` | `CALCULATE(COUNTROWS(wb_notices), REMOVEFILTERS(wb_calendar), wb_notices[publication_date] > TODAY() - 30, wb_notices[publication_date] <= TODAY()) + 0` |
| WB Notices Prev 30 Days | Notices | `#,0` | `CALCULATE(COUNTROWS(wb_notices), REMOVEFILTERS(wb_calendar), wb_notices[publication_date] > TODAY() - 60, wb_notices[publication_date] <= TODAY() - 30) + 0` |
| WB Notices 30D Change | Notices | `+0%;-0%;0%` | `DIVIDE([WB Notices Last 30 Days] - [WB Notices Prev 30 Days], [WB Notices Prev 30 Days])` |
| WB Opportunities Last 30 Days | Notices | `#,0` | `CALCULATE([WB Opportunity Notices], REMOVEFILTERS(wb_calendar), wb_notices[publication_date] > TODAY() - 30, wb_notices[publication_date] <= TODAY()) + 0` |
| WB Notices This Month | Notices | `#,0` | `CALCULATE(COUNTROWS(wb_notices), REMOVEFILTERS(wb_calendar), wb_notices[publication_date] >= DATE(YEAR(TODAY()), MONTH(TODAY()), 1), wb_notices[publication_date] <= TODAY()) + 0` |
| WB Notices YTD | Notices | `#,0` | `CALCULATE(COUNTROWS(wb_notices), REMOVEFILTERS(wb_calendar), wb_notices[publication_date] >= DATE(YEAR(TODAY()), 1, 1), wb_notices[publication_date] <= TODAY()) + 0` |
| WB Notices Same Period LY | Notices | `#,0` | `CALCULATE(COUNTROWS(wb_notices), REMOVEFILTERS(wb_calendar), wb_notices[publication_date] >= DATE(YEAR(TODAY()) - 1, 1, 1), wb_notices[publication_date] <= EDATE(TODAY(), -12)) + 0` |
| WB Notices YoY | Notices | `+0%;-0%;0%` | `DIVIDE([WB Notices YTD] - [WB Notices Same Period LY], [WB Notices Same Period LY])` |
| WB Latest Notice Date | Notices | `dd mmm yyyy` | `MAX(wb_notices[publication_date])` |
| WB Notices 36M | Notices | `#,0` | `IF(MAX(wb_calendar[Month]) >= EDATE(DATE(YEAR(TODAY()), MONTH(TODAY()), 1), -35) && MIN(wb_calendar[Month]) <= TODAY(), [WB Notices])` |
| WB Opportunities 12M | Notices | `#,0` | `CALCULATE([WB Opportunity Notices], REMOVEFILTERS(wb_calendar), wb_notices[publication_date] > EDATE(TODAY(), -12), wb_notices[publication_date] <= TODAY())` |
| WB Insight Opportunities | Insights | `` | `VAR o = [WB Open Opportunities] VAR c7 = [WB Closing 7 Days] VAR nd = CALCULATE(MIN(wb_notices[deadline_date]), wb_notices[Is Bid Opportunity] = TRUE(), wb_notices[Days Remaining] >= 0) RETURN IF(o = 0, "No bid invitation has a future deadline today." & UNICHAR(10) & "New ones appear after the next daily check.", FORMAT(o, "0") & " bid invitations potentially open; " & FORMAT(c7, "0") & " close in 7 days." & UNICHAR(10) & "Next deadline: " & FORMAT(nd, "dd mmm yyyy") & "." & UNICHAR(10) & "Confirm status on the official notice.")` |
| WB Insight Activity | Insights | `` | `VAR a = [WB Notices Last 30 Days] VAR b = [WB Notices Prev 30 Days] RETURN FORMAT(a, "#,0") & " notices published in the last 30 days," & UNICHAR(10) & IF(b = 0, "none in the 30 days before.", IF(a >= b, "up ", "down ") & FORMAT(ABS(DIVIDE(a - b, b)), "0%") & " on the previous 30 days (" & FORMAT(b, "#,0") & ").") & UNICHAR(10) & "Most are award notices, not new bid invitations."` |
| WB Notices Txt | KPI text | `` | `FORMAT([WB Notices], "#,0")` |
| WB Open Opportunities Txt | KPI text | `` | `FORMAT([WB Open Opportunities], "#,0")` |
| WB Closing 7 Days Txt | KPI text | `` | `FORMAT([WB Closing 7 Days], "#,0")` |
| WB Closing 30 Days Txt | KPI text | `` | `FORMAT([WB Closing 30 Days], "#,0")` |
| WB Opportunities Last 30 Days Txt | KPI text | `` | `FORMAT([WB Opportunities Last 30 Days], "#,0")` |
| WB Insight Opportunities L1 | Insight Lines | `` | `PATHITEM(SUBSTITUTE([WB Insight Opportunities], UNICHAR(10), "\|"), 1)` |
| WB Insight Opportunities L2 | Insight Lines | `` | `PATHITEM(SUBSTITUTE([WB Insight Opportunities], UNICHAR(10), "\|"), 2)` |
| WB Insight Opportunities L3 | Insight Lines | `` | `PATHITEM(SUBSTITUTE([WB Insight Opportunities], UNICHAR(10), "\|"), 3)` |
| WB Insight Activity L1 | Insight Lines | `` | `PATHITEM(SUBSTITUTE([WB Insight Activity], UNICHAR(10), "\|"), 1)` |
| WB Insight Activity L2 | Insight Lines | `` | `PATHITEM(SUBSTITUTE([WB Insight Activity], UNICHAR(10), "\|"), 2)` |
| WB Insight Activity L3 | Insight Lines | `` | `PATHITEM(SUBSTITUTE([WB Insight Activity], UNICHAR(10), "\|"), 3)` |

## wb_awards

| Measure | Folder | Format | Expression |
|---|---|---|---|
| WB Award Records | Awards | `#,0` | `COUNTROWS(wb_awards) + 0` |
| WB Distinct Contracts | Awards | `#,0` | `DISTINCTCOUNT(wb_awards[wb_contract_number]) + 0` |
| WB Award Value USD | Awards | `$#,0` | `SUM(wb_awards[supplier_contract_amount_usd])` |
| WB Award Value USD M | Awards | `#,0.0` | `DIVIDE([WB Award Value USD], 1000000)` |
| WB Award Value USD Text | Awards | `` | `"$" & FORMAT([WB Award Value USD M], "#,0.0") & " M"` |
| WB USD INR Rate | Awards | `0.00` | `MAX(wb_status[fx.usd_inr])` |
| WB INR Equivalent Cr | Awards | `#,0` | `DIVIDE([WB Award Value USD] * [WB USD INR Rate], 10000000)` |
| WB INR Equivalent Text | Awards | `` | `"approx. Rs " & VAR n = ROUND([WB INR Equivalent Cr], 0) VAR r = INT(n / 1000) VAR l = MOD(n, 1000) VAR rs = SWITCH(TRUE(), r >= 10000, FORMAT(INT(r / 10000), "0") & "," & FORMAT(MOD(INT(r / 100), 100), "00") & "," & FORMAT(MOD(r, 100), "00"), r >= 100, FORMAT(INT(r / 100), "0") & "," & FORMAT(MOD(r, 100), "00"), FORMAT(r, "0")) RETURN IF(r > 0, rs & "," & FORMAT(l, "000"), FORMAT(l, "0")) & " Cr at latest rate"` |
| WB Unique Suppliers | Awards | `#,0` | `DISTINCTCOUNT(wb_awards[supplier_id]) + 0` |
| WB Unique Projects | Awards | `#,0` | `DISTINCTCOUNT(wb_awards[project_id]) + 0` |
| WB Avg Contract Value USD | Awards | `$#,0` | `DIVIDE([WB Award Value USD], [WB Distinct Contracts])` |
| WB Median Contract Value USD | Awards | `$#,0` | `MEDIANX(VALUES(wb_awards[wb_contract_number]), CALCULATE(SUM(wb_awards[supplier_contract_amount_usd])))` |
| WB Latest Signing Date | Awards | `dd mmm yyyy` | `MAX(wb_awards[contract_signing_date])` |
| WB Direct Selection Share | Awards | `0.0%` | `DIVIDE(CALCULATE([WB Distinct Contracts], wb_awards[procurement_method] = "Direct Selection"), [WB Distinct Contracts])` |
| WB Direct Selection Value Share | Awards | `0.0%` | `DIVIDE(CALCULATE([WB Award Value USD], wb_awards[procurement_method] = "Direct Selection"), [WB Award Value USD])` |
| WB Supplier Value Share | Awards | `0.0%` | `DIVIDE([WB Award Value USD], CALCULATE([WB Award Value USD], REMOVEFILTERS(wb_awards[supplier], wb_awards[supplier_id])))` |
| WB Supplier Projects | Awards | `#,0` | `DISTINCTCOUNT(wb_awards[project_id])` |
| WB Top Supplier Share | Awards | `0.0%` | `DIVIDE(MAXX(VALUES(wb_awards[supplier_id]), CALCULATE(SUM(wb_awards[supplier_contract_amount_usd]))), [WB Award Value USD])` |
| WB Supplier HHI | Awards | `0.00` | `VAR t = [WB Award Value USD] RETURN SUMX(VALUES(wb_awards[supplier_id]), DIVIDE(CALCULATE(SUM(wb_awards[supplier_contract_amount_usd])), t) ^ 2)` |
| WB Contracts If 20+ | Awards | `#,0` | `IF([WB Distinct Contracts] >= 20, [WB Distinct Contracts])` |
| WB Projects Assessed | Awards | `#,0` | `COUNTROWS(FILTER(VALUES(wb_awards[project_id]), [WB Distinct Contracts] >= 20)) + 0` |
| WB Projects Dominant Supplier | Awards | `#,0` | `COUNTROWS(FILTER(VALUES(wb_awards[project_id]), [WB Distinct Contracts] >= 20 && [WB Top Supplier Share] >= 0.5)) + 0` |
| WB Projects Concentrated | Awards | `#,0` | `COUNTROWS(FILTER(VALUES(wb_awards[project_id]), [WB Distinct Contracts] >= 20 && [WB Supplier HHI] >= 0.25)) + 0` |
| WB Repeat Supplier Pairs | Awards | `#,0` | `COUNTROWS(FILTER(SUMMARIZE(wb_awards, wb_awards[project_id], wb_awards[supplier_id]), CALCULATE(DISTINCTCOUNT(wb_awards[wb_contract_number])) >= 5)) + 0` |
| WB Contracts Last 12M | Awards | `#,0` | `CALCULATE([WB Distinct Contracts], REMOVEFILTERS(wb_calendar), wb_awards[contract_signing_date] > EDATE(TODAY(), -12), wb_awards[contract_signing_date] <= TODAY())` |
| WB Value Last 12M USD M | Awards | `#,0.0` | `CALCULATE([WB Award Value USD M], REMOVEFILTERS(wb_calendar), wb_awards[contract_signing_date] > EDATE(TODAY(), -12), wb_awards[contract_signing_date] <= TODAY())` |
| WB Direct Share Last 12M | Awards | `0.0%` | `CALCULATE([WB Direct Selection Share], REMOVEFILTERS(wb_calendar), wb_awards[contract_signing_date] > EDATE(TODAY(), -12), wb_awards[contract_signing_date] <= TODAY())` |
| WB Insight Awards | Insights | `` | `"Last 12 months: " & FORMAT([WB Contracts Last 12M], "#,0") & " contracts, $" & FORMAT([WB Value Last 12M USD M], "#,0.0") & " M signed." & UNICHAR(10) & "Direct selection " & FORMAT([WB Direct Share Last 12M], "0.0%") & " vs " & FORMAT(CALCULATE([WB Direct Selection Share], REMOVEFILTERS(wb_calendar)), "0.0%") & " across all years." & UNICHAR(10) & "Recent months fill in as late awards are reported."` |
| WB Insight Concentration | Insights | `` | `FORMAT([WB Projects Dominant Supplier], "0") & " of " & FORMAT([WB Projects Assessed], "0") & " projects with 20+ contracts have one supplier" & UNICHAR(10) & "holding at least half of the awarded value." & UNICHAR(10) & "A prompt for market review, not a conclusion."` |
| WB Distinct Contracts Txt | KPI text | `` | `FORMAT([WB Distinct Contracts], "#,0")` |
| WB Award Records Txt | KPI text | `` | `FORMAT([WB Award Records], "#,0")` |
| WB Unique Suppliers Txt | KPI text | `` | `FORMAT([WB Unique Suppliers], "#,0")` |
| WB Avg Contract Value USD Txt | KPI text | `` | `FORMAT([WB Avg Contract Value USD], "$#,0")` |
| WB Median Contract Value USD Txt | KPI text | `` | `FORMAT([WB Median Contract Value USD], "$#,0")` |
| WB Projects Dominant Supplier Txt | KPI text | `` | `FORMAT([WB Projects Dominant Supplier], "#,0")` |
| WB Repeat Supplier Pairs Txt | KPI text | `` | `FORMAT([WB Repeat Supplier Pairs], "#,0")` |
| WB Suppliers If 20+ | Awards | `#,0` | `IF([WB Distinct Contracts] >= 20, [WB Unique Suppliers])` |
| WB Top Share If 20+ | Awards | `0.0%` | `IF([WB Distinct Contracts] >= 20, [WB Top Supplier Share])` |
| WB HHI If 20+ | Awards | `0.00` | `IF([WB Distinct Contracts] >= 20, [WB Supplier HHI])` |
| WB Direct If 20+ | Awards | `0.0%` | `IF([WB Distinct Contracts] >= 20, [WB Direct Selection Share])` |
| WB Value If 20+ | Awards | `#,0.0` | `IF([WB Distinct Contracts] >= 20, [WB Award Value USD M])` |
| WB Insight Awards L1 | Insight Lines | `` | `PATHITEM(SUBSTITUTE([WB Insight Awards], UNICHAR(10), "\|"), 1)` |
| WB Insight Awards L2 | Insight Lines | `` | `PATHITEM(SUBSTITUTE([WB Insight Awards], UNICHAR(10), "\|"), 2)` |
| WB Insight Awards L3 | Insight Lines | `` | `PATHITEM(SUBSTITUTE([WB Insight Awards], UNICHAR(10), "\|"), 3)` |
| WB Insight Concentration L1 | Insight Lines | `` | `PATHITEM(SUBSTITUTE([WB Insight Concentration], UNICHAR(10), "\|"), 1)` |
| WB Insight Concentration L2 | Insight Lines | `` | `PATHITEM(SUBSTITUTE([WB Insight Concentration], UNICHAR(10), "\|"), 2)` |
| WB Insight Concentration L3 | Insight Lines | `` | `PATHITEM(SUBSTITUTE([WB Insight Concentration], UNICHAR(10), "\|"), 3)` |

## wb_status

| Measure | Folder | Format | Expression |
|---|---|---|---|
| WB Source Age Hours | Data health | `0` | `DATEDIFF(MAX(wb_status[last_successful_check_utc]), UTCNOW(), HOUR)` |
| WB Health | Data health | `` | `SWITCH(TRUE(), ISBLANK(MAX(wb_status[status])), "No status file loaded", MAX(wb_status[status]) <> "success", "Failed - previous data kept", DATEDIFF(MAX(wb_status[last_successful_check_utc]), UTCNOW(), HOUR) > 36, "Stale - no successful check for 36+ hours", (MAXX(wb_status, INT(wb_status[initial_load])) = 1), "Healthy - initial load", (MAX(wb_status[notices.changes_since_previous_success.added]) + MAX(wb_status[notices.changes_since_previous_success.changed]) + MAX(wb_status[notices.changes_since_previous_success.removed]) + MAX(wb_status[awards.changes_since_previous_success.added]) + MAX(w` |
| WB Health Short | Data health | `` | `SWITCH(TRUE(), ISBLANK(MAX(wb_status[status])), "No data", MAX(wb_status[status]) <> "success", "Failed", DATEDIFF(MAX(wb_status[last_successful_check_utc]), UTCNOW(), HOUR) > 36, "Stale", (MAXX(wb_status, INT(wb_status[initial_load])) = 1), "Initial load", (MAX(wb_status[notices.changes_since_previous_success.added]) + MAX(wb_status[notices.changes_since_previous_success.changed]) + MAX(wb_status[notices.changes_since_previous_success.removed]) + MAX(wb_status[awards.changes_since_previous_success.added]) + MAX(wb_status[awards.changes_since_previous_success.changed]) + MAX(wb_status[awards.c` |
| WB Health Color | Data health | `` | `SWITCH(TRUE(), ISBLANK(MAX(wb_status[status])) \|\| MAX(wb_status[status]) <> "success", "#DC2626", DATEDIFF(MAX(wb_status[last_successful_check_utc]), UTCNOW(), HOUR) > 36, "#F59E0B", (MAXX(wb_status, INT(wb_status[initial_load])) = 1), "#3454D1", (MAX(wb_status[notices.changes_since_previous_success.added]) + MAX(wb_status[notices.changes_since_previous_success.changed]) + MAX(wb_status[notices.changes_since_previous_success.removed]) + MAX(wb_status[awards.changes_since_previous_success.added]) + MAX(wb_status[awards.changes_since_previous_success.changed]) + MAX(wb_status[awards.changes_si` |
| WB Last Check IST | Data health | `` | `FORMAT(MAX(wb_status[last_check_utc]) + TIME(5, 30, 0), "dd mmm yyyy, hh:nn") & " IST"` |
| WB Last Success IST | Data health | `` | `FORMAT(MAX(wb_status[last_successful_check_utc]) + TIME(5, 30, 0), "dd mmm, hh:nn") & " IST"` |
| WB PBI Refreshed | Data health | `` | `FORMAT(MAX(wb_status[PBI Refreshed At]), "dd mmm, hh:nn")` |
| WB Latest Notice Text | Data health | `` | `FORMAT(MAX(wb_status[notices.latest_publication_date]), "dd mmm yyyy")` |
| WB Latest Award Text | Data health | `` | `FORMAT(MAX(wb_status[awards.latest_signing_date]), "dd mmm yyyy")` |
| WB FX Text | Data health | `` | `"1 USD = Rs " & FORMAT(MAX(wb_status[fx.usd_inr]), "0.00")` |
| WB FX Source | Data health | `` | `MAX(wb_status[fx.source]) & ", " & FORMAT(MAX(wb_status[fx.date]), "dd mmm yyyy")` |
| WB Notices Added | Data health | `#,0` | `MAX(wb_status[notices.changes_since_previous_success.added]) + 0` |
| WB Notices Changed | Data health | `#,0` | `MAX(wb_status[notices.changes_since_previous_success.changed]) + 0` |
| WB Notices Removed | Data health | `#,0` | `MAX(wb_status[notices.changes_since_previous_success.removed]) + 0` |
| WB Awards Added | Data health | `#,0` | `MAX(wb_status[awards.changes_since_previous_success.added]) + 0` |
| WB Awards Changed | Data health | `#,0` | `MAX(wb_status[awards.changes_since_previous_success.changed]) + 0` |
| WB Awards Removed | Data health | `#,0` | `MAX(wb_status[awards.changes_since_previous_success.removed]) + 0` |
| WB Change Summary | Data health | `` | `IF((MAXX(wb_status, INT(wb_status[initial_load])) = 1), "Initial load: " & FORMAT(MAX(wb_status[notices.rows]), "#,0") & " notices and " & FORMAT(MAX(wb_status[awards.rows]), "#,0") & " award rows loaded for the first time." & UNICHAR(10) & "These are historical records, not new tenders.", "Notices: " & FORMAT([WB Notices Added], "#,0") & " added, " & FORMAT([WB Notices Changed], "#,0") & " corrected, " & FORMAT([WB Notices Removed], "#,0") & " removed since the previous successful check." & UNICHAR(10) & "Award rows: " & FORMAT([WB Awards Added], "#,0") & " added, " & FORMAT([WB Awards Change` |
| WB Reconcile Notices | Data health | `` | `IF([WB Notices] = MAX(wb_status[notices.rows]), "Match: ", "MISMATCH: ") & FORMAT([WB Notices], "#,0") & " loaded vs " & FORMAT(MAX(wb_status[notices.rows]), "#,0") & " published"` |
| WB Reconcile Contracts | Data health | `` | `IF([WB Distinct Contracts] = MAX(wb_status[awards.distinct_contracts]), "Match: ", "MISMATCH: ") & FORMAT([WB Distinct Contracts], "#,0") & " loaded vs " & FORMAT(MAX(wb_status[awards.distinct_contracts]), "#,0") & " published"` |
| WB Reconcile Value | Data health | `` | `IF(ABS([WB Award Value USD] - MAX(wb_status[awards.total_usd])) < 1, "Match: ", "MISMATCH: ") & "$" & FORMAT([WB Award Value USD], "#,0") & " loaded vs $" & FORMAT(MAX(wb_status[awards.total_usd]), "#,0") & " published"` |
| WB Insight Freshness | Insights | `` | `[WB Health] & UNICHAR(10) & "Source checked " & [WB Last Check IST] & "." & UNICHAR(10) & "Latest notice " & [WB Latest Notice Text] & "; contract " & [WB Latest Award Text] & "."` |
| WB Notices Added Txt | KPI text | `` | `FORMAT([WB Notices Added], "#,0")` |
| WB Notices Changed Txt | KPI text | `` | `FORMAT([WB Notices Changed], "#,0")` |
| WB Notices Removed Txt | KPI text | `` | `FORMAT([WB Notices Removed], "#,0")` |
| WB Awards Added Txt | KPI text | `` | `FORMAT([WB Awards Added], "#,0")` |
| WB Awards Changed Txt | KPI text | `` | `FORMAT([WB Awards Changed], "#,0")` |
| WB Awards Removed Txt | KPI text | `` | `FORMAT([WB Awards Removed], "#,0")` |
| WB Insight Freshness L1 | Insight Lines | `` | `PATHITEM(SUBSTITUTE([WB Insight Freshness], UNICHAR(10), "\|"), 1)` |
| WB Insight Freshness L2 | Insight Lines | `` | `PATHITEM(SUBSTITUTE([WB Insight Freshness], UNICHAR(10), "\|"), 2)` |
| WB Insight Freshness L3 | Insight Lines | `` | `PATHITEM(SUBSTITUTE([WB Insight Freshness], UNICHAR(10), "\|"), 3)` |
| WB Change Summary L1 | Insight Lines | `` | `PATHITEM(SUBSTITUTE([WB Change Summary], UNICHAR(10), "\|"), 1)` |
| WB Change Summary L2 | Insight Lines | `` | `PATHITEM(SUBSTITUTE([WB Change Summary], UNICHAR(10), "\|"), 2)` |
| WB Change Summary L3 | Insight Lines | `` | `PATHITEM(SUBSTITUTE([WB Change Summary], UNICHAR(10), "\|"), 3)` |

_Total: 112 measures._
