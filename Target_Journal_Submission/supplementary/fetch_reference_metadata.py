"""Fetch complete Crossref metadata (authors, title, venue, volume, pages, year) for every DOI-bearing verified reference -> references_crossref.json"""
import json, time, urllib.request
DOIS = {"ash2025": "10.1021/acs.jcim.5c01609", "fooladi2025": "10.1021/acs.jcim.5c00475", "yang2019": "10.1021/acs.jcim.9b00237", "pernot2020": "10.1063/5.0006202", "wu2018": "10.1039/c7sc02664a",
        "zdrazil2024": "10.1093/nar/gkad1004", "bemis1996": "10.1021/jm9602928", "butina1999": "10.1021/ci9803381", "rogers2010": "10.1021/ci100050t", "sheridan2013": "10.1021/ci400084k",
        "mackinnon1985": "10.1016/0304-4076(85)90158-7", "cameron2015": "10.3368/jhr.50.2.317", "fieldwelsh2007": "10.1111/j.1467-9868.2007.00593.x", "dietterich1998": "10.1162/089976698300017197",
        "mcnemar1947": "10.1007/bf02295996", "landrum2024": "10.1021/acs.jcim.4c00049"}
out = {}
for k, doi in DOIS.items():
    for t in range(3):
        try:
            m = json.loads(urllib.request.urlopen(urllib.request.Request("https://api.crossref.org/works/" + doi, headers={"User-Agent": "ref-check/1.0"}), timeout=40).read())["message"]
            out[k] = dict(doi=doi, title=" ".join((m.get("title") or [""])[0].split()), authors=[(a.get("family", ""), a.get("given", "")) for a in m.get("author", [])], venue=(m.get("container-title") or [""])[0],
                          short=(m.get("short-container-title") or [""])[0], volume=m.get("volume"), issue=m.get("issue"), page=m.get("page") or m.get("article-number"), year=(m.get("issued", {}).get("date-parts") or [[None]])[0][0]); break
        except Exception as e: time.sleep(3)
    print(k, "ok" if k in out else "FAILED", len(out.get(k, {}).get("authors", [])), flush=True); time.sleep(0.8)
json.dump(out, open("references_crossref.json", "w"), indent=1, ensure_ascii=False)
