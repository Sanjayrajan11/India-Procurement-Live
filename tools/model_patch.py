"""Adds the World Bank analytical layer to the semantic model (TMDL).

Reads the TMDL files saved by Power BI Desktop, inserts calculated columns and measures
before each table's partition, adds a calendar (DAX) and a projects dimension (Power Query),
and appends their relationships. Run from the SemanticModel/definition folder.
"""
import re, sys, uuid
from pathlib import Path

ROOT = Path(sys.argv[1])
T = ROOT / "tables"
OPP = '{"Invitation for Bids", "Request for Expression of Interest", "Invitation for Prequalification"}'

def lt():
    return str(uuid.uuid4())

def measure(name, expr, fmt=None, folder=None, hidden=False):
    s = f"\tmeasure '{name}' = {expr}\n"
    if fmt:
        s += f"\t\tformatString: {fmt}\n"
    if folder:
        s += f"\t\tdisplayFolder: {folder}\n"
    if hidden:
        s += "\t\tisHidden\n"
    s += f"\t\tlineageTag: {lt()}\n\n"
    return s

def calc_col(name, expr, dtype, fmt=None, sort_by=None, category=None):
    s = f"\tcolumn '{name}' = {expr}\n\t\tdataType: {dtype}\n"
    if fmt:
        s += f"\t\tformatString: {fmt}\n"
    if category:
        s += f"\t\tdataCategory: {category}\n"
    s += f"\t\tlineageTag: {lt()}\n\t\tsummarizeBy: none\n"
    if sort_by:
        s += f"\t\tsortByColumn: '{sort_by}'\n"
    s += "\n\t\tannotation SummarizationSetBy = Automatic\n\n"
    return s

def insert_before_partition(path, block):
    txt = path.read_text(encoding="utf-8")
    if "WB Notices" in txt or "WB Award Records" in txt or "WB Health" in txt:
        raise SystemExit(f"{path.name} already patched")
    i = re.search(r"^\tpartition ", txt, re.M).start()
    path.write_text(txt[:i] + block + txt[i:], encoding="utf-8")

INDIAN = ('VAR n = ROUND({x}, 0) VAR r = INT(n / 1000) VAR l = MOD(n, 1000) '
          'VAR rs = SWITCH(TRUE(), r >= 10000, FORMAT(INT(r / 10000), "0") & "," & FORMAT(MOD(INT(r / 100), 100), "00") & "," & FORMAT(MOD(r, 100), "00"), '
          'r >= 100, FORMAT(INT(r / 100), "0") & "," & FORMAT(MOD(r, 100), "00"), FORMAT(r, "0")) '
          'RETURN IF(r > 0, rs & "," & FORMAT(l, "000"), FORMAT(l, "0"))')

# ---------------------------------------------------------------- wb_notices
n = ""
n += calc_col("Is Bid Opportunity", f"wb_notices[notice_type] IN {OPP}", "boolean")
n += calc_col("Days Remaining", "IF(NOT ISBLANK(wb_notices[deadline_date]), INT(wb_notices[deadline_date] - TODAY()))", "int64", "0")
n += calc_col("Opportunity Status",
              'SWITCH(TRUE(), NOT wb_notices[Is Bid Opportunity], "Not a bid invitation", ISBLANK(wb_notices[deadline_date]), "No deadline published", '
              'wb_notices[Days Remaining] < 0, "Deadline passed", wb_notices[Days Remaining] <= 7, "Closing within 7 days", '
              'wb_notices[Days Remaining] <= 30, "Closing within 30 days", "Open, 30+ days")', "string")
n += calc_col("Primary Sector",
              'VAR s = wb_notices[sector] RETURN IF(ISBLANK(s) || s = "", "Not stated", IF(SEARCH(";", s, 1, 0) > 0, LEFT(s, SEARCH(";", s, 1, 0) - 1), s))', "string")
