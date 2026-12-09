"""Create the Live edition model: World Bank tables in DirectQuery on the local PostgreSQL views.
Run on a COPY of the PBIP (pbip_live/). Calculated columns move into the SQL views (local/schema.sql)."""
import re, sys
from pathlib import Path
T = Path(sys.argv[1]) / "tables"
VIEWS = {"wb_notices": "v_notices", "wb_awards": "v_awards", "wb_status": "v_status", "wb_projects": "v_projects"}
for t, v in VIEWS.items():
    p = T / f"{t}.tmdl"; s = p.read_text(encoding="utf-8")
    # calculated columns -> source columns (the view provides them under the same name)
    def conv(m):
        name = m.group(1)
        return f"\tcolumn '{name}'\n\t\tsourceColumn: {name}\n"
    s, n = re.subn(r"^\tcolumn '([^']+)' = [^\n]*\n", conv, s, flags=re.M)
    # partition -> DirectQuery
    i = s.index(f"\tpartition {t} = m"); j = s.find("\n\tannotation", i); j = len(s) if j < 0 else j
    part = (f"\tpartition {t} = m\n\t\tmode: directQuery\n\t\tsource =\n"
            "\t\t\t\tlet\n"
            "\t\t\t\t    Source = PostgreSQL.Database(\"localhost:5432\", \"ipm\"),\n"
            f"\t\t\t\t    View = Source{{[Schema=\"public\", Item=\"{v}\"]}}[Data]\n"
            "\t\t\t\tin\n\t\t\t\t    View\n\n")
    s = s[:i] + part + s[j + 1:]
    p.write_text(s, encoding="utf-8"); print(t, "calc->source:", n)

# DirectQuery tables cannot use auto date/time (datePartOnly) relationships: drop them, their
# variations on the WB columns and the LocalDateTable tables they pointed to.
D = Path(sys.argv[1]); R = D / "relationships.tmdl"
blocks = re.split(r"\n(?=relationship )", R.read_text(encoding="utf-8"))
drop_tables = set()
keep = []
for b in blocks:
    m = re.search(r"fromColumn: (wb_\w+)\.", b); to = re.search(r"toColumn: (LocalDateTable_[\w-]+)\.", b)
    if m and to:
        drop_tables.add(to.group(1)); continue
    keep.append(b)
R.write_text("\n".join(keep), encoding="utf-8")
for t in VIEWS:
    p = T / f"{t}.tmdl"; s = p.read_text(encoding="utf-8")
    s = re.sub(r"\n\t\tvariation Variation\n(?:\t\t\t.*\n)+", "\n", s)
    p.write_text(s, encoding="utf-8")
M = D / "model.tmdl"; ms = M.read_text(encoding="utf-8")
for lt in drop_tables:
    f = T / f"{lt}.tmdl"
    if f.exists():
        gone = D.parent.parent / "_removed_autodate"; gone.mkdir(exist_ok=True); f.rename(gone / f.name)
    ms = ms.replace(f"ref table {lt}\n", "")
M.write_text(ms, encoding="utf-8")
print("dropped auto-date tables:", len(drop_tables))
