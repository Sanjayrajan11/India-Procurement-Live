"""Build the Premium edition (pbip_premium/) from the verified Import edition (pbip/).

The original pbip/ and pbip_live/ are never modified. What changes in the copy:
  * dark "command centre" page backgrounds (same panel geometry) and a new theme
  * light text colours where visuals had dark ones hard-coded
  * model: dim_category (calculated, from the real procurement_category values) related to
    wb_notices and wb_awards, plus Hero measures that pick an illustration per category
  * sidebar category selector (synced across WB pages), dynamic illustration and caption
Usage: python premium_patch.py <project root> <assets/premium folder>
"""
import json, os, re, shutil, sys, uuid

ROOT, ASSETS = sys.argv[1], sys.argv[2]
LIVE = bool(os.environ.get("LIVE"))      # LIVE=1: build pbip_premium_live from pbip_live (DirectQuery)
SRC = os.path.join(ROOT, "pbip_live" if LIVE else "pbip")
DST = os.path.join(ROOT, "pbip_premium_live" if LIVE else "pbip_premium")
REP = os.path.join(DST, "India_Procurement_Monitor.Report")
SEM = os.path.join(DST, "India_Procurement_Monitor.SemanticModel")
RES = os.path.join(REP, "StaticResources", "RegisteredResources")

OLD_BG = {"bg_wb_live.png": "pbg_wb_live.png", "bg_wb_opp.png": "pbg_wb_opp.png", "bg_wb_sup.png": "pbg_wb_sup.png",
          "bg_wb_health.png": "pbg_wb_health.png", "bg_overview20100216182103015.png": "pbg_overview.png",
          "bg_review7648718194797602.png": "pbg_review.png", "bg_detail21270999425228898.png": "pbg_detail.png",
          "bg_method9196821907170717.png": "pbg_method.png"}
OLD_THEME, NEW_THEME = "Procurement_Navy9092933297739537.json", "Command_Centre_Dark.json"
TEXT_COLORS = {"'#17233C'": "'#E2E8F0'", "'#64748B'": "'#94A3B8'", "'#DC2626'": "'#F87171'",
               "'#B45309'": "'#FBBF24'", "\"#3454D1\"": "\"#38BDF8\""}
WB_DYN = {"5c38d998415404b5b39d", "a1b2c3d4e5f60718293a", "b2c3d4e5f6071829304b"}


def ignore(d, names):
    skip = set(OLD_BG) | {OLD_THEME, "cache.abf", "localSettings.json", "_removed_autodate"}
    return [n for n in names if n in skip]


def lit(v): return {"expr": {"Literal": {"Value": v}}}
def mea(t, m): return {"Measure": {"Expression": {"SourceRef": {"Entity": t}}, "Property": m}}
def hid(): return uuid.uuid4().hex[:20]
OFF = [{"properties": {"show": lit("false")}}]
VCO = {"background": OFF, "border": OFF, "dropShadow": OFF, "title": OFF}


def write_visual(page, v):
    d = os.path.join(REP, "definition", "pages", page, "visuals", v["name"])
    os.makedirs(d, exist_ok=True)
    v["$schema"] = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.15.0/schema.json"
    json.dump(v, open(os.path.join(d, "visual.json"), "w"), indent=2)


def pos(x, y, w, h, z): return {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z}


SYNC = {"groupName": "CategoryFocus", "fieldChanges": True, "filterChanges": True}
CAT_FIELD = {"Column": {"Expression": {"SourceRef": {"Entity": "dim_category"}}, "Property": "Category Label"}}


def slicer(page, x, y, w, h):
    write_visual(page, {"name": hid(), "position": pos(x, y, w, h, 9000), "visual": {
        "visualType": "slicer",
        "query": {"queryState": {"Values": {"projections": [{"field": CAT_FIELD, "queryRef": "dim_category.Category Label",
                                                             "nativeQueryRef": "Category", "active": True, "displayName": "Category"}]}}},
        "objects": {"data": [{"properties": {"mode": lit("'Dropdown'")}}], "header": OFF,
                    "items": [{"properties": {"fontColor": {"solid": {"color": lit("'#F1F5F9'")}},
                                              "background": {"solid": {"color": lit("'#16233F'")}}, "textSize": lit("11D")}}]},
        "visualContainerObjects": VCO, "syncGroup": SYNC, "drillFilterOtherVisuals": True}})


