"""Static model sanity check: duplicate active relationships between the same table pair, missing ref tables. Usage: check_model.py <pbip dir>"""
import sys,os,re,glob,itertools
d=glob.glob(os.path.join(sys.argv[1],"*.SemanticModel","definition"))[0]
rel=open(os.path.join(d,"relationships.tmdl"),encoding="utf-8-sig").read()
edges=[];bad=0
for b in re.split(r"\r?\n\r?\n",rel.strip()):
    f=re.search(r"fromColumn: (\S+)\.(.+)",b);t=re.search(r"toColumn: (\S+)\.(.+)",b)
    if not f: continue
    inactive="isActive: false" in b
    edges.append((f.group(1).strip(),f.group(2).strip(),t.group(1).strip(),t.group(2).strip(),inactive))
pairs={}
for e in edges:
    if e[4]: continue
    k=frozenset([e[0],e[2]]);pairs.setdefault(k,[]).append(e)
for k,v in pairs.items():
    if len(v)>1: bad+=1;print("AMBIGUOUS: multiple active relationships between",sorted(k),v)
# NOTE: undirected multi-path is NOT flagged: star schemas (facts sharing dims) are valid; PBI only errors on duplicate/ambiguous directed paths.
model=open(os.path.join(d,"model.tmdl"),encoding="utf-8-sig").read()
for t in glob.glob(os.path.join(d,"tables","*.tmdl")):
    n=os.path.basename(t)[:-5]
    if f"ref table {n}" not in model and f"ref table '{n}'" not in model: bad+=1;print("MISSING ref table",n)
print(os.path.basename(sys.argv[1].rstrip("/")),len(edges),"relationships;",bad,"problems")
sys.exit(1 if bad else 0)
