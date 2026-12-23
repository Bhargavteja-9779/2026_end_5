"""Analysis of the confirmatory set exactly as pre-registered in Amendment 4.  python -m scripts.analyze_confirmatory   (after run_confirmatory)"""
import os, json, numpy as np, pandas as pd
from src.common import ROOT, RESULTS
from src.statistics import analysis as A, calibration as C
CONF = os.path.join(ROOT, "results_confirm"); MAIN_COV = os.path.join(RESULTS, "coverage")
df = A.load_long(os.path.join(CONF, "coverage")); df.to_csv(os.path.join(CONF, "raw_results_confirm.csv"), index=False)
h = df[(df.tag == "main") & (df.kind == "mae") & (df.f <= 0.10 + 1e-9)]
per = h.groupby(["method", "m", "dataset"]).coverage.mean().reset_index()
out = {"datasets": sorted(h.dataset.unique()), "n_datasets": int(h.dataset.nunique())}; rows = []
for (me, m), g in per.groupby(["method", "m"]):
    mean, lo, hi = A.boot_over_datasets(g.coverage.values); rows.append(dict(method=me, m=m, n_datasets=len(g), coverage=mean, ci_lo=lo, ci_hi=hi))
T = pd.DataFrame(rows); T.to_csv(os.path.join(CONF, "coverage_by_m_method_confirm.csv"), index=False)
g20 = lambda me: per[(per.method == me) & (per.m == 20)].set_index("dataset").coverage
c = {me: g20(me) for me in ("mol_boot", "mol_t", "clu_boot", "clu_cr_t", "clu_jack_t")}
mean = {k: float(v.mean()) for k, v in c.items()}
d_cr = (c["clu_cr_t"] - c["mol_boot"]); d_j = (c["clu_jack_t"] - c["clu_cr_t"])
out["coverage_m20"] = mean; out["gain_cr_t_minus_mol_boot_pp"] = [100 * x for x in A.boot_over_datasets(d_cr.values)]
out["gain_jack_minus_cr_t_pp"] = [100 * x for x in A.boot_over_datasets(d_j.values)]
out["per_dataset_m20"] = {d: {k: float(v[d]) for k, v in c.items()} for d in c["mol_boot"].index}
out["C1_mol_boot_lt_90"] = mean["mol_boot"] < 0.90
out["C2_cluster_lt_93"] = (mean["clu_boot"] < 0.93) and (mean["clu_cr_t"] < 0.93)
out["C3_jack_ge_cr_plus_2pp_and_lt_93"] = (mean["clu_jack_t"] - mean["clu_cr_t"] >= 0.02) and mean["clu_jack_t"] < 0.93
out["C4_cr_t_minus_mol_boot_ge_5pp"] = (mean["clu_cr_t"] - mean["mol_boot"]) >= 0.05
# calibrated intervals: k(m) fixed from ORIGINAL 11 datasets only, applied unchanged
ktab = C.k_table(C.ratios(MAIN_COV)); applied = C.apply_to(os.path.join(CONF, "coverage"), ktab)
applied.to_csv(os.path.join(CONF, "calibration_applied_confirm.csv"), index=False); out["calibrated_confirm"] = applied.to_dict("records")
icc = h[(h.m == 20) & (h.method == "clu_cr_t")].groupby("dataset")[["icc_med", "deff_med"]].median(); out["icc_deff_by_dataset"] = icc.round(3).to_dict("index")
out["median_icc"] = float(icc.icc_med.median()); out["median_deff"] = float(icc.deff_med.median())
json.dump(out, open(os.path.join(CONF, "confirmatory.json"), "w"), indent=1, default=lambda o: bool(o) if isinstance(o, np.bool_) else float(o))
print(json.dumps({k: out[k] for k in out if k not in ("per_dataset_m20", "icc_deff_by_dataset", "calibrated_confirm")}, indent=1, default=str)); print(applied.round(3).to_string()); print(T[T.m.isin([5,20,40])].round(3).to_string())
