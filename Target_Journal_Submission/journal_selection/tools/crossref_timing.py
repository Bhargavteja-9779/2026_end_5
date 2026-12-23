import json,sys,urllib.request,urllib.parse,time,statistics as st
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
API="https://api.crossref.org/"
def get(u,tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"journal-timing-study/1.0"}),timeout=45) as r:
                return json.loads(r.read())
        except Exception as e:
            if i==tries-1: return {"error":str(e)[:100]}
            time.sleep(1.5*(i+1))
def find(title):
    d=get(API+"journals?"+urllib.parse.urlencode({"query":title,"rows":3}))
    if "error" in d: return None
    items=d["message"]["items"]
    for it in items:
        if it["title"].lower().strip()==title.lower().strip(): return it
    return items[0] if items else None
def measure(title):
    j=find(title)
    if not j: return title,{"error":"journal not found"}
    issn=(j.get("ISSN") or [None])[0]
    rows=[]; cursor="*"
    for _ in range(2):   # up to 2000 most recent records
        q={"filter":f"issn:{issn},from-pub-date:2024-06,until-pub-date:2026-09,type:journal-article",
           "rows":1000,"select":"DOI,assertion,published","cursor":cursor}
        d=get(API+f"works?"+urllib.parse.urlencode(q))
        if "error" in d: break
        items=d["message"]["items"]
        if not items: break
        rows+=items; cursor=d["message"].get("next-cursor")
        if len(items)<1000: break
    deltas=[]
    for it in rows:
        a={x["name"]:x["value"] for x in it.get("assertion",[]) if x.get("name") in("received","accepted")}
        if len(a)==2:
            r=pd.to_datetime(a["received"],errors="coerce",dayfirst=False); c=pd.to_datetime(a["accepted"],errors="coerce",dayfirst=False)
            if pd.notna(r) and pd.notna(c):
                dd=(c-r).days
                if 0<=dd<2000: deltas.append(dd)
    out={"matched":j["title"],"issn":j.get("ISSN"),"publisher":j.get("publisher"),"records":len(rows),"n":len(deltas)}
    if len(deltas)>=30:
        deltas.sort(); n=len(deltas)
        out.update(median=st.median(deltas),q1=deltas[n//4],q3=deltas[3*n//4],frac_le_72=round(sum(x<=72 for x in deltas)/n,3))
    return title,out
titles=[l.strip() for l in open(sys.argv[1]) if l.strip()]
with ThreadPoolExecutor(6) as ex:
    res=dict(ex.map(measure,titles))
json.dump(res,open(sys.argv[2],"w"),indent=1)
for t,v in res.items(): print(t,"|",v,flush=True)
