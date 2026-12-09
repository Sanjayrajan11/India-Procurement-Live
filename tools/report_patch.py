"""Builds the four World Bank pages in the PBIR report definition.

Usage: python report_patch.py <Report folder> <folder with bg_*.png and wb_layout.json>
Pages are regenerated from scratch each run (their folders are replaced), existing CPPP pages
are only renamed, given the new backgrounds and a taller navigator.
"""
import json, shutil, sys, uuid
from pathlib import Path

REP = Path(sys.argv[1]); ASSET = Path(sys.argv[2])
DEF = REP / "definition"; PAGES = DEF / "pages"; RES = REP / "StaticResources" / "RegisteredResources"
L = json.loads((ASSET / "wb_layout.json").read_text())
VS = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.15.0/schema.json"
PS = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"
NAV_H = 330

def lit(v):
    return {"expr": {"Literal": {"Value": v}}}

def col(t, c):
    return {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}

def mea(t, m):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": t}}, "Property": m}}

def proj(field, name=None, active=False):
    k = field["Column"] if "Column" in field else field["Measure"]
    ref = f'{k["Expression"]["SourceRef"]["Entity"]}.{k["Property"]}'
    p = {"field": field, "queryRef": ref, "nativeQueryRef": name or k["Property"]}
    if name:
        p["displayName"] = name
    if active:
        p["active"] = True
    return p

def solid(hex_):
    return {"solid": {"color": lit(f"'{hex_}'")}}

Z = [1000]
def container(page_dir, vtype, x, y, w, h, query=None, objects=None, vco=None, sort=None):
    name = uuid.uuid4().hex[:20]
    Z[0] += 100
    v = {"visualType": vtype}
    if query:
        v["query"] = {"queryState": query}
        if sort:
            v["query"]["sortDefinition"] = {"sort": sort, "isDefaultSort": True}
    if objects:
        v["objects"] = objects
    if vco:
        v["visualContainerObjects"] = vco
    v["drillFilterOtherVisuals"] = True
    doc = {"$schema": VS, "name": name,
           "position": {"x": x, "y": y, "z": Z[0], "height": h, "width": w, "tabOrder": Z[0]}, "visual": v}
    d = page_dir / "visuals" / name
    d.mkdir(parents=True)
    (d / "visual.json").write_text(json.dumps(doc, indent=2), encoding="utf-8")
    return name

NO_BG = {"background": [{"properties": {"show": lit("false")}}],
         "border": [{"properties": {"show": lit("false")}}],
         "dropShadow": [{"properties": {"show": lit("false")}}],
         "title": [{"properties": {"show": lit("false")}}]}

def card(pd, box, table, measure, size=20, color=None, color_measure=None, wrap=False, bold=True):
    value = {"fontSize": lit(f"{size}D"), "bold": lit("true" if bold else "false")}
    if color:
        value["fontColor"] = solid(color)
    if color_measure:
        value["fontColor"] = {"solid": {"color": {"expr": mea(*color_measure)}}}
    objs = {"label": [{"properties": {"show": lit("false")}, "selector": {"id": "default"}}],
            "value": [{"properties": value, "selector": {"id": "default"}}],
            "outline": [{"properties": {"show": lit("false")}, "selector": {"id": "default"}}],
            "fillCustom": [{"properties": {"show": lit("false")}}],
            "padding": [{"properties": {"paddingIndividual": lit("false"), "paddingUniform": lit("2L")}, "selector": {"id": "default"}}]}
    return container(pd, "cardVisual", box[0], box[1], box[2], box[3],
                     {"Data": {"projections": [proj(mea(table, measure))]}}, objs, NO_BG)

