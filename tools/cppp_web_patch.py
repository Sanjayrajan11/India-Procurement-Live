"""CPPP portability v2: the four name-free CPPP tables fall back to public snapshot CSVs in this repository
(cppp_snapshot/) when CPPP_DataFolder does not contain the file. Award-level tables (awards_clean,
supplier_org_pairs) stay local-only because they contain winner names.
Also drops the fixed Columns=N option and selects the expected columns (missing ones become null),
so the public files (which omit name columns) load with the same schema."""
import re, sys
from pathlib import Path
T = Path(sys.argv[1]) / "tables"
BASE = "https://raw.githubusercontent.com/Sanjayrajan11/india-procurement-live/main/cppp_snapshot/"
for t in ["bid_distribution", "monthly_trend", "org_metrics", "bidder_groups"]:
    p = T / f"{t}.tmdl"; s = p.read_text(encoding="utf-8")
    if "cppp_snapshot" in s:
        print("already", t); continue
    m = re.search(r'Path = CPPP_DataFolder & "\\([^"]+)",', s); assert m, t
    fname = m.group(1)
    s = s.replace('\t\t\t\t    Loaded = if not Available then Empty else\n',
                  f'\t\t\t\t    Url = "{BASE}{fname}",\n'
                  '\t\t\t\t    Bin = if Available then File.Contents(Path) else (try Binary.Buffer(Web.Contents(Url)) otherwise null),\n'
                  '\t\t\t\t    Loaded = if Bin = null then Empty else\n')
    s = re.sub(r'Csv\.Document\(File\.Contents\(Path\),\[Delimiter=",", Columns=\d+, ', 'Csv.Document(Bin,[Delimiter=",", ', s)
    ct = re.search(r'#"Changed Type" = Table\.TransformColumnTypes\(#"Promoted Headers",(\{\{.*?\}\})\)', s)
    assert ct, t
    cols = re.findall(r'\{"([^"]+)",', ct.group(1))
    sel = "{" + ", ".join(f'"{c}"' for c in cols) + "}"
    s = s.replace('#"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",',
                  f'#"Changed Type" = Table.TransformColumnTypes(Table.SelectColumns(#"Promoted Headers", {sel}, MissingField.UseNull),', 1)
    assert "Csv.Document(Bin" in s and "MissingField.UseNull" in s, t
    p.write_text(s, encoding="utf-8"); print("patched", t, len(cols), "cols")