def card(page, x, y, w, h, measure, size, color, bold, z):
    write_visual(page, {"name": hid(), "position": pos(x, y, w, h, z), "visual": {
        "visualType": "cardVisual",
        "query": {"queryState": {"Data": {"projections": [{"field": mea("dim_category", measure), "queryRef": "dim_category." + measure,
                                                           "nativeQueryRef": measure}]}}},
        "objects": {"label": [{"properties": {"show": lit("false")}, "selector": {"id": "default"}}],
                    "value": [{"properties": {"fontSize": lit(f"{size}D"), "bold": lit("true" if bold else "false"),
                                              "fontColor": {"solid": {"color": lit(f"'{color}'")}},
                                              "horizontalAlignment": lit("'left'")}, "selector": {"id": "default"}}],
                    "outline": [{"properties": {"show": lit("false")}, "selector": {"id": "default"}}],
                    "fillCustom": [{"properties": {"show": lit("false")}}],
                    "padding": [{"properties": {"paddingIndividual": lit("false"), "paddingUniform": lit("2L")}, "selector": {"id": "default"}}]},
        "visualContainerObjects": VCO, "drillFilterOtherVisuals": True}})


def hero_image(page, x, y, w, h):
    write_visual(page, {"name": hid(), "position": pos(x, y, w, h, 9100), "visual": {
        "visualType": "image",
        "objects": {"general": [{"properties": {"imageUrl": {"expr": mea("dim_category", "Hero Scene")}}}],
                    "imageScaling": [{"properties": {"imageScalingType": lit("'Fit'")}}]},
        "visualContainerObjects": VCO, "drillFilterOtherVisuals": True}})


def svg_uri(path):
    s = open(path, encoding="utf-8").read().replace('"', "'").replace("#", "%23")
    s = re.sub(r"<title>.*?</title>|<metadata>.*?</metadata>| xmlns:c2pa='[^']*'", "", s, flags=re.S)  # embed only the drawing
    return "data:image/svg+xml;utf8," + s


def model_patch():
    sc = os.path.join(ASSETS, "scenes")
    uris = {k: svg_uri(os.path.join(sc, k + ".svg")) for k in ("works", "goods", "consulting", "services", "ecosystem")}
    # photoreal stills (portable 448x299 JPEG derivatives); Goods stays SVG until a distinct image is supplied
    import io, base64, hashlib
    from PIL import Image
    hd = os.path.join(ASSETS, "hero"); seen = {}
    for k, fn in (("ecosystem", "hero_all"), ("works", "hero_works"), ("consulting", "hero_consulting"), ("services", "hero_services"), ("goods", "hero_goods")):
        f = os.path.join(hd, fn + ".png")
        if not os.path.exists(f):
            continue
        dg = hashlib.md5(open(f, "rb").read()).hexdigest()
        if dg in seen:
            print("SKIP duplicate image", fn, "== ", seen[dg]); continue
        seen[dg] = fn
        b = io.BytesIO(); Image.open(f).convert("RGB").resize((448, 299), Image.LANCZOS).save(b, "JPEG", quality=40, optimize=True, progressive=True)
        uris[k] = "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
    for u in uris.values():
        assert len(u) < 30000, len(u)
    PARTITION_SRC = ('DATATABLE("Category", STRING, {{"Works"}, {"Goods"}, {"Consultant Services"}, {"Non-consulting Services"}, {""}})' if LIVE else
                     'DISTINCT(UNION(SELECTCOLUMNS(wb_notices, "Category", wb_notices[procurement_category]), SELECTCOLUMNS(wb_awards, "Category", wb_awards[procurement_category])))')
    tab = f"""table dim_category
	lineageTag: {uuid.uuid4()}

	measure 'Hero Category' = IF(HASONEVALUE(dim_category[Category Label]), VALUES(dim_category[Category Label]), "All categories")
		lineageTag: {uuid.uuid4()}

	measure 'Hero Scene' = ```
			VAR c = [Hero Category]
			RETURN SWITCH(c,
			    "Works", "{uris['works']}",
			    "Goods", "{uris['goods']}",
			    "Consultant Services", "{uris['consulting']}",
			    "Non-consulting Services", "{uris['services']}",
			    "{uris['ecosystem']}")
			```
		dataCategory: ImageUrl
		lineageTag: {uuid.uuid4()}

	measure 'Hero Caption' = ```
			VAR c = [Hero Category]
			RETURN SWITCH(c,
			    "Works", "Works: civil and construction",
			    "Goods", "Goods: supply and logistics",
			    "Consultant Services", "Consultant services: advisory",
			    "Non-consulting Services", "Non-consulting: field services",
			    "Not specified", "Category not stated in notice",
			    "All categories: combined view")
			```
		lineageTag: {uuid.uuid4()}

	measure 'Hero Stat' = FORMAT(COUNTROWS(wb_notices) + 0, "#,0") & " notices  |  " & FORMAT(COUNTROWS(wb_awards) + 0, "#,0") & " award rows"
		lineageTag: {uuid.uuid4()}

	column Category
		dataType: string
		lineageTag: {uuid.uuid4()}
		summarizeBy: none
		isNameInferred
		sourceColumn: [Category]

		annotation SummarizationSetBy = Automatic

	column 'Category Label' = IF(ISBLANK(dim_category[Category]) || dim_category[Category] = "", "Not specified", dim_category[Category])
		dataType: string
		lineageTag: {uuid.uuid4()}
		summarizeBy: none

		annotation SummarizationSetBy = Automatic

	partition dim_category = calculated
		mode: import
		source = {PARTITION_SRC}

	annotation PBI_Id = {uuid.uuid4().hex}

"""
    open(os.path.join(SEM, "definition", "tables", "dim_category.tmdl"), "w", encoding="utf-8", newline="\n").write(tab)
    rel = os.path.join(SEM, "definition", "relationships.tmdl")
    r = open(rel, encoding="utf-8").read().rstrip("\n") + "\n"
    for t in ("wb_notices", "wb_awards"):
        if f"fromColumn: {t}.procurement_category\n\ttoColumn: dim_category.Category" in r:
            continue  # idempotent: MODEL_ONLY reruns must not duplicate (caused ambiguous-path error)
        r += f"\nrelationship {uuid.uuid4()}\n\tfromColumn: {t}.procurement_category\n\ttoColumn: dim_category.Category\n"
    open(rel, "w", encoding="utf-8", newline="\n").write(r)
    m = os.path.join(SEM, "definition", "model.tmdl")
    s = open(m, encoding="utf-8").read()
    if "ref table dim_category" not in s:
        s = s.replace("ref table wb_status", "ref table wb_status\nref table dim_category", 1) if "ref table wb_status" in s else s.rstrip("\n") + "\nref table dim_category\n"
    open(m, "w", encoding="utf-8", newline="\n").write(s)
    st = os.path.join(SEM, "definition", "tables", "wb_status.tmdl")
    s = open(st, encoding="utf-8").read()
    for a, b in [('"#DC2626"', '"#F87171"'), ('"#F59E0B"', '"#FBBF24"'), ('"#3454D1"', '"#60A5FA"'), ('"#16A34A"', '"#34D399"'), ('"#079A92"', '"#2DD4BF"')]:
        s = s.replace(a, b)
    open(st, "w", encoding="utf-8", newline="\n").write(s)