n += calc_col("Notice Title",
              'IF(ISBLANK(wb_notices[bid_description]) || wb_notices[bid_description] = "", wb_notices[notice_type] & " (no description published)", wb_notices[bid_description])', "string")
F = "Notices"
n += measure("WB Notices", "COUNTROWS(wb_notices) + 0", "#,0", F)
n += measure("WB Opportunity Notices", "CALCULATE(COUNTROWS(wb_notices), wb_notices[Is Bid Opportunity] = TRUE())", "#,0", F)
n += measure("WB Open Opportunities", "CALCULATE(COUNTROWS(wb_notices), wb_notices[Is Bid Opportunity] = TRUE(), wb_notices[Days Remaining] >= 0) + 0", "#,0", F)
n += measure("WB Closing 7 Days", "CALCULATE(COUNTROWS(wb_notices), wb_notices[Is Bid Opportunity] = TRUE(), wb_notices[Days Remaining] >= 0, wb_notices[Days Remaining] <= 7) + 0", "#,0", F)
n += measure("WB Closing 30 Days", "CALCULATE(COUNTROWS(wb_notices), wb_notices[Is Bid Opportunity] = TRUE(), wb_notices[Days Remaining] >= 0, wb_notices[Days Remaining] <= 30) + 0", "#,0", F)
n += measure("WB Days Left", "IF([WB Opportunity Notices] > 0, MIN(wb_notices[Days Remaining]))", "0", F)
n += measure("WB Days Left Open", "IF([WB Open Opportunities] > 0, MIN(wb_notices[Days Remaining]))", "0", F)
n += measure("WB Notices Last 30 Days", "CALCULATE(COUNTROWS(wb_notices), REMOVEFILTERS(wb_calendar), wb_notices[publication_date] > TODAY() - 30, wb_notices[publication_date] <= TODAY()) + 0", "#,0", F)
n += measure("WB Notices Prev 30 Days", "CALCULATE(COUNTROWS(wb_notices), REMOVEFILTERS(wb_calendar), wb_notices[publication_date] > TODAY() - 60, wb_notices[publication_date] <= TODAY() - 30) + 0", "#,0", F)
n += measure("WB Notices 30D Change", "DIVIDE([WB Notices Last 30 Days] - [WB Notices Prev 30 Days], [WB Notices Prev 30 Days])", '+0%;-0%;0%', F)
n += measure("WB Opportunities Last 30 Days", "CALCULATE([WB Opportunity Notices], REMOVEFILTERS(wb_calendar), wb_notices[publication_date] > TODAY() - 30, wb_notices[publication_date] <= TODAY()) + 0", "#,0", F)
n += measure("WB Notices This Month", "CALCULATE(COUNTROWS(wb_notices), REMOVEFILTERS(wb_calendar), wb_notices[publication_date] >= DATE(YEAR(TODAY()), MONTH(TODAY()), 1), wb_notices[publication_date] <= TODAY()) + 0", "#,0", F)
n += measure("WB Notices YTD", "CALCULATE(COUNTROWS(wb_notices), REMOVEFILTERS(wb_calendar), wb_notices[publication_date] >= DATE(YEAR(TODAY()), 1, 1), wb_notices[publication_date] <= TODAY()) + 0", "#,0", F)
n += measure("WB Notices Same Period LY", "CALCULATE(COUNTROWS(wb_notices), REMOVEFILTERS(wb_calendar), wb_notices[publication_date] >= DATE(YEAR(TODAY()) - 1, 1, 1), wb_notices[publication_date] <= EDATE(TODAY(), -12)) + 0", "#,0", F)
n += measure("WB Notices YoY", "DIVIDE([WB Notices YTD] - [WB Notices Same Period LY], [WB Notices Same Period LY])", '+0%;-0%;0%', F)
n += measure("WB Latest Notice Date", "MAX(wb_notices[publication_date])", "dd mmm yyyy", F)
n += measure("WB Notices 36M", "IF(MAX(wb_calendar[Month]) >= EDATE(DATE(YEAR(TODAY()), MONTH(TODAY()), 1), -35) && MIN(wb_calendar[Month]) <= TODAY(), [WB Notices])", "#,0", F)
n += measure("WB Opportunities 12M", "CALCULATE([WB Opportunity Notices], REMOVEFILTERS(wb_calendar), wb_notices[publication_date] > EDATE(TODAY(), -12), wb_notices[publication_date] <= TODAY())", "#,0", F)
n += measure("WB Insight Opportunities",
             'VAR o = [WB Open Opportunities] VAR c7 = [WB Closing 7 Days] '
             'VAR nd = CALCULATE(MIN(wb_notices[deadline_date]), wb_notices[Is Bid Opportunity] = TRUE(), wb_notices[Days Remaining] >= 0) '
             'RETURN IF(o = 0, "No bid invitation in this dataset has a future deadline today. New invitations appear after the next daily source check.", '
             'FORMAT(o, "0") & " bid invitations are potentially open (deadline not yet passed); " & FORMAT(c7, "0") & " close within 7 days. Next deadline: " & FORMAT(nd, "dd mmm yyyy") & ". Check the official notice before acting.")', None, "Insights")
