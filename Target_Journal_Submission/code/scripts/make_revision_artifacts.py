"""Tables 7-9 and Figure 8 for the confirmatory replication, the calibrated intervals and the fixed-split diagnostic (all from stored result files).  python -m scripts.make_revision_artifacts"""
import os, json, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from src.common import ROOT, RESULTS
from src.visualization.figures import COL, MK, LAB, INK, MUTE, _save, short
CONF = os.path.join(ROOT, "results_confirm"); TAB = os.path.join(RESULTS, "tables"); os.makedirs(TAB, exist_ok=True)
pct = lambda x: f"{100 * x:.1f}"
main = pd.read_csv(os.path.join(RESULTS, "coverage_by_m_method.csv")); cf = pd.read_csv(os.path.join(CONF, "coverage_by_m_method_confirm.csv"))
cj = json.load(open(os.path.join(CONF, "confirmatory.json")))
# Table 7: confirmatory vs original coverage at m = 20
rows = []
for me in ("mol_boot", "mol_t", "clu_boot", "clu_cr_t", "clu_jack_t"):
    a = main[(main.method == me) & (main.m == 20)].iloc[0]; b = cf[(cf.method == me) & (cf.m == 20)].iloc[0]; pd_ = [v[me] for v in cj["per_dataset_m20"].values()]
    rows.append([LAB[me] + (" (post hoc)" if me == "clu_jack_t" else ""), f"{pct(a.coverage)} [{pct(a.ci_lo)}&ndash;{pct(a.ci_hi)}]", f"{pct(b.coverage)} [{pct(b.ci_lo)}&ndash;{pct(b.ci_hi)}]", f"{pct(min(pd_))}&ndash;{pct(max(pd_))}"])
pd.DataFrame(rows, columns=["Method", "Original, 11 datasets", "Confirmatory, 6 datasets", "Confirmatory range over datasets"]).to_csv(os.path.join(TAB, "table8_confirmatory.csv"), index=False)
# Table 8: calibration factors, LODO (original) and applied to confirmatory
kt = pd.read_csv(os.path.join(RESULTS, "calibration_lodo.csv")); ap = pd.read_csv(os.path.join(CONF, "calibration_applied_confirm.csv")); rows = []
for me, nm in (("clu_cr_t", "Cluster-robust t"), ("clu_jack_t", "Jackknife (post hoc)")):
    for m in (5, 10, 20, 40, 80, 160):
        k = kt[(kt.method == me) & (kt.m == m)]; a = ap[(ap.method == me) & (ap.m == m)]
        if k.empty: continue
        k = k.iloc[0]; a = a.iloc[0] if len(a) else None
        rows.append([nm, m, f"{k.k_median:.2f}", f"{int(k.n_datasets)} / {0 if a is None else int(a.n_datasets)}", f"{pct(k.cov_uncalibrated)} ({pct(k.cov_lodo_mean)}; min {pct(k.cov_lodo_min)})",
                     "" if a is None else f"{pct(a.cov_uncalibrated)}", "" if a is None else f"{pct(a.cov_calibrated)} (min {pct(a.cov_calibrated_min)})"])
pd.DataFrame(rows, columns=["Interval", "m", "k(m)", "Datasets orig. / conf.", "Original: uncalibrated (LODO calibrated)", "Confirmatory: uncalibrated", "Confirmatory: calibrated"]).to_csv(os.path.join(TAB, "table9_calibration.csv"), index=False)
# Table 9: fixed deterministic scaffold-split diagnostic
fs = pd.concat([pd.read_csv(os.path.join(RESULTS, "fixed_split_diagnostic.csv")), pd.read_csv(os.path.join(CONF, "fixed_split_diagnostic_confirm.csv"))])
g = fs.groupby(["clusters", "dataset"])[["n_test", "n_clusters", "singleton_frac", "icc", "deff_cr", "n_eff"]].median().reset_index(); rows = []
for c, lab in (("scaffold", "Bemis&ndash;Murcko scaffold"), ("butina_d04", "Butina, distance 0.4"), ("butina_d06", "Butina, distance 0.6")):
    x = g[g.clusters == c]
    rows.append([lab, f"{x.n_test.median():.0f}", f"{x.n_clusters.median():.0f}", f"{x.singleton_frac.median():.2f}", f"{x.icc.median():.2f}", f"{x.deff_cr.median():.2f}", f"{x.deff_cr.min():.2f}&ndash;{x.deff_cr.max():.2f}", f"{(x.n_eff / x.n_test).median():.2f}"])
pd.DataFrame(rows, columns=["Clusters", "Test molecules (median)", "Clusters (median)", "Singleton fraction", "ICC (median)", "DEFF (median)", "DEFF range over datasets", "n_eff / n (median)"]).to_csv(os.path.join(TAB, "table10_fixed_split.csv"), index=False)
# Table 10: transfer to Ki data and to new model families
EX = json.load(open(os.path.join(ROOT, "results_ext", "extension.json"))); ki = EX["ki"]; nm = EX["newmodels"]; rows = []
rows.append(["Ki datasets, five original models", ki["n"], pct(ki["cov20"]["mol_boot"]), pct(ki["cov20"]["clu_cr_t"]), f"{pct(ki['cal20']['clu_cr_t']['mean'])} (min {pct(ki['cal20']['clu_cr_t']['min'])})", f"{pct(ki['cal20']['clu_jack_t']['mean'])} (min {pct(ki['cal20']['clu_jack_t']['min'])})"])
for grp, lab in (("orig", "SVR and ExtraTrees, original datasets (k fitted here)"), ("conf", "SVR and ExtraTrees, confirmatory datasets"), ("ki", "SVR and ExtraTrees, Ki datasets")):
    x = nm["by_group"][grp]; rows.append([lab, x["n"], pct(x["mol_boot"]), pct(x["clu_cr_t"]), f"{pct(x['cal_cr_t'])} (min {pct(x['cal_cr_t_min'])})", f"{pct(x['cal_jk'])} (min {pct(x['cal_jk_min'])})"])