def theme():
    t = json.load(open(os.path.join(SRC, "India_Procurement_Monitor.Report", "StaticResources", "RegisteredResources", OLD_THEME)))
    t["name"] = "Command Centre Dark"
    t["dataColors"] = ["#22D3EE", "#2DD4BF", "#F87171", "#FBBF24", "#A78BFA", "#60A5FA", "#94A3B8", "#F59E0B", "#34D399", "#FB7185"] + t["dataColors"][10:]
    t.update({"background": "#F8FAFC", "foreground": "#E2E8F0", "tableAccent": "#22D3EE",
              "good": "#34D399", "neutral": "#FBBF24", "bad": "#F87171"})
    t["textClasses"] = {"callout": {"fontSize": 30, "fontFace": "Segoe UI Bold", "color": "#F1F5F9"},
                        "title": {"fontSize": 13, "fontFace": "Segoe UI Semibold", "color": "#F1F5F9"},
                        "header": {"fontSize": 12, "fontFace": "Segoe UI Semibold", "color": "#E2E8F0"},
                        "label": {"fontSize": 11, "fontFace": "Segoe UI", "color": "#CBD5E1"}}
    vs = t["visualStyles"]
    vs["*"]["*"]["outspacePane"] = [{"backgroundColor": {"solid": {"color": "#0B1428"}}, "foregroundColor": {"solid": {"color": "#E2E8F0"}}}]
    vs["page"]["*"]["outspace"] = [{"color": {"solid": {"color": "#070D1A"}}}]
    vs["tableEx"]["*"]["grid"][0]["gridHorizontalColor"] = {"solid": {"color": "#2A3650"}}
    vs["tableEx"]["*"]["columnHeaders"][0].update({"fontColor": {"solid": {"color": "#E0F2FE"}}, "backColor": {"solid": {"color": "#0E3A5A"}}})
    vs["tableEx"]["*"]["values"][0].update({"fontColorPrimary": {"solid": {"color": "#E2E8F0"}}, "backColorPrimary": {"solid": {"color": "#18233A"}},
                                            "fontColorSecondary": {"solid": {"color": "#E2E8F0"}}, "backColorSecondary": {"solid": {"color": "#1D2944"}}})
    vs["slicer"]["*"]["header"][0]["fontColor"] = {"solid": {"color": "#7DD3FC"}}
    vs["slicer"]["*"]["items"][0].update({"fontColor": {"solid": {"color": "#F1F5F9"}}, "background": {"solid": {"color": "#16233F"}}})
    axis = {"labelColor": {"solid": {"color": "#CBD5E1"}}, "titleColor": {"solid": {"color": "#CBD5E1"}}}
    for ch in ("columnChart", "clusteredColumnChart", "barChart", "clusteredBarChart", "lineChart"):
        cur = vs.setdefault(ch, {"*": {}})["*"]
        cur.setdefault("labels", [{}])[0]["color"] = {"solid": {"color": "#E2E8F0"}}
        cur["categoryAxis"] = [{**axis, "gridlineShow": False}]
        cur.setdefault("valueAxis", [{}])[0].update({**axis, "gridlineColor": {"solid": {"color": "#26324D"}}})
        cur["legend"] = [{**cur.get("legend", [{}])[0], "labelColor": {"solid": {"color": "#CBD5E1"}}}]
    vs["*"]["*"]["visualHeader"] = [{"background": {"solid": {"color": "#16233F"}}, "foreground": {"solid": {"color": "#E2E8F0"}},
                                     "border": {"solid": {"color": "#2A3650"}}}]
    vs["cardVisual"] = {"*": {"value": [{"fontColor": {"solid": {"color": "#F1F5F9"}}}], "label": [{"color": {"solid": {"color": "#94A3B8"}}}]}}
    json.dump(t, open(os.path.join(RES, NEW_THEME), "w"), indent=2)


