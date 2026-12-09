"""Make the PBIP portable:
1. CPPP snapshot queries read from a Power Query parameter CPPP_DataFolder (no machine-specific path) and
   return an empty table with the right columns when the folder is absent, so the model opens anywhere.
2. 'PBI Refreshed At' comes from Power Query (DateTime.LocalNow at refresh), not a NOW() calculated column
   that also changes when the file is merely opened.
3. GitHub raw URLs use the canonical lower-case repository name.
"""
import re, sys
from pathlib import Path
D = Path(sys.argv[1]); T = D / "tables"
CPPP = ["awards_clean", "bid_distribution", "bidder_groups", "monthly_trend", "org_metrics", "supplier_org_pairs"]
MTYPE = {"string": "text", "int64": "Int64.Type", "double": "number", "decimal": "Currency.Type",
         "dateTime": "date", "boolean": "logical"}
for t in CPPP:
    p = T / f"{t}.tmdl"; s = p.read_text(encoding="utf-8")
    if "CPPP_DataFolder" in s:
        continue
    cols = []
    for m in re.finditer(r"^\tcolumn ('([^']+)'|(\S+))\n((?:\t\t.*\n|\n)*?)(?=^\t\S|\Z)", s, re.M):
        name = m.group(2) or m.group(3); body = m.group(4)
        if " = " in m.group(0).splitlines()[0]:
            continue
        ty = re.search(r"dataType: (\S+)", body); src = re.search(r"sourceColumn: (.*)", body)
        if src:
            cols.append((src.group(1).strip(), MTYPE.get(ty.group(1), "any")))
    schema = ", ".join(f'#"{c}" = {ty}' for c, ty in cols)
    m = re.search(r'File\.Contents\("([^"]+)\\([^\\"]+\.csv)"\)', s)
    assert m, t
    fname = m.group(2)
    s = s.replace(m.group(0), f'File.Contents(Path)')
    # wrap the let ... in ... block of the partition
    i = s.index("\t\tsource =\n"); j = s.index("\n\n", i)
    block = s[i:j].splitlines()
    head, body = block[0], block[1:]
    ind = "\t\t\t\t"
    inner = [ind + "    " + l[len(ind):] if l.startswith(ind) else l for l in body]
    new = [head, ind + "let",
           ind + f'    Path = CPPP_DataFolder & "\\{fname}",',
           ind + "    Available = (try Binary.Length(File.Contents(Path)) otherwise 0) > 0,",
           ind + f"    Empty = #table(type table [{schema}], {{}}),",
           ind + "    Loaded = if not Available then Empty else",
           *["    " + l for l in inner],
           ind + "in",
           ind + "    Loaded"]
    s = s[:i] + "\n".join(new) + s[j:]
    p.write_text(s, encoding="utf-8")
    print("patched", t, len(cols), "cols")
# parameter expression
e = D / "expressions.tmdl"
if not e.exists():
    e.write_text('expression CPPP_DataFolder = "C:\\procurement-competition\\data" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n'
                 '\tlineageTag: 7c1b0c62-4f7e-4d47-9a51-3c0a5e1d2b41\n'
                 '\tqueryGroup: Parameters\n\n'
                 '\tannotation PBI_ResultType = Text\n', encoding="utf-8")
m = D / "model.tmdl"; ms = m.read_text(encoding="utf-8")
if "queryGroup Parameters" not in ms and "ref expression" not in ms:
    ms = ms.replace("ref cultureInfo en-US", "queryGroup Parameters\n\n\tannotation PBI_QueryGroupOrder = 0\n\nref cultureInfo en-US")
    m.write_text(ms, encoding="utf-8")
# PBI refreshed at from Power Query
p = T / "wb_status.tmdl"; s = p.read_text(encoding="utf-8")
if "pbi_refreshed_at" not in s:
    s = s.replace("\t\t\t\tin\n\t\t\t\t    #\"Changed Type\"",
                  "\t\t\t\t    #\"Added refresh time\" = Table.AddColumn(#\"Changed Type\", \"pbi_refreshed_at\", each DateTime.LocalNow(), type datetime)\n"
                  "\t\t\t\tin\n\t\t\t\t    #\"Added refresh time\"")
    s = s.replace("\t\t\t\t})\n\t\t\t\t    #\"Added refresh time\"", "\t\t\t\t}),\n\t\t\t\t    #\"Added refresh time\"")
    s = s.replace("\tcolumn 'PBI Refreshed At' = NOW()\n\t\tdataType: dateTime\n\t\tformatString: General Date\n",
                  "\tcolumn 'PBI Refreshed At'\n\t\tdataType: dateTime\n\t\tformatString: General Date\n\t\tsummarizeBy: none\n\t\tsourceColumn: pbi_refreshed_at\n")
    assert "sourceColumn: pbi_refreshed_at" in s and "#\"Added refresh time\" = " in s
    p.write_text(s, encoding="utf-8")
    print("patched wb_status refresh time")
for f in T.glob("wb_*.tmdl"):
    s = f.read_text(encoding="utf-8")
    if "India-Procurement-Live" in s:
        f.write_text(s.replace("Sanjayrajan11/India-Procurement-Live", "Sanjayrajan11/india-procurement-live"), encoding="utf-8")
        print("url fixed", f.name)