n += measure("WB Insight Activity",
             'VAR a = [WB Notices Last 30 Days] VAR b = [WB Notices Prev 30 Days] '
             'RETURN FORMAT(a, "#,0") & " notices were published in the last 30 days, " & IF(b = 0, "with none in the 30 days before.", '
             'IF(a >= b, "up ", "down ") & FORMAT(ABS(DIVIDE(a - b, b)), "0%") & " on the previous 30 days (" & FORMAT(b, "#,0") & "). Most are contract-award notices, not new bid invitations.")', None, "Insights")
txt = (T / "wb_notices.tmdl").read_text(encoding="utf-8")
txt = txt.replace("\tcolumn url\n\t\tdataType: string\n", "\tcolumn url\n\t\tdataType: string\n\t\tdataCategory: WebUrl\n", 1)
(T / "wb_notices.tmdl").write_text(txt, encoding="utf-8")
insert_before_partition(T / "wb_notices.tmdl", n)

# ---------------------------------------------------------------- wb_awards
a = ""
a += calc_col("Contract Value USD", "CALCULATE(SUM(wb_awards[supplier_contract_amount_usd]), ALLEXCEPT(wb_awards, wb_awards[wb_contract_number]))", "double", "$#,0")
a += calc_col("Contract Value Band",
              'VAR v = wb_awards[Contract Value USD] RETURN SWITCH(TRUE(), v < 10000, "Under $10K", v < 50000, "$10K-50K", v < 250000, "$50K-250K", '
              'v < 1000000, "$250K-1M", v < 10000000, "$1M-10M", "$10M and above")', "string", sort_by="Contract Value Band Order")
a += calc_col("Contract Value Band Order",
              'VAR v = wb_awards[Contract Value USD] RETURN SWITCH(TRUE(), v < 10000, 1, v < 50000, 2, v < 250000, 3, v < 1000000, 4, v < 10000000, 5, 6)', "int64")