def chart(pd, vtype, box, cat, values, series=None, sort=None, labels=True, legend=False):
    x0, y0, x1, y1 = box
    q = {"Category": {"projections": [proj(cat, active=True)]},
         "Y": {"projections": [proj(f, n) for f, n in values]}}
    if series:
        q["Series"] = {"projections": [proj(series)]}
    objs = {"labels": [{"properties": {"show": lit("true" if labels else "false"), "fontSize": lit("10D"), "labelDisplayUnits": lit("1D"), "labelPrecision": lit("0L")}}],
            "valueAxis": [{"properties": {"show": lit("false"), "showAxisTitle": lit("false"), "gridlineShow": lit("false")}}],
            "categoryAxis": [{"properties": {"showAxisTitle": lit("false"), "fontSize": lit("11D")}}],
            "legend": [{"properties": {"show": lit("true" if legend else "false"), "position": lit("'Top'")}}]}
    return container(pd, vtype, x0, y0, x1 - x0, y1 - y0, q, objs, NO_BG, sort)

def table(pd, box, fields, sort=None, widths=None, url_icon=True, font=11):
    x0, y0, x1, y1 = box
    objs = {"values": [{"properties": {"fontSize": lit(f"{font}D"), "urlIcon": lit("true" if url_icon else "false")}}],
            "columnHeaders": [{"properties": {"fontSize": lit(f"{font}D"), "wordWrap": lit("true")}}]}
    projs = [proj(f, n) for f, n in fields]
    if widths:
        objs["columnWidth"] = [{"properties": {"value": lit(f"{w}D")}, "selector": {"metadata": p["queryRef"]}}
                               for p, w in zip(projs, widths) if w]
    return container(pd, "tableEx", x0, y0, x1 - x0, y1 - y0, {"Values": {"projections": projs}}, objs, NO_BG, sort)

def textbox(pd, box, text, color, size=10, bold=True):
    x, y, w, h = box
    run = {"value": text, "textStyle": {"fontSize": f"{size}pt", "color": color.strip("'")}}
    if bold:
        run["textStyle"]["fontWeight"] = "bold"
    objs = {"general": [{"properties": {"paragraphs": [{"textRuns": [run]}]}}]}
    return container(pd, "textbox", x, y, w, h, None, objs, NO_BG)

def note(pd, box, table_, measure, header, dark=True, font=12, lines=1):
    """Dynamic text: static header textbox + one single-line card per text line (cards do not wrap)."""
    x, y, w, h = box
    fg, hd = ("#E2E8F0", "#FBBF24") if dark else ("#17233C", "#3454D1")
    textbox(pd, (x, y, w, 22), header, hd, 9)
    lh = (h - 22) / lines
    for i in range(lines):
        m = measure if lines == 1 else f"{measure} L{i + 1}"
        card(pd, (x, y + 22 + i * lh, w, lh), table_, m, font, fg, bold=False)

def slicer(pd, box, field, title):
    x, y, w, h = box
    objs = {"data": [{"properties": {"mode": lit("'Dropdown'")}}],
            "header": [{"properties": {"show": lit("true"), "fontSize": lit("11D")}}]}
    vco = dict(NO_BG)
    return container(pd, "slicer", x, y, w, h, {"Values": {"projections": [proj(field, title)]}}, objs, vco)

def navigator(pd):
    src = PAGES / "8a055fd63b49a659dbfd" / "visuals" / "84c1a442c694b511830c" / "visual.json"
    nav = json.loads(src.read_text(encoding="utf-8"))
    name = uuid.uuid4().hex[:20]
    nav["name"] = name
    nav["position"]["height"] = NAV_H
    d = pd / "visuals" / name
    d.mkdir(parents=True)
    (d / "visual.json").write_text(json.dumps(nav, indent=2), encoding="utf-8")

def register_image(fname):
    shutil.copy(ASSET / fname, RES / fname)
    rj = DEF / "report.json"
    r = json.loads(rj.read_text(encoding="utf-8"))
    for pkg in r["resourcePackages"]:
        if pkg["name"] == "RegisteredResources" and not any(i["name"] == fname for i in pkg["items"]):
            pkg["items"].append({"name": fname, "path": fname, "type": "Image"})
    rj.write_text(json.dumps(r, indent=2), encoding="utf-8")

def bg(fname):
    return {"background": [{"properties": {"image": {"image": {
        "name": lit(f"'{fname}'"),
        "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": fname}}},
        "scaling": lit("'Normal'")}}, "transparency": lit("0D")}}]}

