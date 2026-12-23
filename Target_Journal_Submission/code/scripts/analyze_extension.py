"""Analysis of Amendment 5 (Ki datasets E1/E2; new model families E3).  python -m scripts.analyze_extension"""
import os, json, glob, numpy as np, pandas as pd
from src.common import ROOT, RESULTS
from src.statistics import analysis as A, calibration as C
OUT = os.path.join(ROOT, "results_ext"); os.makedirs(OUT, exist_ok=True)
ktab = C.k_table(C.ratios(os.path.join(RESULTS, "coverage"))); ktab.to_csv(os.path.join(OUT, "k_table_original.csv"), index=False)
METH = ("mol_boot", "mol_t", "clu_boot", "clu_cr_t", "clu_jack_t")
def cov_table(df, ms=(5, 10, 20, 40)):
    h = df[(df.tag == "main") & (df.kind == "mae") & (df.f <= 0.10 + 1e-9)]; per = h.groupby(["method", "m", "dataset"]).coverage.mean().reset_index(); rows = []
    for (me, m), g in per.groupby(["method", "m"]):
        mean, lo, hi = A.boot_over_datasets(g.coverage.values); rows.append(dict(method=me, m=m, n_datasets=len(g), coverage=mean, ci_lo=lo, ci_hi=hi, ds_min=g.coverage.min(), ds_max=g.coverage.max()))
    return pd.DataFrame(rows), per
out = {}
# ---- Ki datasets
ki = A.load_long(os.path.join(ROOT, "results_ki", "coverage")); tk, pk = cov_table(ki); tk.to_csv(os.path.join(OUT, "ki_coverage_by_m_method.csv"), index=False)
apk = C.apply_R(C.ratios(os.path.join(ROOT, "results_ki", "coverage")), ktab); apk.to_csv(os.path.join(OUT, "ki_calibrated.csv"), index=False)
g = lambda me: tk[(tk.method == me) & (tk.m == 20)].iloc[0]
c20 = apk[apk.m == 20].set_index("method")
out["ki"] = dict(datasets=sorted(pk.dataset.unique()), n=int(pk.dataset.nunique()), cov20={me: float(g(me).coverage) for me in METH}, ci20={me: [float(g(me).ci_lo), float(g(me).ci_hi)] for me in METH},
                 ds_range20={me: [float(g(me).ds_min), float(g(me).ds_max)] for me in METH}, cal20={me: dict(mean=float(c20.loc[me].cov_calibrated), min=float(c20.loc[me].cov_calibrated_min), uncal=float(c20.loc[me].cov_uncalibrated)) for me in ("clu_cr_t", "clu_jack_t")})
d = ki[(ki.tag == "main") & (ki.kind == "mae") & (ki.m == 20) & (ki.method == "clu_cr_t") & (ki.f <= 0.10 + 1e-9)].groupby("dataset")[["icc_med", "deff_med"]].median(); out["ki"]["icc"] = float(d.icc_med.median()); out["ki"]["deff"] = float(d.deff_med.median())
out["E1"] = bool(out["ki"]["cov20"]["mol_boot"] < 0.90 and out["ki"]["cov20"]["clu_cr_t"] < 0.93)
out["E2"] = bool(0.92 <= out["ki"]["cal20"]["clu_cr_t"]["mean"] <= 0.97 and 0.92 <= out["ki"]["cal20"]["clu_jack_t"]["mean"] <= 0.97)
# ---- new model families
dirs = {"orig": "results_newmodels_orig", "conf": "results_newmodels_conf", "ki": "results_newmodels_ki"}; frames = []; R = {}
for grp, dname in dirs.items():
    p = os.path.join(ROOT, dname, "coverage")
    if not os.path.isdir(p) or not os.listdir(p): continue
    x = A.load_long(p); x["group"] = grp; frames.append(x); R.update(C.ratios(p))
