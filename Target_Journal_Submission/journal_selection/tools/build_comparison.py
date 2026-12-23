"""Builds journal_comparison tables from the raw timing outputs in ../evidence (no hand-typed numbers)."""
import ast, json, re, glob, os, csv
here=os.path.dirname(os.path.abspath(__file__)); ev=os.path.join(here,"..","evidence")
rows=[]
for f in ["timing_out.txt","t1.txt","t2.txt","t3.txt"]:
    for line in open(os.path.join(ev,f)):
        m=re.match(r"^([A-Za-z][^{]*?) (\{.*\})\s*$",line)
        if m:
            d=ast.literal_eval(m.group(2))
            rows.append(dict(source="PubMed",journal=m.group(1).strip(),**{k:d.get(k) for k in("n","median","q1","q3","frac_le_72")}))
for f in ["out_a.json","out_b.json"]:
    for t,d in json.load(open(os.path.join(ev,f))).items():
        if d.get("median") is not None:
            rows.append(dict(source="Crossref",journal=t,**{k:d.get(k) for k in("n","median","q1","q3","frac_le_72")}))
rows.sort(key=lambda r:r["median"] if r["median"] is not None else 1e9)
with open(os.path.join(here,"..","acceptance_timing_measured.csv"),"w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=["journal","source","n","median","q1","q3","frac_le_72"]); w.writeheader()
    for r in rows: w.writerow({k:r.get(k) for k in w.fieldnames})
print("| Journal | Source | n | Median days (IQR) | Share accepted within 72 d |\n|---|---|---|---|---|")
for r in rows:
    if r["median"] is None: print(f"| {r['journal']} | {r['source']} | {r['n']} | not computable | – |")
    else: print(f"| {r['journal']} | {r['source']} | {r['n']} | {r['median']:.0f} ({r['q1']}–{r['q3']}) | {100*r['frac_le_72']:.1f}% |")