def new_page(pid, display, image):
    pd = PAGES / pid
    if (pd / "visuals").exists() and any((pd / "visuals").iterdir()):
        trash = REP.parent.parent / "_to_delete" / f"{pid}_{uuid.uuid4().hex[:6]}"
        trash.parent.mkdir(parents=True, exist_ok=True)
        (pd / "visuals").rename(trash)
    (pd / "visuals").mkdir(parents=True, exist_ok=True)
    register_image(image)
    (pd / "page.json").write_text(json.dumps({"$schema": PS, "name": pid, "displayName": display,
        "displayOption": "FitToPage", "height": 1080, "width": 1920, "objects": bg(image)}, indent=2), encoding="utf-8")
    navigator(pd)
    return pd

def kbox(k, dy=0, h=None):
    return (k["x"], k["y"] - 12 + dy, k["w"], h or 50)

N, A, S = "wb_notices", "wb_awards", "wb_status"

# ================================================================ LIVE MONITOR
lv = L["live"]; pd = new_page("5c38d998415404b5b39d", "WB Live Monitor", "bg_wb_live.png")
k = lv["kpis"]
card(pd, kbox(k[0]), N, "WB Notices Txt")
card(pd, kbox(k[1]), A, "WB Distinct Contracts Txt")
card(pd, kbox(k[2]), A, "WB Award Records Txt")
card(pd, kbox(k[3], 4, 40), A, "WB Award Value USD Text", 18)
card(pd, (k[3]["x"] - 52, k[3]["y"] + 38, k[3]["w"] + 60, 30), A, "WB INR Equivalent Text", 10, "#64748B", bold=False)
card(pd, kbox(k[4]), N, "WB Open Opportunities Txt")
card(pd, kbox(k[5]), S, "WB Health Short", 18, color_measure=(S, "WB Health Color"))
chart(pd, "columnChart", lv["a"], col("wb_calendar", "Month"), [(mea(N, "WB Notices 36M"), "Notices")],
      series=col(N, "notice_type"), labels=False, legend=True,
      sort=[{"field": col("wb_calendar", "Month"), "direction": "Ascending"}])
chart(pd, "clusteredColumnChart", lv["b"], col("wb_calendar", "Year"), [(mea(A, "WB Award Value USD M"), "USD million")],
      sort=[{"field": col("wb_calendar", "Year"), "direction": "Ascending"}])
table(pd, lv["c"], [(col(N, "Notice Title"), "Opportunity"), (col("wb_projects", "project_name"), "Project"),
                    (col(N, "procurement_category"), "Category"), (col(N, "publication_date"), "Published"),
                    (col(N, "deadline_date"), "Deadline"), (mea(N, "WB Days Left Open"), "Days left"),
                    (col(N, "Opportunity Status"), "Status"), (col(N, "url"), "Link")],
      sort=[{"field": col(N, "deadline_date"), "direction": "Ascending"}],
      widths=[300, 190, 100, 90, 90, 60, 110, 50])
ix, iy, iw, ih = lv["insights"]
for j, (t_, m_, h_) in enumerate([(N, "WB Insight Opportunities", "OPPORTUNITIES"), (N, "WB Insight Activity", "NOTICE ACTIVITY"),
                                   (A, "WB Insight Awards", "CONTRACT AWARDS"), (S, "WB Insight Freshness", "DATA FRESHNESS")]):
    note(pd, (ix, iy + j * 84, iw, 82), t_, m_, h_, font=10, lines=3)

# ================================================================ OPPORTUNITIES
op = L["opp"]; pd = new_page("a1b2c3d4e5f60718293a", "WB Opportunities", "bg_wb_opp.png")
k = op["kpis"]
card(pd, kbox(k[0]), N, "WB Open Opportunities Txt")
card(pd, kbox(k[1]), N, "WB Closing 7 Days Txt", color="#DC2626")
card(pd, kbox(k[2]), N, "WB Closing 30 Days Txt", color="#B45309")
card(pd, kbox(k[3]), N, "WB Opportunities Last 30 Days Txt")
card(pd, kbox(k[4]), N, "WB Notices 30D Change")
chart(pd, "clusteredBarChart", op["a"], col(N, "procurement_category"), [(mea(N, "WB Opportunities 12M"), "Bid invitations")],
      sort=[{"field": mea(N, "WB Opportunities 12M"), "direction": "Descending"}])
