"""Fifth pass: short-line insight text (<=55 chars a line) + per-line measures for single-line card rendering."""
import re, sys
from pathlib import Path
T = Path(sys.argv[1]) / "tables"
BR = ' & UNICHAR(10) & '
TEXT = {
 "wb_notices": {
  "WB Insight Opportunities": 'VAR o = [WB Open Opportunities] VAR c7 = [WB Closing 7 Days] VAR nd = CALCULATE(MIN(wb_notices[deadline_date]), wb_notices[Is Bid Opportunity] = TRUE(), wb_notices[Days Remaining] >= 0) RETURN IF(o = 0, "No bid invitation has a future deadline today."' + BR + '"New ones appear after the next daily check.", FORMAT(o, "0") & " bid invitations potentially open; " & FORMAT(c7, "0") & " close in 7 days."' + BR + '"Next deadline: " & FORMAT(nd, "dd mmm yyyy") & "."' + BR + '"Confirm status on the official notice.")',
  "WB Insight Activity": 'VAR a = [WB Notices Last 30 Days] VAR b = [WB Notices Prev 30 Days] RETURN FORMAT(a, "#,0") & " notices published in the last 30 days,"' + BR + 'IF(b = 0, "none in the 30 days before.", IF(a >= b, "up ", "down ") & FORMAT(ABS(DIVIDE(a - b, b)), "0%") & " on the previous 30 days (" & FORMAT(b, "#,0") & ").")' + BR + '"Most are award notices, not new bid invitations."',
 },
 "wb_awards": {
  "WB Insight Awards": '"Last 12 months: " & FORMAT([WB Contracts Last 12M], "#,0") & " contracts, $" & FORMAT([WB Value Last 12M USD M], "#,0.0") & " M signed."' + BR + '"Direct selection " & FORMAT([WB Direct Share Last 12M], "0.0%") & " vs " & FORMAT(CALCULATE([WB Direct Selection Share], REMOVEFILTERS(wb_calendar)), "0.0%") & " across all years."' + BR + '"Recent months fill in as late awards are reported."',
  "WB Insight Concentration": 'FORMAT([WB Projects Dominant Supplier], "0") & " of " & FORMAT([WB Projects Assessed], "0") & " projects with 20+ contracts have one supplier"' + BR + '"holding at least half of the awarded value."' + BR + '"A prompt for market review, not a conclusion."',
 },
 "wb_status": {
  "WB Insight Freshness": '[WB Health]' + BR + '"Source checked " & [WB Last Check IST] & "."' + BR + '"Latest notice " & [WB Latest Notice Text] & "; contract " & [WB Latest Award Text] & "."',
  "WB Change Summary": 'IF((MAXX(wb_status, INT(wb_status[initial_load])) = 1), "Initial load: " & FORMAT(MAX(wb_status[notices.rows]), "#,0") & " notices and " & FORMAT(MAX(wb_status[awards.rows]), "#,0") & " award rows loaded for the first time."' + BR + '"These are historical records, not new tenders.", "Notices: " & FORMAT([WB Notices Added], "#,0") & " added, " & FORMAT([WB Notices Changed], "#,0") & " corrected, " & FORMAT([WB Notices Removed], "#,0") & " removed since the previous successful check."' + BR + '"Award rows: " & FORMAT([WB Awards Added], "#,0") & " added, " & FORMAT([WB Awards Changed], "#,0") & " corrected, " & FORMAT([WB Awards Removed], "#,0") & " removed.")',
 },
}
for t, ms in TEXT.items():
    p = T / f"{t}.tmdl"; s = p.read_text(encoding="utf-8")
    for name, expr in ms.items():
        pat = re.compile(rf"^(\tmeasure '{re.escape(name)}' = ).*$", re.M)
        assert pat.search(s), name
        s = pat.sub(lambda m: m.group(1) + expr, s, count=1)
        block = ""
        for i in (1, 2, 3):
            ln = f"{name} L{i}"
            if f"measure '{ln}'" in s:
                continue
            block += f"\tmeasure '{ln}' = PATHITEM(SUBSTITUTE([{name}], UNICHAR(10), \"|\"), {i})\n\t\tdisplayFolder: Insight Lines\n\n"
        if block:
            i = s.index("\tpartition ")
            s = s[:i] + block + s[i:]
    p.write_text(s, encoding="utf-8")
print("ok")