nm = pd.concat(frames); h = nm[(nm.tag == "main") & (nm.kind == "mae") & (nm.m == 20) & (nm.f <= 0.10 + 1e-9) & (nm.series.isin(["svr", "et"]))]
per = h.groupby(["method", "series", "dataset", "group"]).coverage.mean().reset_index(); per.to_csv(os.path.join(OUT, "newmodels_per_dataset.csv"), index=False)
rows = []
for me in METH:
    for ser in ("svr", "et", "both"):
        x = per[(per.method == me) & ((per.series == ser) if ser != "both" else True)].groupby("dataset").coverage.mean(); mean, lo, hi = A.boot_over_datasets(x.values)
        rows.append(dict(method=me, models=ser, n_datasets=len(x), coverage=mean, ci_lo=lo, ci_hi=hi, ds_min=x.min(), ds_max=x.max()))
nmt = pd.DataFrame(rows); nmt.to_csv(os.path.join(OUT, "newmodels_coverage_m20.csv"), index=False)
# calibrated (both new families pooled; ratios are pooled over the two models within a dataset)
out["newmodels"] = dict(n=int(per.dataset.nunique()), cov20={me: float(nmt[(nmt.method == me) & (nmt.models == "both")].coverage.iloc[0]) for me in METH},
                        cov20_by_model={ser: {me: float(nmt[(nmt.method == me) & (nmt.models == ser)].coverage.iloc[0]) for me in METH} for ser in ("svr", "et")},
                        ds_range20={me: [float(nmt[(nmt.method == me) & (nmt.models == "both")].ds_min.iloc[0]), float(nmt[(nmt.method == me) & (nmt.models == "both")].ds_max.iloc[0])] for me in METH})
apn = C.apply_R(R, ktab); apn.to_csv(os.path.join(OUT, "newmodels_calibrated.csv"), index=False); c = apn[apn.m == 20].set_index("method")
out["newmodels"]["cal20"] = {me: dict(mean=float(c.loc[me].cov_calibrated), min=float(c.loc[me].cov_calibrated_min), uncal=float(c.loc[me].cov_uncalibrated), n=int(c.loc[me].n_datasets)) for me in ("clu_cr_t", "clu_jack_t")}
grp_of = per.drop_duplicates("dataset").set_index("dataset").group.to_dict(); out["newmodels"]["by_group"] = {}
for grp in ("orig", "conf", "ki"):
    Rg = {k: v for k, v in R.items() if grp_of.get(k[0]) == grp}
    if not Rg: continue
    cg = C.apply_R(Rg, ktab); cg = cg[cg.m == 20].set_index("method"); pg = per[per.group == grp].groupby(["method", "dataset"]).coverage.mean().groupby("method").mean()
    out["newmodels"]["by_group"][grp] = dict(n=int(per[per.group == grp].dataset.nunique()), mol_boot=float(pg["mol_boot"]), clu_cr_t=float(pg["clu_cr_t"]), cal_cr_t=float(cg.loc["clu_cr_t"].cov_calibrated), cal_cr_t_min=float(cg.loc["clu_cr_t"].cov_calibrated_min), cal_jk=float(cg.loc["clu_jack_t"].cov_calibrated), cal_jk_min=float(cg.loc["clu_jack_t"].cov_calibrated_min))
new_only = {k: v for k, v in R.items() if grp_of.get(k[0]) in ("conf", "ki")}; cn = C.apply_R(new_only, ktab); cn = cn[cn.m == 20].set_index("method")
out["newmodels"]["not_fitted"] = dict(n=len({k[0] for k in new_only}), cal_cr_t=float(cn.loc["clu_cr_t"].cov_calibrated), cal_cr_t_min=float(cn.loc["clu_cr_t"].cov_calibrated_min), cal_jk=float(cn.loc["clu_jack_t"].cov_calibrated), cal_jk_min=float(cn.loc["clu_jack_t"].cov_calibrated_min))
out["E3"] = bool(out["newmodels"]["cov20"]["mol_boot"] < 0.90 and 0.92 <= out["newmodels"]["cal20"]["clu_cr_t"]["mean"] <= 0.97)
json.dump(out, open(os.path.join(OUT, "extension.json"), "w"), indent=1)
print(json.dumps(out, indent=1)); print(tk[tk.m.isin([5, 20, 40])].round(3).to_string())
