"""Standardise molecules, deduplicate, assign clusters, featurise. Output: data/processed/<name>.parquet and <name>_X.npz"""
import json, os, sys, hashlib
import numpy as np, pandas as pd, yaml
from concurrent.futures import ProcessPoolExecutor
from rdkit import Chem, RDLogger, DataStructs
from rdkit.Chem import AllChem, Descriptors, rdFingerprintGenerator
from rdkit.Chem.MolStandardize import rdMolStandardize
from rdkit.Chem.Scaffolds import MurckoScaffold
from rdkit.ML.Cluster import Butina
RDLogger.DisableLog("rdApp.*")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW, PROC = os.path.join(ROOT, "data", "raw"), os.path.join(ROOT, "data", os.environ.get("CAE_PROC", "processed"))
CFG = yaml.safe_load(open(os.path.join(ROOT, "config", "default.yaml")))

def load_raw(name):
    if name.startswith("chembl_"):
        rows = json.load(open(os.path.join(RAW, name + ".json")))
        df = pd.DataFrame(rows)
        n0 = len(df)
        df = df[df["potential_duplicate"].astype(str).isin(["0", "False", "None", "nan"]) & df["data_validity_comment"].isna()]
        return pd.DataFrame({"smiles": df["canonical_smiles"], "y": df["pchembl_value"].astype(float), "assay": df["assay_chembl_id"]}), n0
    c = CFG["moleculenet"].get(name) or CFG["external"][name]
    df = pd.read_csv(os.path.join(RAW, name + ".csv"))
    return pd.DataFrame({"smiles": df[c["smiles"]], "y": df[c["label"]].astype(float), "assay": "NA"}), len(df)

def standardise(smi, chooser):
    m = Chem.MolFromSmiles(smi) if isinstance(smi, str) else None
    if m is None: return None
    try: m = chooser.choose(m)
    except Exception: return None
    return m

def process(name):
    audit = {"dataset": name}
    df, n0 = load_raw(name); audit["n_raw_records"] = int(n0); audit["n_after_validity_filters"] = len(df)
    chooser = rdMolStandardize.LargestFragmentChooser()
    mols = [standardise(s, chooser) for s in df["smiles"]]
    ok = [m is not None for m in mols]; audit["n_unparseable"] = int(len(ok) - sum(ok))
    df = df[ok].copy(); mols = [m for m in mols if m is not None]
    df["smiles_std"] = [Chem.MolToSmiles(m, isomericSmiles=False) for m in mols]
    df["ikey"] = [Chem.MolToInchiKey(m).split("-")[0] for m in mols]       # connectivity layer: merges stereo/charge variants
    g = df.groupby("ikey")
    audit["n_duplicate_records_merged"] = int(len(df) - g.ngroups)
    spread = g["y"].agg(lambda v: v.max() - v.min())
    audit["median_label_range_within_duplicates"] = float(spread[g.size() > 1].median()) if (g.size() > 1).any() else 0.0
    d = g.agg(smiles=("smiles_std", "first"), y=("y", "median"), n_obs=("y", "size")).reset_index()
    audit["n_unique_molecules"] = len(d)
    if len(d) < CFG["min_molecules"]:
        audit["dropped"] = f"fewer than {CFG['min_molecules']} molecules"; return audit
    if len(d) > CFG["max_molecules"]:
        d = d.sample(CFG["max_molecules"], random_state=CFG["master_seed"]).reset_index(drop=True); audit["subsampled_to"] = CFG["max_molecules"]
    mols = [Chem.MolFromSmiles(s) for s in d["smiles"]]
    # primary clustering: Bemis-Murcko scaffold; acyclic molecules -> own singleton cluster
    scaf = []
    for i, m in enumerate(mols):
        s = MurckoScaffold.MurckoScaffoldSmiles(mol=m, includeChirality=False)
        scaf.append(s if s else f"__acyclic_{i}")
    d["scaffold"] = pd.factorize(pd.Series(scaf))[0]
    gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
    bv = [gen.GetFingerprint(m) for m in mols]
    n = len(bv); dists = []
    for i in range(1, n):
        dists.extend(1.0 - np.array(DataStructs.BulkTanimotoSimilarity(bv[i], bv[:i])))
    for thr, col in ((0.4, "butina_d04"), (0.6, "butina_d06")):
        cl = Butina.ClusterData(dists, n, thr, isDistData=True, reordering=True)
        lab = np.empty(n, dtype=int)
        for k, members in enumerate(cl): lab[list(members)] = k
        d[col] = lab
    X = np.stack([gen.GetCountFingerprintAsNumPy(m).astype(np.float32) for m in mols])
    names = [n_ for n_, _ in Descriptors.descList]
    D = np.array([[f(m) if True else 0 for _, f in Descriptors.descList] for m in mols], dtype=np.float64)
    D[~np.isfinite(D)] = np.nan
    D = np.clip(D, -1e6, 1e6)
    os.makedirs(PROC, exist_ok=True)
    d.to_parquet(os.path.join(PROC, name + ".parquet")); np.savez_compressed(os.path.join(PROC, name + "_X.npz"), fp=X, desc=D)
    for col in ("scaffold", "butina_d04", "butina_d06"):
        sz = d[col].value_counts()
        audit[f"{col}_n_clusters"] = int(len(sz)); audit[f"{col}_singleton_frac_of_clusters"] = float((sz == 1).mean()); audit[f"{col}_max_cluster_frac"] = float(sz.max() / n)
    audit["n_final"] = n; audit["label_mean"] = float(d["y"].mean()); audit["label_sd"] = float(d["y"].std())
    return audit

if __name__ == "__main__":
    names = list(CFG["moleculenet"]) + [f"chembl_{t}" for t in CFG["chembl_targets"]]
    if len(sys.argv) > 1: names = sys.argv[1:]
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(process, names))
    os.makedirs(PROC, exist_ok=True); json.dump(res, open(os.path.join(PROC, "DATA_AUDIT.json"), "w"), indent=1)
    for r in res: print(r, flush=True)