a += calc_col("Project Page", '"https://projects.worldbank.org/en/projects-operations/project-detail/" & wb_awards[project_id]', "string", category="WebUrl")
F = "Awards"
a += measure("WB Award Records", "COUNTROWS(wb_awards) + 0", "#,0", F)
a += measure("WB Distinct Contracts", "DISTINCTCOUNT(wb_awards[wb_contract_number]) + 0", "#,0", F)
a += measure("WB Award Value USD", "SUM(wb_awards[supplier_contract_amount_usd])", "$#,0", F)
a += measure("WB Award Value USD M", "DIVIDE([WB Award Value USD], 1000000)", "#,0.0", F)
a += measure("WB Award Value USD Text", '"$" & FORMAT([WB Award Value USD M], "#,0.0") & " M"', None, F)
a += measure("WB USD INR Rate", "MAX(wb_status[fx.usd_inr])", "0.00", F)
a += measure("WB INR Equivalent Cr", "DIVIDE([WB Award Value USD] * [WB USD INR Rate], 10000000)", "#,0", F)
a += measure("WB INR Equivalent Text", '"approx. Rs " & ' + INDIAN.format(x="[WB INR Equivalent Cr]") + ' & " Cr at latest rate"', None, F)
a += measure("WB Unique Suppliers", "DISTINCTCOUNT(wb_awards[supplier_id]) + 0", "#,0", F)
a += measure("WB Unique Projects", "DISTINCTCOUNT(wb_awards[project_id]) + 0", "#,0", F)
a += measure("WB Avg Contract Value USD", "DIVIDE([WB Award Value USD], [WB Distinct Contracts])", "$#,0", F)
a += measure("WB Median Contract Value USD", "MEDIANX(VALUES(wb_awards[wb_contract_number]), CALCULATE(SUM(wb_awards[supplier_contract_amount_usd])))", "$#,0", F)
a += measure("WB Latest Signing Date", "MAX(wb_awards[contract_signing_date])", "dd mmm yyyy", F)
a += measure("WB Direct Selection Share", 'DIVIDE(CALCULATE([WB Distinct Contracts], wb_awards[procurement_method] = "Direct Selection"), [WB Distinct Contracts])', "0.0%", F)
a += measure("WB Direct Selection Value Share", 'DIVIDE(CALCULATE([WB Award Value USD], wb_awards[procurement_method] = "Direct Selection"), [WB Award Value USD])', "0.0%", F)
a += measure("WB Supplier Value Share", "DIVIDE([WB Award Value USD], CALCULATE([WB Award Value USD], REMOVEFILTERS(wb_awards[supplier], wb_awards[supplier_id])))", "0.0%", F)
a += measure("WB Supplier Projects", "DISTINCTCOUNT(wb_awards[project_id])", "#,0", F)
a += measure("WB Top Supplier Share", "DIVIDE(MAXX(VALUES(wb_awards[supplier_id]), CALCULATE(SUM(wb_awards[supplier_contract_amount_usd]))), [WB Award Value USD])", "0.0%", F)
a += measure("WB Supplier HHI", "VAR t = [WB Award Value USD] RETURN SUMX(VALUES(wb_awards[supplier_id]), DIVIDE(CALCULATE(SUM(wb_awards[supplier_contract_amount_usd])), t) ^ 2)", "0.00", F)
a += measure("WB Contracts If 20+", "IF([WB Distinct Contracts] >= 20, [WB Distinct Contracts])", "#,0", F)
a += measure("WB Projects Assessed", "COUNTROWS(FILTER(VALUES(wb_awards[project_id]), [WB Distinct Contracts] >= 20)) + 0", "#,0", F)
a += measure("WB Projects Dominant Supplier", "COUNTROWS(FILTER(VALUES(wb_awards[project_id]), [WB Distinct Contracts] >= 20 && [WB Top Supplier Share] >= 0.5)) + 0", "#,0", F)
a += measure("WB Projects Concentrated", "COUNTROWS(FILTER(VALUES(wb_awards[project_id]), [WB Distinct Contracts] >= 20 && [WB Supplier HHI] >= 0.25)) + 0", "#,0", F)
a += measure("WB Repeat Supplier Pairs", "COUNTROWS(FILTER(SUMMARIZE(wb_awards, wb_awards[project_id], wb_awards[supplier_id]), CALCULATE(DISTINCTCOUNT(wb_awards[wb_contract_number])) >= 5)) + 0", "#,0", F)
a += measure("WB Contracts Last 12M", "CALCULATE([WB Distinct Contracts], REMOVEFILTERS(wb_calendar), wb_awards[contract_signing_date] > EDATE(TODAY(), -12), wb_awards[contract_signing_date] <= TODAY())", "#,0", F)
a += measure("WB Value Last 12M USD M", "CALCULATE([WB Award Value USD M], REMOVEFILTERS(wb_calendar), wb_awards[contract_signing_date] > EDATE(TODAY(), -12), wb_awards[contract_signing_date] <= TODAY())", "#,0.0", F)
a += measure("WB Direct Share Last 12M", "CALCULATE([WB Direct Selection Share], REMOVEFILTERS(wb_calendar), wb_awards[contract_signing_date] > EDATE(TODAY(), -12), wb_awards[contract_signing_date] <= TODAY())", "0.0%", F)
a += measure("WB Insight Awards",
             '"In the last 12 months " & FORMAT([WB Contracts Last 12M], "#,0") & " contracts worth $" & FORMAT([WB Value Last 12M USD M], "#,0.0") & " M were signed; " '
             '& FORMAT([WB Direct Share Last 12M], "0.0%") & " used direct selection, against " & FORMAT(CALCULATE([WB Direct Selection Share], REMOVEFILTERS(wb_calendar)), "0.0%") & " across all years. Recent months fill in as late awards are reported."', None, "Insights")
