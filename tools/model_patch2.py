"""Second model pass: exact-number text measures for KPI cards and short date formats."""
import re, sys, uuid
from pathlib import Path
T = Path(sys.argv[1]) / "tables"
TXT = {
    "wb_notices": [("WB Notices", "#,0"), ("WB Open Opportunities", "#,0"), ("WB Closing 7 Days", "#,0"),
                   ("WB Closing 30 Days", "#,0"), ("WB Opportunities Last 30 Days", "#,0")],
    "wb_awards": [("WB Distinct Contracts", "#,0"), ("WB Award Records", "#,0"), ("WB Unique Suppliers", "#,0"),
                  ("WB Avg Contract Value USD", "$#,0"), ("WB Median Contract Value USD", "$#,0"),
                  ("WB Projects Dominant Supplier", "#,0"), ("WB Repeat Supplier Pairs", "#,0")],
    "wb_status": [(f"WB {x}", "#,0") for x in ["Notices Added", "Notices Changed", "Notices Removed",
                                              "Awards Added", "Awards Changed", "Awards Removed"]],
}
for t, items in TXT.items():
    p = T / f"{t}.tmdl"; s = p.read_text(encoding="utf-8")
    if " Txt' =" in s:
        print(t, "already done"); continue
    block = "".join(f"\tmeasure '{m} Txt' = FORMAT([{m}], \"{f}\")\n\t\tdisplayFolder: KPI text\n\t\tlineageTag: {uuid.uuid4()}\n\n" for m, f in items)
    i = re.search(r"^\tpartition ", s, re.M).start()
    s = s[:i] + block + s[i:]
    for c in ["publication_date", "deadline_date", "contract_signing_date"]:
        s = re.sub(rf"(\tcolumn {c}\n\t\tdataType: dateTime\n\t\tformatString: )Long Date", r"\1dd mmm yyyy", s)
    p.write_text(s, encoding="utf-8")
    print(t, "ok")