x = nm["not_fitted"]; rows.append(["SVR and ExtraTrees, the 12 datasets not used to fit k", x["n"], "", "", f"{pct(x['cal_cr_t'])} (min {pct(x['cal_cr_t_min'])})", f"{pct(x['cal_jk'])} (min {pct(x['cal_jk_min'])})"])
E2 = json.load(open(os.path.join(ROOT, "results_ext", "extension2.json"))); aq = E2["aq"]; gn = E2["gnn"]
rows.append(["AqSolDB (not ChEMBL), five original models; one dataset, mean over 25 model-seed cells", 1, pct(aq["cov20"]["mol_boot"]), pct(aq["cov20"]["clu_cr_t"]), pct(aq["cal20"]["clu_cr_t"]), pct(aq["cal20"]["clu_jack_t"])])
rows.append(["Graph network (2 seeds), all datasets", gn["n"], pct(gn["cov20"]["mol_boot"]), pct(gn["cov20"]["clu_cr_t"]), f"{pct(gn['cal20']['clu_cr_t']['mean'])} (min {pct(gn['cal20']['clu_cr_t']['min'])})", f"{pct(gn['cal20']['clu_jack_t']['mean'])} (min {pct(gn['cal20']['clu_jack_t']['min'])})"])
x = gn["not_fitted"]; rows.append(["Graph network (2 seeds), the 13 datasets not used to fit k", x["clu_cr_t"]["n"], "", "", f"{pct(x['clu_cr_t']['mean'])} (min {pct(x['clu_cr_t']['min'])})", f"{pct(x['clu_jack_t']['mean'])} (min {pct(x['clu_jack_t']['min'])})"])
pd.DataFrame(rows, columns=["Setting", "Datasets", "Molecule bootstrap", "Cluster-robust t, uncalibrated", "Cluster-robust t, calibrated", "Jackknife, calibrated"]).to_csv(os.path.join(TAB, "table11_extension.csv"), index=False)
# Figure 8
fig, ax = plt.subplots(1, 2, figsize=(9.2, 3.6), gridspec_kw=dict(width_ratios=[1, 1.15]))
a = ax[0]; ms = ["mol_boot", "clu_boot", "clu_cr_t", "clu_jack_t"]; ys = np.arange(len(ms))[::-1]
a.axvline(95, color=MUTE, lw=0.9, ls="--")
for y, me in zip(ys, ms):
    for off, dfc, fc, nm in ((0.13, main, COL[me], "Original (11)"), (-0.13, cf, "white", "Confirmatory (6)")):
        r = dfc[(dfc.method == me) & (dfc.m == 20)].iloc[0]
        a.errorbar(100 * r.coverage, y + off, xerr=[[100 * (r.coverage - r.ci_lo)], [100 * (r.ci_hi - r.coverage)]], fmt=MK[me], ms=7, mfc=fc, mec=COL[me], ecolor=COL[me], elinewidth=1.2, capsize=2.5, label=nm if me == "mol_boot" else None)
a.set_yticks(ys); a.set_yticklabels(["Molecule\nbootstrap", "Cluster\nbootstrap", "Cluster-robust t", "Jackknife\n(post hoc)"], fontsize=8); a.set_xlim(65, 100); a.set_xlabel("Coverage of nominal 95% interval, m = 20 (%)")
a.text(95.4, -0.42, "nominal 95%", color=MUTE, fontsize=7.5); a.set_ylim(-0.6, 3.5); h, l = a.get_legend_handles_labels(); a.legend(h, l, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False, fontsize=8)
for hh in a.get_legend().legend_handles: hh.set_color(MUTE)
b = ax[1]; b.axhline(95, color=MUTE, lw=0.9, ls="--")
for me, ls in (("clu_cr_t", "D"), ("clu_jack_t", "*")):
    k = pd.read_csv(os.path.join(RESULTS, "calibration_lodo.csv")); k = k[k.method == me]; q = ap[ap.method == me]; q = q[q.n_datasets >= 5]
    b.plot(k.m, 100 * k.cov_uncalibrated, ls=":", color=COL[me], lw=1.2, marker=ls, ms=5, mfc="white", label=f"{LAB[me].split(',')[0] if me=='clu_cr_t' else 'Jackknife'}, uncalibrated")
    b.plot(k.m, 100 * k.cov_lodo_mean, ls="-", color=COL[me], lw=1.6, marker=ls, ms=6, label="  calibrated, leave-one-dataset-out (orig.)")
    b.plot(q.m, 100 * q.cov_calibrated, ls="--", color=COL[me], lw=1.3, marker=ls, ms=7, mfc="white", label="  calibrated, applied to confirmatory")
b.set_xscale("log", base=2); b.set_xticks([5, 10, 20, 40, 80, 160]); b.set_xticklabels(["5", "10", "20", "40", "80", "160"]); b.set_ylim(80, 100); b.set_yticks([80, 85, 90, 95, 100]); b.set_xlabel("Test clusters m"); b.set_ylabel("Coverage (%)")
b.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False, fontsize=6.6, columnspacing=1.0, handlelength=2.4)
fig.subplots_adjust(top=0.78, wspace=0.28); _save(fig, "fig11_confirm_calibration"); print("ok")
