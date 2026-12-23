"""Download raw data with provenance (URL, retrieval time, sha256). Raw files go to data/raw/."""
import hashlib, json, os, sys, time, urllib.request, urllib.parse, datetime
from concurrent.futures import ThreadPoolExecutor
import yaml
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW = os.path.join(ROOT, "data", "raw")

def _get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "cluster-aware-eval/1.0"}), timeout=90) as r:
                return r.read()
        except Exception:
            if i == tries - 1: raise
            time.sleep(2 * (i + 1))

def fetch_moleculenet(cfg, prov):
    for name, c in cfg["moleculenet"].items():
        b = _get(c["url"]); p = os.path.join(RAW, f"{name}.csv"); open(p, "wb").write(b)
        prov[name] = dict(source=c["url"], sha256=hashlib.sha256(b).hexdigest(), bytes=len(b), retrieved=datetime.datetime.now(datetime.timezone.utc).isoformat())

def fetch_chembl_target(tid, std_type="IC50"):
    base = "https://www.ebi.ac.uk/chembl/api/data/"
    meta = json.loads(_get(base + f"target/{tid}.json"))
    rows, offset = [], 0
    while True:
        q = urllib.parse.urlencode({"target_chembl_id": tid, "standard_type": std_type, "standard_relation": "=", "standard_units": "nM",
                                    "pchembl_value__isnull": "false", "limit": 1000, "offset": offset,
                                    "only": "molecule_chembl_id,canonical_smiles,pchembl_value,assay_chembl_id,data_validity_comment,potential_duplicate,document_chembl_id"})
        d = json.loads(_get(base + "activity.json?" + q))
        rows += d["activities"]
        if not d["page_meta"]["next"]: break
        offset += 1000; print(tid, "page", offset // 1000, flush=True)
    return tid, meta["pref_name"], meta.get("organism"), meta.get("target_type"), rows

def fetch_chembl(cfg, prov, std_type="IC50"):
    with ThreadPoolExecutor(8) as ex:
        for tid, name, org, ttype, rows in ex.map(lambda t: fetch_chembl_target(t, std_type), cfg["chembl_targets"]):
            b = json.dumps(rows).encode(); p = os.path.join(RAW, f"chembl_{tid}.json"); open(p, "wb").write(b)
            prov[f"chembl_{tid}"] = dict(standard_type=std_type, source="https://www.ebi.ac.uk/chembl/api/data/activity", pref_name=name, organism=org, target_type=ttype,
                                         n_records=len(rows), sha256=hashlib.sha256(b).hexdigest(), retrieved=datetime.datetime.now(datetime.timezone.utc).isoformat())
            print(tid, name, org, ttype, len(rows), flush=True)

if __name__ == "__main__":
    cfg = yaml.safe_load(open(os.path.join(ROOT, "config", "default.yaml")))
    os.makedirs(RAW, exist_ok=True); prov = {}
    fetch_moleculenet(cfg, prov); fetch_chembl(cfg, prov)
    json.dump(prov, open(os.path.join(RAW, "PROVENANCE.json"), "w"), indent=1); print("done")