def report_patch():
    rj = os.path.join(REP, "definition", "report.json")
    s = open(rj, encoding="utf-8").read()
    for a, b in OLD_BG.items():
        s = s.replace(a, b)
    s = s.replace(OLD_THEME, NEW_THEME)
    open(rj, "w", encoding="utf-8").write(s)
    for a, b in OLD_BG.items():
        shutil.copy(os.path.join(ASSETS, "backgrounds", b), os.path.join(RES, b))
    pages = os.path.join(REP, "definition", "pages")
    for pid in os.listdir(pages):
        pj = os.path.join(pages, pid, "page.json")
        if not os.path.isfile(pj):
            continue
        s = open(pj, encoding="utf-8").read()
        for a, b in OLD_BG.items():
            s = s.replace(a, b)
        open(pj, "w", encoding="utf-8").write(s)
        vdir = os.path.join(pages, pid, "visuals")
        for v in os.listdir(vdir):
            f = os.path.join(vdir, v, "visual.json")
            s = open(f, encoding="utf-8").read()
            o = s
            for a, b in TEXT_COLORS.items():
                s = s.replace(a, b)
            d = json.loads(s)
            vt = d["visual"]["visualType"]
            if vt == "pageNavigator":                 # selected page: dark cyan fill, white text (AA contrast)
                for fobj in d["visual"]["objects"]["fill"]:
                    if fobj.get("selector", {}).get("id") == "selected":
                        fobj["properties"]["fillColor"] = {"solid": {"color": lit("'#0E7490'")}}
            if vt == "slicer" and pid == "a1b2c3d4e5f60718293a" and "procurement_category" in s:
                p = d["visual"]["query"]["queryState"]["Values"]["projections"][0]
                p.update({"field": CAT_FIELD, "queryRef": "dim_category.Category Label", "nativeQueryRef": "Category", "displayName": "Procurement category"})
                d["visual"]["syncGroup"] = SYNC
            json.dump(d, open(f, "w", encoding="utf-8"), indent=2)
        if pid in WB_DYN:
            slicer(pid, 22, 548, 226, 44)
            hero_image(pid, 20, 604, 230, 207)
            card(pid, 20, 814, 230, 30, "Hero Caption", 12, "#F1F5F9", True, 9200)
            card(pid, 20, 846, 230, 30, "Hero Stat", 10, "#94A3B8", False, 9300)


if __name__ == "__main__":
    if os.path.exists(DST) and not os.environ.get("MODEL_ONLY"):
        sys.exit("pbip_premium already exists; move it aside first (no deletes on this machine)")
    if os.environ.get("MODEL_ONLY"):
        model_patch(); sys.exit(0)
    shutil.copytree(SRC, DST, ignore=ignore)
    src_pbip = [f for f in os.listdir(DST) if f.endswith(".pbip")][0]
    os.rename(os.path.join(DST, src_pbip), os.path.join(DST, "India_Procurement_Monitor_Premium_Live.pbip" if LIVE else "India_Procurement_Monitor_Premium.pbip"))
    theme(); report_patch(); model_patch()
    print("premium edition written to", DST)