chart(pd, "clusteredBarChart", op["b"], col(N, "Primary Sector"), [(mea(N, "WB Opportunities 12M"), "Bid invitations")],
      sort=[{"field": mea(N, "WB Opportunities 12M"), "direction": "Descending"}])
cx0, cy0, cx1, cy1 = op["c"]
for j, (f, t) in enumerate([(col(N, "Opportunity Status"), "Opportunity status"), (col(N, "notice_type"), "Notice type"),
                            (col(N, "procurement_category"), "Procurement category"), (col("wb_projects", "project_name"), "Project")]):
    slicer(pd, (cx0, cy0 + j * 60, cx1 - cx0, 56), f, t)
table(pd, op["d"], [(col(N, "Notice Title"), "Opportunity"), (col("wb_projects", "project_name"), "Project"),
                    (col(N, "notice_type"), "Notice type"), (col(N, "procurement_category"), "Category"),
                    (col(N, "Primary Sector"), "Sector"), (col(N, "publication_date"), "Published"),
                    (col(N, "deadline_date"), "Deadline"), (mea(N, "WB Days Left"), "Days left"),
                    (col(N, "Opportunity Status"), "Status"), (col(N, "url"), "Link")],
      sort=[{"field": col(N, "deadline_date"), "direction": "Descending"}],
      widths=[420, 230, 150, 110, 170, 90, 90, 70, 140, 50])

# ================================================================ SUPPLIERS
sp = L["sup"]; pd = new_page("b2c3d4e5f6071829304b", "WB Suppliers & Market", "bg_wb_sup.png")
k = sp["kpis"]
card(pd, kbox(k[0]), A, "WB Unique Suppliers Txt")
card(pd, kbox(k[1]), A, "WB Avg Contract Value USD Txt", 18)
card(pd, kbox(k[2]), A, "WB Median Contract Value USD Txt", 18)
card(pd, kbox(k[3]), A, "WB Direct Selection Share")
card(pd, kbox(k[4]), A, "WB Projects Dominant Supplier Txt")
card(pd, kbox(k[5]), A, "WB Repeat Supplier Pairs Txt")
table(pd, sp["a"], [(col(A, "supplier"), "Supplier"), (mea(A, "WB Distinct Contracts"), "Contracts"),
                    (mea(A, "WB Award Value USD M"), "Value (USD M)"), (mea(A, "WB Supplier Value Share"), "Share of value"),
                    (mea(A, "WB Supplier Projects"), "Projects")],
      sort=[{"field": mea(A, "WB Award Value USD M"), "direction": "Descending"}], widths=[330, 90, 110, 110, 80])
chart(pd, "clusteredBarChart", sp["b"], col(A, "procurement_method"), [(mea(A, "WB Distinct Contracts"), "Contracts")],
      sort=[{"field": mea(A, "WB Distinct Contracts"), "direction": "Descending"}])
table(pd, sp["c"], [(col("wb_projects", "project_name"), "Project"), (mea(A, "WB Contracts If 20+"), "Contracts"),
                    (mea(A, "WB Value If 20+"), "Value (USD M)"), (mea(A, "WB Suppliers If 20+"), "Suppliers"),
                    (mea(A, "WB Top Share If 20+"), "Top supplier share"), (mea(A, "WB HHI If 20+"), "HHI"),
                    (mea(A, "WB Direct If 20+"), "Direct selection")],
      sort=[{"field": mea(A, "WB HHI If 20+"), "direction": "Descending"}], widths=[380, 75, 95, 75, 105, 55, 90])