a += measure("WB Insight Concentration",
             'FORMAT([WB Projects Dominant Supplier], "0") & " of " & FORMAT([WB Projects Assessed], "0") & " projects with 20+ contracts have one supplier holding at least half of the awarded value. '
             'This warrants market review, not a conclusion: small local markets and framework contracts can explain it."', None, "Insights")
insert_before_partition(T / "wb_awards.tmdl", a)

# ---------------------------------------------------------------- wb_status
s = calc_col("PBI Refreshed At", "NOW()", "dateTime", "General Date")
F = "Data health"
S = "MAX(wb_status[status])"
AGE = "DATEDIFF(MAX(wb_status[last_successful_check_utc]), UTCNOW(), HOUR)"
CHG = ("(MAX(wb_status[notices.changes_since_previous_success.added]) + MAX(wb_status[notices.changes_since_previous_success.changed]) + "
       "MAX(wb_status[notices.changes_since_previous_success.removed]) + MAX(wb_status[awards.changes_since_previous_success.added]) + "
       "MAX(wb_status[awards.changes_since_previous_success.changed]) + MAX(wb_status[awards.changes_since_previous_success.removed]))")
s += measure("WB Source Age Hours", AGE, "0", F)
s += measure("WB Health",
             f'SWITCH(TRUE(), ISBLANK({S}), "No status file loaded", {S} <> "success", "Failed - previous data kept", {AGE} > 36, "Stale - no successful check for 36+ hours", '
             f'(MAXX(wb_status, INT(wb_status[initial_load])) = 1), "Healthy - initial load", {CHG} > 0, "Healthy - source data changed", "Healthy - checked, no source change")', None, F)
s += measure("WB Health Short",
             f'SWITCH(TRUE(), ISBLANK({S}), "No data", {S} <> "success", "Failed", {AGE} > 36, "Stale", (MAXX(wb_status, INT(wb_status[initial_load])) = 1), "Initial load", {CHG} > 0, "Updated", "No change")', None, F)
s += measure("WB Health Color",
             f'SWITCH(TRUE(), ISBLANK({S}) || {S} <> "success", "#DC2626", {AGE} > 36, "#F59E0B", (MAXX(wb_status, INT(wb_status[initial_load])) = 1), "#3454D1", {CHG} > 0, "#16A34A", "#079A92")', None, F)
