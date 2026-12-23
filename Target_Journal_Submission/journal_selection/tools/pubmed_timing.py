import json,sys,time,urllib.request,urllib.parse,statistics as st
from xml.etree import ElementTree as ET
from datetime import date

EUT="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
def req(url,data=None,tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url,data=data,timeout=60) as r: return r.read()
        except Exception as e:
            if i==tries-1: raise
            time.sleep(2*(i+1))

def pmids(journal,n=300,years="2024:2026"):
    q=f'"{journal}"[ta] AND ("{years.split(":")[0]}"[dp] : "{years.split(":")[1]}"[dp]) AND journal article[pt]'
    u=EUT+"esearch.fcgi?"+urllib.parse.urlencode({"db":"pubmed","term":q,"retmax":n,"sort":"pub_date","retmode":"json"})
    return json.loads(req(u))["esearchresult"].get("idlist",[])

def hist(ids):
    out=[]
    for i in range(0,len(ids),150):
        chunk=ids[i:i+150]
        data=urllib.parse.urlencode({"db":"pubmed","id":",".join(chunk),"retmode":"xml"}).encode()
        root=ET.fromstring(req(EUT+"efetch.fcgi",data=data))
        for art in root.iter("PubmedArticle"):
            d={}
            for pd in art.iter("PubMedPubDate"):
                s=pd.get("PubStatus")
                try: d[s]=date(int(pd.findtext("Year")),int(pd.findtext("Month")),int(pd.findtext("Day")))
                except Exception: pass
            if "received" in d and "accepted" in d:
                delta=(d["accepted"]-d["received"]).days
                if 0<=delta<2000: out.append(delta)
        time.sleep(0.4)
    return out

journals=sys.argv[1:]
res={}
for j in journals:
    try:
        ids=pmids(j); ds=hist(ids)
        if len(ds)>=10:
            ds.sort()
            res[j]={"n":len(ds),"median":st.median(ds),"q1":ds[len(ds)//4],"q3":ds[(3*len(ds))//4],
                    "frac_le_72":round(sum(x<=72 for x in ds)/len(ds),3),"min":ds[0],"max":ds[-1]}
        else: res[j]={"n":len(ds),"note":"insufficient date-stamped records"}
    except Exception as e: res[j]={"error":str(e)[:120]}
    print(j,res[j],flush=True)
print(json.dumps(res,indent=1))
