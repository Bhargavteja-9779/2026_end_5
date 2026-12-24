"""Amendment 7: calibration of paired-MAE-difference intervals.  python -m scripts.analyze_paired_calibration"""
import os, json, numpy as np, pandas as pd
from src.common import ROOT, RESULTS
from src.statistics import analysis as A, calibration as C
OUT = os.path.join(ROOT, "results_ext"); P = "dmae:"
cd = lambda d: os.path.join(ROOT, d, "coverage")
kt = C.k_table(C.ratios(cd("results"), prefix=P)) if False else C.k_table(C.ratios(os.path.join(RESULTS, "coverage"), prefix=P)); kt.to_csv(os.path.join(OUT, "k_table_paired_original.csv"), index=False)
groups = {"conf": ["results_confirm"], "ki": ["results_ki"], "aq": ["results_aq"]}; out = {"k": {me: {int(r.m): float(r.k_median) for r in kt[kt.method == me].itertuples()} for me in C.SYM}, "lodo": {me: {int(r.m): dict(mean=float(r.cov_lodo_mean), min=float(r.cov_lodo_min), uncal=float(r.cov_uncalibrated)) for r in kt[kt.method == me].itertuples()} for me in C.SYM}}
R = {}
for g, ds in groups.items():
    for d in ds: R.update({k: v for k, v in C.ratios(cd(d), prefix=P).items()})
new = C.apply_R(R, kt); new.to_csv(os.path.join(OUT, "paired_calibrated_new.csv"), index=False); out["new"] = {me: {int(r.m): dict(n=int(r.n_datasets), uncal=float(r.cov_uncalibrated), cal=float(r.cov_calibrated), mn=float(r.cov_calibrated_min)) for r in new[new.method == me].itertuples()} for me in C.SYM}
# molecule bootstrap on these datasets, m=20 (dataset means)
fr = []
for d in ("results_confirm", "results_ki", "results_aq"):
    x = A.load_long(cd(d)); fr.append(x[(x.tag == "main") & (x.f <= 0.10 + 1e-9) & (x.m == 20) & (x.kind == "dmae")])
x = pd.concat(fr); out["mol_boot_new20"] = float(x[x.method == "mol_boot"].groupby("dataset").coverage.mean().mean()); out["clu_cr_t_new20"] = float(x[x.method == "clu_cr_t"].groupby("dataset").coverage.mean().mean())
# svr-et at m=20 on datasets other than the original ones
R2 = {}
for d in ("results_newmodels_conf", "results_newmodels_ki", "results_newmodels_aq"): R2.update(C.ratios(cd(d), prefix=P))
n2 = C.apply_R(R2, kt); n2 = n2[n2.m == 20].set_index("method"); out["svret_new20"] = {me: dict(n=int(n2.loc[me].n_datasets), cal=float(n2.loc[me].cov_calibrated), mn=float(n2.loc[me].cov_calibrated_min), uncal=float(n2.loc[me].cov_uncalibrated)) for me in C.SYM}
x2 = A.load_long(cd("results_newmodels_conf")); x3 = A.load_long(cd("results_newmodels_ki")); x4 = A.load_long(cd("results_newmodels_aq")); xs = pd.concat([x2, x3, x4]); xs = xs[(xs.tag == "main") & (xs.m == 20) & (xs.kind == "dmae") & (xs.f <= 0.10 + 1e-9)]
out["svret_mol_boot20"] = float(xs[xs.method == "mol_boot"].groupby("dataset").coverage.mean().mean())
c20 = out["new"]; out["P1"] = bool(out["mol_boot_new20"] < 0.90); out["P2"] = bool(all(0.92 <= c20[me][20]["cal"] <= 0.97 for me in C.SYM)); out["P3"] = bool(all(0.92 <= out["svret_new20"][me]["cal"] <= 0.97 for me in C.SYM))
json.dump(out, open(os.path.join(OUT, "paired_calibration.json"), "w"), indent=1); print(json.dumps({k: out[k] for k in ("P1", "P2", "P3", "mol_boot_new20", "clu_cr_t_new20", "svret_mol_boot20")})); print(json.dumps(out["k"])); print(json.dumps(out["lodo"]["clu_cr_t"])); print(json.dumps(out["new"], indent=0)); print(json.dumps(out["svret_new20"]))