s += measure("WB Last Check IST", 'FORMAT(MAX(wb_status[last_check_utc]) + TIME(5, 30, 0), "dd mmm yyyy, hh:nn") & " IST"', None, F)
s += measure("WB Last Success IST", 'FORMAT(MAX(wb_status[last_successful_check_utc]) + TIME(5, 30, 0), "dd mmm yyyy, hh:nn") & " IST"', None, F)
s += measure("WB PBI Refreshed", 'FORMAT(MAX(wb_status[PBI Refreshed At]), "dd mmm yyyy, hh:nn") & " (this PC)"', None, F)
s += measure("WB Latest Notice Text", 'FORMAT(MAX(wb_status[notices.latest_publication_date]), "dd mmm yyyy")', None, F)
s += measure("WB Latest Award Text", 'FORMAT(MAX(wb_status[awards.latest_signing_date]), "dd mmm yyyy")', None, F)
s += measure("WB FX Text", '"1 USD = Rs " & FORMAT(MAX(wb_status[fx.usd_inr]), "0.00")', None, F)
s += measure("WB FX Source", 'MAX(wb_status[fx.source]) & ", " & FORMAT(MAX(wb_status[fx.date]), "dd mmm yyyy")', None, F)
for nm, col in [("Notices Added", "notices.changes_since_previous_success.added"), ("Notices Changed", "notices.changes_since_previous_success.changed"),
                ("Notices Removed", "notices.changes_since_previous_success.removed"), ("Awards Added", "awards.changes_since_previous_success.added"),
                ("Awards Changed", "awards.changes_since_previous_success.changed"), ("Awards Removed", "awards.changes_since_previous_success.removed")]:
    s += measure(f"WB {nm}", f"MAX(wb_status[{col}]) + 0", "#,0", F)
s += measure("WB Change Summary",
             'IF((MAXX(wb_status, INT(wb_status[initial_load])) = 1), "Initial load: all " & FORMAT(MAX(wb_status[notices.rows]), "#,0") & " notices and " & FORMAT(MAX(wb_status[awards.rows]), "#,0") '
             '& " award rows were loaded for the first time. These are historical records, not new tenders.", '
             '"Since the previous successful check: " & FORMAT([WB Notices Added], "#,0") & " notices added, " & FORMAT([WB Notices Changed], "#,0") & " corrected, " '
             '& FORMAT([WB Notices Removed], "#,0") & " removed; " & FORMAT([WB Awards Added], "#,0") & " award rows added, " & FORMAT([WB Awards Changed], "#,0") '
             '& " corrected, " & FORMAT([WB Awards Removed], "#,0") & " removed.")', None, F)
s += measure("WB Reconcile Notices", 'IF([WB Notices] = MAX(wb_status[notices.rows]), "Match: ", "MISMATCH: ") & FORMAT([WB Notices], "#,0") & " loaded vs " & FORMAT(MAX(wb_status[notices.rows]), "#,0") & " published"', None, F)
s += measure("WB Reconcile Contracts", 'IF([WB Distinct Contracts] = MAX(wb_status[awards.distinct_contracts]), "Match: ", "MISMATCH: ") & FORMAT([WB Distinct Contracts], "#,0") & " loaded vs " & FORMAT(MAX(wb_status[awards.distinct_contracts]), "#,0") & " published"', None, F)
s += measure("WB Reconcile Value", 'IF(ABS([WB Award Value USD] - MAX(wb_status[awards.total_usd])) < 1, "Match: ", "MISMATCH: ") & "$" & FORMAT([WB Award Value USD], "#,0") & " loaded vs $" & FORMAT(MAX(wb_status[awards.total_usd]), "#,0") & " published"', None, F)
s += measure("WB Insight Freshness",
             '[WB Health] & ". Source last checked " & [WB Last Check IST] & "; this report was refreshed " & [WB PBI Refreshed] & ". Latest notice " & [WB Latest Notice Text] & ", latest signed contract " & [WB Latest Award Text] & "."', None, "Insights")
insert_before_partition(T / "wb_status.tmdl", s)

