"""Third model pass: guarded measures so the concentration table lists only projects with 20+ contracts."""
import re, sys, uuid
from pathlib import Path
p = Path(sys.argv[1]) / "tables" / "wb_awards.tmdl"; s = p.read_text(encoding="utf-8")
if "If 20+'" in s and "WB HHI If 20+" in s:
    raise SystemExit("already done")
ms = [("WB Suppliers If 20+", "IF([WB Distinct Contracts] >= 20, [WB Unique Suppliers])", "#,0"),
      ("WB Top Share If 20+", "IF([WB Distinct Contracts] >= 20, [WB Top Supplier Share])", "0.0%"),
      ("WB HHI If 20+", "IF([WB Distinct Contracts] >= 20, [WB Supplier HHI])", "0.00"),
      ("WB Direct If 20+", "IF([WB Distinct Contracts] >= 20, [WB Direct Selection Share])", "0.0%"),
      ("WB Value If 20+", "IF([WB Distinct Contracts] >= 20, [WB Award Value USD M])", "#,0.0")]
block = "".join(f"\tmeasure '{n}' = {e}\n\t\tformatString: {f}\n\t\tdisplayFolder: Awards\n\t\tlineageTag: {uuid.uuid4()}\n\n" for n, e, f in ms)
i = re.search(r"^\tpartition ", s, re.M).start()
p.write_text(s[:i] + block + s[i:], encoding="utf-8"); print("ok")