chart(pd, "clusteredColumnChart", sp["d"], col(A, "Contract Value Band"), [(mea(A, "WB Distinct Contracts"), "Contracts")],
      sort=[{"field": col(A, "Contract Value Band"), "direction": "Ascending"}])

# ================================================================ DATA HEALTH
hl = L["health"]; pd = new_page("c3d4e5f60718293a4b5c", "WB Data Health", "bg_wb_health.png")
k = hl["kpis"]
card(pd, kbox(k[0]), S, "WB Health Short", 18, color_measure=(S, "WB Health Color"))
card(pd, kbox(k[1], 4, 40), S, "WB Last Success IST", 13)
card(pd, kbox(k[2], 4, 40), S, "WB PBI Refreshed", 13)
card(pd, kbox(k[3]), S, "WB Latest Notice Text", 16)
card(pd, kbox(k[4]), S, "WB Latest Award Text", 16)
card(pd, kbox(k[5], 4, 40), S, "WB FX Text", 13)
card(pd, (k[5]["x"] - 52, k[5]["y"] + 38, k[5]["w"] + 60, 30), S, "WB FX Source", 10, "#64748B", bold=False)
ch = hl["changes"]
for r, row in enumerate([["WB Notices Added", "WB Notices Changed", "WB Notices Removed"],
                         ["WB Awards Added", "WB Awards Changed", "WB Awards Removed"]]):
    for c, m in enumerate(row):
        card(pd, (ch["cols"][c] - 10, ch["rows"][r], 180, 50), S, m + " Txt", 22)
sx, sy, sw, sh = ch["summary"]
note(pd, (sx, sy, sw, sh), S, "WB Change Summary", "WHAT CHANGED", dark=False, font=11, lines=2)
rx, ry, rw, rh = hl["recon"]
for j, (m, h_) in enumerate([("WB Reconcile Notices", "NOTICES"), ("WB Reconcile Contracts", "DISTINCT CONTRACTS"),
                              ("WB Reconcile Value", "AWARD VALUE (USD)"), ("WB Health", "SOURCE STATUS")]):
    note(pd, (rx, ry + j * 64, rw, 62), S, m, h_, dark=False, font=12)

# ================================================================ existing pages
names = {"8a055fd63b49a659dbfd": "CPPP Overview", "8d69472e37de45b79ba3": "CPPP Review Queue",
         "e581514328bab76c8b6f": "CPPP Organisation Detail", "0fdb55c5199f52997d9c": "CPPP Method"}
for pid, nm in names.items():
    pj = PAGES / pid / "page.json"
    p = json.loads(pj.read_text(encoding="utf-8")); p["displayName"] = nm
    pj.write_text(json.dumps(p, indent=2), encoding="utf-8")
    for vj in (PAGES / pid / "visuals").glob("*/visual.json"):
        v = json.loads(vj.read_text(encoding="utf-8"))
        if v["visual"]["visualType"] == "pageNavigator":
            v["position"]["height"] = NAV_H
            vj.write_text(json.dumps(v, indent=2), encoding="utf-8")
for old, new in [("bg_overview20100216182103015.png", "bg_overview.png"), ("bg_review7648718194797602.png", "bg_review.png"),
                 ("bg_detail21270999425228898.png", "bg_detail.png"), ("bg_method9196821907170717.png", "bg_method.png")]:
    shutil.copy(ASSET / new, RES / old)

meta = PAGES / "pages.json"
m = json.loads(meta.read_text(encoding="utf-8"))
m["pageOrder"] = ["5c38d998415404b5b39d", "a1b2c3d4e5f60718293a", "b2c3d4e5f6071829304b", "c3d4e5f60718293a4b5c",
                  "8a055fd63b49a659dbfd", "8d69472e37de45b79ba3", "e581514328bab76c8b6f", "0fdb55c5199f52997d9c"]
m["activePageName"] = "5c38d998415404b5b39d"
meta.write_text(json.dumps(m, indent=2), encoding="utf-8")
print("report patched:", sum(1 for _ in PAGES.glob("*/visuals/*/visual.json")), "visuals")