# ---------------------------------------------------------------- new tables
(T / "wb_calendar.tmdl").write_text(f"""table wb_calendar
\tlineageTag: {lt()}
\tdataCategory: Time

\tcolumn Date
\t\tdataType: dateTime
\t\tisKey
\t\tformatString: dd mmm yyyy
\t\tlineageTag: {lt()}
\t\tsummarizeBy: none
\t\tsourceColumn: [Date]

\t\tannotation SummarizationSetBy = Automatic

\tcolumn Year
\t\tdataType: int64
\t\tformatString: 0
\t\tlineageTag: {lt()}
\t\tsummarizeBy: none
\t\tsourceColumn: [Year]

\t\tannotation SummarizationSetBy = Automatic

\tcolumn Month
\t\tdataType: dateTime
\t\tformatString: mmm yyyy
\t\tlineageTag: {lt()}
\t\tsummarizeBy: none
\t\tsourceColumn: [Month]

\t\tannotation SummarizationSetBy = Automatic

\tpartition wb_calendar = calculated
\t\tmode: import
\t\tsource = ADDCOLUMNS(CALENDAR(DATE(2004, 1, 1), DATE(YEAR(TODAY()) + 1, 12, 31)), "Year", YEAR([Date]), "Month", DATE(YEAR([Date]), MONTH([Date]), 1))

\tannotation PBI_Id = {uuid.uuid4().hex}
""", encoding="utf-8")

(T / "wb_projects.tmdl").write_text(f"""table wb_projects
\tlineageTag: {lt()}

\tcolumn project_id
\t\tdataType: string
\t\tisKey
\t\tlineageTag: {lt()}
\t\tsummarizeBy: none
\t\tsourceColumn: project_id

\t\tannotation SummarizationSetBy = Automatic

\tcolumn project_name
\t\tdataType: string
\t\tlineageTag: {lt()}
\t\tsummarizeBy: none
\t\tsourceColumn: project_name

\t\tannotation SummarizationSetBy = Automatic

\tpartition wb_projects = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    A = Table.SelectColumns(wb_awards, {{"project_id", "project_name"}}),
\t\t\t\t    G = Table.Group(A, {{"project_id"}}, {{{{"project_name", each List.Max([project_name]), type text}}}}),
\t\t\t\t    N = Table.Distinct(Table.SelectColumns(wb_notices, {{"project_id"}})),
\t\t\t\t    Ids = List.Buffer(G[project_id]),
\t\t\t\t    Missing = Table.SelectRows(N, each [project_id] <> null and [project_id] <> "" and not List.Contains(Ids, [project_id])),
\t\t\t\t    Named = Table.AddColumn(Missing, "project_name", each "Project " & [project_id] & " (notices only)", type text),
\t\t\t\t    All = Table.Combine({{G, Named}}),
\t\t\t\t    Typed = Table.TransformColumnTypes(All, {{{{"project_id", type text}}, {{"project_name", type text}}}})
\t\t\t\tin
\t\t\t\t    Typed

\tannotation PBI_ResultType = Table
""", encoding="utf-8")

m = (ROOT / "model.tmdl").read_text(encoding="utf-8")
if "ref table wb_calendar" not in m:
    m = m.replace("ref table wb_status\n", "ref table wb_status\nref table wb_calendar\nref table wb_projects\n", 1)
    m = m.replace('"wb_status"]', '"wb_status","wb_projects"]')
    (ROOT / "model.tmdl").write_text(m, encoding="utf-8")

r = (ROOT / "relationships.tmdl").read_text(encoding="utf-8")
r += f"""
relationship {lt()}
\tfromColumn: wb_awards.contract_signing_date
\ttoColumn: wb_calendar.Date

relationship {lt()}
\tfromColumn: wb_notices.publication_date
\ttoColumn: wb_calendar.Date

relationship {lt()}
\tfromColumn: wb_awards.project_id
\ttoColumn: wb_projects.project_id

relationship {lt()}
\tfromColumn: wb_notices.project_id
\ttoColumn: wb_projects.project_id
"""
(ROOT / "relationships.tmdl").write_text(r, encoding="utf-8")
print("model patched")
