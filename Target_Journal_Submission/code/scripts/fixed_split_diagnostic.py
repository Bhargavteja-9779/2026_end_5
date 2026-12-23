"""Descriptive diagnostic on DETERMINISTIC DeepChem-style scaffold splits (80/10/10; scaffold groups sorted by size, largest first, filled into train, then valid, then test).
For each dataset and model (trained once, no seeds to vary), the intra-cluster correlation and design effect of absolute errors in the fixed TEST set, for scaffold, Butina 0.4 and Butina 0.6 clusters.
No coverage claim is made (the truth for a fixed benchmark is undefined); this shows how much clustering real fixed test sets contain.   Output: results/fixed_split_diagnostic.csv"""
import os, json, numpy as np, pandas as pd
os.environ.setdefault("OMP_NUM_THREADS", "4")
from src.common import load_config, ROOT, RESULTS
from src.models.zoo import Model
from src.statistics.intervals import icc_anova, effective_n
cfg = load_config(); PROC = os.path.join(ROOT, "data", os.environ.get("CAE_PROC", "processed"))
names = sorted(f[:-8] for f in os.listdir(PROC) if f.endswith(".parquet")); rows = []
OUT = os.environ.get("CAE_DIAG_OUT", os.path.join(RESULTS, "fixed_split_diagnostic.csv"))
for ds in names:
    d = pd.read_parquet(os.path.join(PROC, ds + ".parquet")); Z = np.load(os.path.join(PROC, ds + "_X.npz")); fp, desc, y = Z["fp"], Z["desc"], d["y"].values.astype(float); n = len(d)
    sc = d["scaffold"].values; groups = pd.Series(np.arange(n)).groupby(sc).apply(list).tolist(); groups.sort(key=lambda g: (-len(g), g[0]))
    # DeepChem: train until 80%, then valid until 90%, then test
    tr, va, te = [], [], []
    for g in groups:
        if len(tr) + len(g) > 0.8 * n:
            if len(tr) + len(va) + len(g) > 0.9 * n: te += g
            else: va += g
        else: tr += g
    tr, te = np.array(tr), np.array(te)
    if len(te) < 30: continue
    cl = {c: d[c].values[te] for c in ("scaffold", "butina_d04", "butina_d06")}
    for mn in cfg["models"]:
        m = Model(mn, cfg["model_params"][mn], seed=cfg["master_seed"]).fit(fp[tr], desc[tr], y[tr]); e = np.abs(m.predict(fp[te], desc[te]) - y[te])[:, None]
        for c, lab in cl.items():
            _, inv = np.unique(lab, return_inverse=True); icc, deff_anova = icc_anova(e, inv); neff, deff_cr = effective_n(e, inv)
            rows.append(dict(dataset=ds, model=mn, clusters=c, n_test=len(te), n_clusters=int(inv.max()) + 1, singleton_frac=float((np.bincount(inv) == 1).mean()), icc=float(icc[0]), deff_anova=float(deff_anova[0]), deff_cr=float(deff_cr[0]), n_eff=float(neff[0]), mae=float(e.mean())))
    print(ds, len(te), flush=True)
pd.DataFrame(rows).to_csv(OUT, index=False)
