"""Generate docs/DAX_CATALOGUE.md and docs/DATA_DICTIONARY.md from the PBIP TMDL (WB tables only)."""
import re, sys
from pathlib import Path
defn = Path(sys.argv[1]); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
WB = ["wb_notices", "wb_awards", "wb_status", "wb_calendar", "wb_projects"]
def blocks(text, kind):
    # yields (name, header_line_expr, body_lines)
    lines = text.splitlines(); i = 0
    while i < len(lines):
        m = re.match(rf"^\t{kind} ('([^']+)'|(\S+))(?: = (.*))?$", lines[i])
        if m:
            name = m.group(2) or m.group(3); expr = m.group(4) or ""; body = []; i += 1
            while i < len(lines) and (lines[i].startswith("\t\t") or lines[i].strip() == ""):
                body.append(lines[i]); i += 1
            yield name, expr, body
        else:
            i += 1
cat = ["# DAX catalogue (World Bank live pages)", "",
       "Generated from the PBIP semantic model (`tools/make_catalogue.py`). CPPP historical measures are unchanged and not listed.", ""]
dd = ["# Data dictionary (World Bank live tables)", "",
      "Generated from the PBIP semantic model. Source columns come from World Bank Finances One; calculated columns are marked.", ""]
nm = nc = 0
for t in WB:
    s = (defn / "tables" / f"{t}.tmdl").read_text(encoding="utf-8")
    ms = list(blocks(s, "measure"))
    if ms:
        cat += [f"## {t}", "", "| Measure | Folder | Format | Expression |", "|---|---|---|---|"]
        for n, e, b in ms:
            body = "\n".join(b)
            fold = re.search(r"displayFolder: (.*)", body); fmt = re.search(r"formatString: (.*)", body)
            if not e.strip():
                e = " ".join(l.strip() for l in b if l.strip() and not re.match(r"\s*(displayFolder|formatString|lineageTag|annotation|dataType|isHidden)", l))
            e = e.replace("|", "\\|").replace("\n", " ")
            cat.append(f"| {n} | {fold.group(1).strip() if fold else ''} | `{fmt.group(1).strip() if fmt else ''}` | `{e[:600]}` |"); nm += 1
        cat.append("")
    cs = list(blocks(s, "column"))
    dd += [f"## {t}", "", "| Column | Type | Kind | Definition / note |", "|---|---|---|---|"]
    for n, e, b in cs:
        body = "\n".join(b); ty = re.search(r"dataType: (\S+)", body)
        kind = "calculated" if e.strip() else "source"
        note = e.replace("|", "\\|")[:300] if e else ""
        dd.append(f"| {n} | {ty.group(1) if ty else ''} | {kind} | `{note}` |" if note else f"| {n} | {ty.group(1) if ty else ''} | {kind} | |"); nc += 1
    dd.append("")
(out / "DAX_CATALOGUE.md").write_text("\n".join(cat) + f"\n_Total: {nm} measures._\n", encoding="utf-8")
(out / "DATA_DICTIONARY.md").write_text("\n".join(dd) + f"\n_Total: {nc} columns._\n", encoding="utf-8")
print(nm, "measures", nc, "columns")
