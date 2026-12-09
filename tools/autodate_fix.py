"""Remove auto date/time tables for awards_clean (contract_date, month).
On a fresh clone awards_clean loads privacy-safe aggregates without dates, and the auto-date
calculated table Calendar(MIN(date), MAX(date)) then fails. No visual uses these hierarchies."""
import re, sys
from pathlib import Path
D = Path(sys.argv[1]); T = D / "tables"; R = D / "relationships.tmdl"
blocks = re.split(r"\n(?=relationship )", R.read_text(encoding="utf-8"))
drop = set(); keep = []
for b in blocks:
    f = re.search(r"fromColumn: awards_clean\.", b); to = re.search(r"toColumn: (LocalDateTable_[\w-]+)\.", b)
    if f and to: drop.add(to.group(1)); continue
    keep.append(b)
R.write_text("\n".join(keep), encoding="utf-8")
p = T / "awards_clean.tmdl"; s = p.read_text(encoding="utf-8")
s = re.sub(r"\n\t\tvariation Variation\n(?:\t\t\t.*\n)+", "\n", s); p.write_text(s, encoding="utf-8")
M = D / "model.tmdl"; ms = M.read_text(encoding="utf-8")
for lt in drop:
    f = T / f"{lt}.tmdl"
    if f.exists():
        gone = D.parent.parent / "_removed_autodate"; gone.mkdir(exist_ok=True); f.rename(gone / f.name)
    ms = ms.replace(f"ref table {lt}\n", "")
M.write_text(ms, encoding="utf-8"); print("dropped", sorted(drop))
