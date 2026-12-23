import json, time, urllib.request, urllib.parse
def get(u):
    for t in range(3):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ref-check/1.0"}), timeout=40).read())["message"]
        except Exception as e: err = str(e)[:60]; time.sleep(3)
    return {"error": err}
def show(tag, m):
    if "error" in m: print(tag, "ERR", m["error"], flush=True); return
    au = "; ".join(a.get("family", "?") for a in m.get("author", [])[:5]); yr = (m.get("issued", {}).get("date-parts") or [[None]])[0][0]
    print(tag, yr, m.get("DOI"), "|", (m.get("title") or [""])[0][:85], "|", au, "|", (m.get("container-title") or [""])[0][:35], m.get("volume"), m.get("page") or m.get("article-number"), flush=True)
for doi in ["10.1021/acs.jcim.5c01609", "10.1021/acs.jcim.5c00475", "10.1021/acs.jcim.9b00237", "10.1021/ci100050t"]: show("DOI", get("https://api.crossref.org/works/" + doi)); time.sleep(1)
for q in ["Combining IC50 or Ki values from different sources is a source of significant noise", "Bias reduction in standard errors for linear regression with multi-stage samples", "Statistical comparisons of classifiers over multiple data sets", "A simple sequentially rejective multiple test procedure", "Extended-connectivity fingerprints"]:
    d = get("https://api.crossref.org/works?" + urllib.parse.urlencode({"query.title": q, "rows": 2, "select": "DOI,title,author,issued,container-title,volume,page,article-number"}))
    for it in (d.get("items", []) if "items" in d else []): show("Q:" + q[:25], it)
    time.sleep(1)
