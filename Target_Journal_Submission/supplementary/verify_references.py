"""Look up each intended reference in Crossref (top bibliographic hit) and print the returned metadata for manual comparison. Output: references_crossref_lookup.csv"""
import json, time, urllib.request, urllib.parse, csv, sys
Q = [  # key, query (title + first author + year as I remember it)  -- nothing is cited unless the lookup confirms it
 ("ash2025", "Practically Significant Method Comparison Protocols for Machine Learning in Small Molecule Drug Discovery Ash Wognum Walters"),
 ("ood2025", "Evaluating Machine Learning Models for Molecular Property Prediction: Performance and Robustness on Out-of-Distribution Data"),
 ("yang2019", "Analyzing Learned Molecular Representations for Property Prediction Yang Swanson Jin Coley"),
 ("pernot2020", "Probabilistic performance estimators for computational chemistry methods: Systematic Improvement Probability and Ranking Probability Matrix. I. Theory Pernot Savin"),
 ("wu2018", "MoleculeNet: a benchmark for molecular machine learning Wu Ramsundar Pande"),
 ("zdrazil2024", "The ChEMBL Database in 2023: a drug discovery platform spanning multiple bioactivity data types and time periods"),
 ("bemis1996", "The properties of known drugs. 1. Molecular frameworks Bemis Murcko"),
 ("butina1999", "Unsupervised Data Base Clustering Based on Daylight's Fingerprint and Tanimoto Similarity: A Fast and Automated Way To Cluster Small and Large Data Sets Butina"),
 ("rogers2010", "Extended-Connectivity Fingerprints Rogers Hahn"),
 ("sheridan2013", "Time-Split Cross-Validation as a Method for Estimating the Goodness of Prospective Prediction Sheridan"),
 ("landrum2024", "Combining IC50 or Ki Values from Different Sources Is a Source of Significant Noise Landrum Riniker"),
 ("bell2002", "Bias reduction in standard errors for linear regression with multi-stage samples Bell McCaffrey Survey Methodology"),
 ("mackinnon1985", "Some heteroskedasticity-consistent covariance matrix estimators with improved finite sample properties MacKinnon White"),
 ("cameron2015", "A Practitioner's Guide to Cluster-Robust Inference Cameron Miller"),
 ("fieldwelsh2007", "Bootstrapping clustered data Field Welsh"),
 ("dietterich1998", "Approximate Statistical Tests for Comparing Supervised Classification Learning Algorithms Dietterich"),
 ("demsar2006", "Statistical Comparisons of Classifiers over Multiple Data Sets Demsar"),
 ("pedregosa2011", "Scikit-learn: Machine Learning in Python Pedregosa"),
 ("holm1979", "A Simple Sequentially Rejective Multiple Test Procedure Holm"),
 ("mcnemar1947", "Note on the sampling error of the difference between correlated proportions or percentages McNemar"),
 ("bouthillier2021", "Accounting for Variance in Machine Learning Benchmarks Bouthillier"),
 ("ke2017", "LightGBM: A Highly Efficient Gradient Boosting Decision Tree Ke"),
 ("kish1965", "Survey Sampling Kish"), ("cochran1977", "Sampling Techniques Cochran"),
]
rows = []
for key, q in Q:
    url = "https://api.crossref.org/works?" + urllib.parse.urlencode({"query.bibliographic": q, "rows": 2, "select": "DOI,title,author,issued,container-title,type,volume,page"})
    for t in range(3):
        try:
            d = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ref-check/1.0"}), timeout=40).read()); break
        except Exception as e: d = None; time.sleep(4)
    for rank, it in enumerate((d or {"message": {"items": []}})["message"]["items"][:2]):
        au = "; ".join(f'{a.get("family","?")}' for a in it.get("author", [])[:4]); yr = (it.get("issued", {}).get("date-parts") or [[None]])[0][0]
        rows.append(dict(key=key, rank=rank, doi=it.get("DOI"), title=(it.get("title") or [""])[0][:110], authors=au, year=yr, venue=(it.get("container-title") or [""])[0][:50], vol=it.get("volume"), pages=it.get("page"), type=it.get("type")))
    r0=[r for r in rows if r['key']==key and r['rank']==0]
    print(key, (r0[0]['year'], r0[0]['doi'], r0[0]['title'][:70], r0[0]['authors'][:40], r0[0]['venue'][:28], r0[0]['vol'], r0[0]['pages']) if r0 else 'NO RESULT', flush=True)
    time.sleep(1.2)
with open("references_crossref_lookup.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
