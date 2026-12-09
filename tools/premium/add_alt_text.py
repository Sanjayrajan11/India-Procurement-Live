"""Adds alt text (visual.visualContainerObjects.general[].altText) to data/image visuals. Idempotent. Usage: add_alt_text.py <pbip dir>"""
import json,glob,os,sys,re
root=sys.argv[1]; n=0
DESC={"cardVisual":"KPI card","tableEx":"Table","slicer":"Filter","pageNavigator":"Page navigation","image":"Illustration (not data)",
      "clusteredColumnChart":"Column chart","columnChart":"Column chart","clusteredBarChart":"Bar chart","lineChart":"Line chart"}
for pg in glob.glob(root+"/*.Report/definition/pages/*/page.json"):
    page=json.load(open(pg,encoding="utf-8-sig"))["displayName"]
    for vf in glob.glob(os.path.dirname(pg)+"/visuals/*/visual.json"):
        raw=open(vf,encoding="utf-8-sig").read(); j=json.loads(raw); vis=j.get("visual",{}); vt=vis.get("visualType","")
        if vt in ("shape","textbox","actionButton") or vt not in DESC: continue
        vco=vis.setdefault("visualContainerObjects",{})
        if "general" in vco and any("altText" in p.get("properties",{}) for p in vco["general"]): continue
        names=[]
        for q in vis.get("query",{}).get("queryState",{}).values():
            for pr in q.get("projections",[]): names.append(pr.get("nativeQueryRef") or pr.get("queryRef","").split(".")[-1])
        if vt=="image": alt="Category illustration for the selected procurement category. Decorative, not data."
        elif vt=="pageNavigator": alt="Navigation buttons to the report pages"
        else:
            lst=", ".join(dict.fromkeys(names[:6])) or "report data"
            alt=f"{DESC[vt]} on {page}: {lst}"
        alt=alt.replace("'","")
        vco.setdefault("general",[]).append({"properties":{"altText":{"expr":{"Literal":{"Value":"'"+alt+"'"}}}}})
        open(vf,"w",encoding="utf-8").write(json.dumps(j,indent=2,ensure_ascii=False)); n+=1
print(root,"alt text added:",n)
