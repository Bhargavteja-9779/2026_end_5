"""Every number quoted in the manuscript is computed here from machine-generated result files (results/*.csv|json). No hand-typed results."""
import os, json, numpy as np, pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
R = os.path.join(ROOT, "results")
def p1(x): return f"{100*x:.1f}"
def short(d): return {"esol": "ESOL", "lipophilicity": "Lipophilicity", "freesolv": "FreeSolv", "bace": "BACE"}.get(d, d.replace("chembl_CHEMBL", "CHEMBL"))
METH = ["mol_boot", "mol_t", "clu_boot", "clu_cr_t", "clu_cr_z", "deff_icc", "clu_cr_fpc", "clu_jack_t"]

def sens(dirname):
    from src.statistics.analysis import load_long
    p = os.path.join(ROOT, dirname, "coverage")
    if not os.path.isdir(p) or not os.listdir(p): return None
    df = load_long(cov=p); h = df[(df.tag == "main") & (df.kind == "mae") & (df.m == 20) & (df.f <= 0.10)]
    return {me: float(h[h.method == me].groupby("dataset").coverage.mean().mean()) for me in METH}, int(h.groupby(["dataset", "seed"]).ngroups), int(h.dataset.nunique())

def compute():
    N = {}; S = json.load(open(os.path.join(R, "statistics.json")))
    cm = pd.read_csv(os.path.join(R, "coverage_by_m_method.csv"))
    for _, r in cm.iterrows():
        k = f"{r.method}_{int(r.m)}"; N[f"cov_{k}"] = p1(r.coverage); N[f"lo_{k}"] = p1(r.ci_lo); N[f"hi_{k}"] = p1(r.ci_hi); N[f"nds_{k}"] = int(r.n_datasets); N[f"wid_{k}"] = f"{r.width:.3f}"
    cd = pd.read_csv(os.path.join(R, "coverage_by_dataset_m20.csv"))
    for me in METH:
        g = cd[cd.method == me].set_index("dataset").coverage
        if len(g): N[f"dsmin_{me}"] = p1(g.min()); N[f"dsmin_{me}_name"] = short(g.idxmin()); N[f"dsmax_{me}"] = p1(g.max()); N[f"dsmax_{me}_name"] = short(g.idxmax()); N[f"dsmean_{me}"] = p1(g.mean())
    ab = cd.pivot(index="dataset", columns="method", values="width")
    for me in METH:
        if me in ab: N[f"wratio_{me}"] = f"{(ab[me] / ab['mol_boot']).median():.2f}"
    ic = pd.read_csv(os.path.join(R, "icc_deff_by_dataset_model.csv")); g = ic.groupby("dataset")[["icc", "deff"]].median()
    N["icc_med"] = f"{ic.icc.median():.2f}"; N["icc_min"] = f"{g.icc.min():.2f}"; N["icc_max"] = f"{g.icc.max():.2f}"; N["deff_min"] = f"{g.deff.min():.2f}"; N["deff_max"] = f"{g.deff.max():.2f}"
    N["deff_min_name"] = short(g.deff.idxmin()); N["deff_max_name"] = short(g.deff.idxmax()); N["deff_med"] = f"{ic.deff.median():.2f}"
    sec = pd.read_csv(os.path.join(R, "coverage_by_metric_m20.csv"), index_col=0)
    for kind in sec.index:
        for me in sec.columns: N[f"sec_{kind}_{me}"] = p1(sec.loc[kind, me])
    sp = pd.read_csv(os.path.join(R, "coverage_spearman_m20.csv"), index_col=0)
    N["sp_mol"] = p1(sp.mol_boot.mean()); N["sp_clu"] = p1(sp.clu_boot.mean()); N["sp_wr"] = f"{sp.w_ratio.median():.2f}"; N["sp_mol_min"] = p1(sp.mol_boot.min()); N["sp_clu_min"] = p1(sp.clu_boot.min()); N["sp_ndata"] = len(sp)
    for k, v in S.items():
        if k.startswith("mcnemar_"): N[f"mcn_{k[8:]}_cells"] = v["n_cells"]; N[f"mcn_{k[8:]}_sig"] = v["n_sig_holm"]; N[f"mcn_{k[8:]}_aonly"] = v["n_a_only_gt_b_only"]
        if k.startswith("dataset_level_"):
            kk = k[len("dataset_level_"):-len("_coverage_pp")]; N[f"dl_{kk}_pp"] = f"{v['mean_pp']:.1f}"; N[f"dl_{kk}_lo"] = f"{v['ci'][0]:.1f}"; N[f"dl_{kk}_hi"] = f"{v['ci'][1]:.1f}"; N[f"dl_{kk}_p"] = f"{v['wilcoxon_p']:.4f}"; N[f"dl_{kk}_n"] = v["n_datasets"]
    dg = pd.read_csv(os.path.join(R, "se_diagnostics.csv"))
    for m in (20, 80):
        g = dg[dg.m == m]
        for c in ["se_mean_over_sd_mol_t", "se_mean_over_sd_clu_cr_z", "se_mean_over_sd_deff_icc", "tail_mol_t", "tail_clu_cr_z", "se_cv_clu_cr_z", "skew", "excess_kurt"]: N[f"diag_{c}_{m}"] = f"{g[c].median():.2f}"
    ef = pd.read_csv(os.path.join(R, "efficiency.csv")).set_index("method")
    for me in ef.index: N[f"ms_{me}"] = f"{ef.loc[me, 'median_ms']:.2f}"
    vd = pd.read_csv(os.path.join(R, "variance_decomposition.csv")); N["vd_med"] = f"{vd.ratio_test_over_between.median():.0f}"; N["vd_min"] = f"{vd.ratio_test_over_between.min():.0f}"; N["vd_max"] = f"{vd.ratio_test_over_between.max():.0f}"
    for f_, v in S["exp5_lodo"]["feature_results"].items():
        N[f"lodo_{f_}_rmse"] = f"{v['lodo_rmse_log']:.3f}"; N[f"lodo_{f_}_base"] = f"{v['baseline_rmse_log']:.3f}"; N[f"lodo_{f_}_rho"] = f"{v['spearman']:.2f}"; N[f"lodo_{f_}_p"] = f"{v['perm_p']:.3f}"
    for me, d in S["exp8_error_analysis"].items():
        for mk, v in d.items():
            N[f"e8_{me}_{mk}_rho_max"] = f"{v['spearman_cov_vs_maxshare']:.2f}"; N[f"e8_{me}_{mk}_lt90"] = f"{100*v['frac_cells_below_0p90']:.0f}"; N[f"e8_{me}_{mk}_lt80"] = f"{100*v['frac_cells_below_0p80']:.0f}"; N[f"e8_{me}_{mk}_ge93"] = f"{100*v['frac_cells_ge_0p93']:.0f}"; N[f"e8_{me}_{mk}_n"] = v["n_cells"]
    for me, v in S["exp8b_error_concentration_posthoc"].items(): N[f"e8b_{me}_rho"] = f"{v['spearman_cov_vs_top5_share']:.2f}"; N[f"e8b_{me}_within"] = f"{v['spearman_within_dataset']:.2f}"; N[f"e8b_{me}_top5_vs_M"] = f"{v['spearman_top5_vs_n_clusters']:.2f}"
    raw = pd.read_csv(os.path.join(R, "raw_results.csv")); N["n_rows"] = f"{len(raw):,}"
    h = raw[(raw.tag == "main") & (raw.kind == "mae") & (raw.f <= 0.10)]
    N["n_cells_m20"] = int(h[(h.m == 20) & (h.method == "mol_boot")].shape[0]); N["n_pools"] = int(raw.groupby(["dataset", "seed"]).ngroups)
    # per-model spread at m=20
    pm = h[(h.m == 20)].groupby(["method", "series"]).coverage.mean().unstack()
    for me in ("mol_boot", "clu_cr_t", "clu_jack_t"): N[f"model_min_{me}"] = p1(pm.loc[me].min()); N[f"model_max_{me}"] = p1(pm.loc[me].max())
    t3 = pd.read_csv(os.path.join(R, 'tables', 'table3_per_dataset_m20.csv')); N['nS_min'] = f"{t3['Median n test'].min():.0f}"; N['nS_max'] = f"{t3['Median n test'].max():.0f}"
    for _, r in t3.iterrows():
        d = r["Dataset"]; N[f"d_{d}_mb"] = f"{r['Molecule bootstrap']:.1f}"; N[f"d_{d}_cb"] = f"{r['Cluster bootstrap']:.1f}"; N[f"d_{d}_cr"] = f"{r['Cluster-robust t']:.1f}"
    N["jackgain"] = f"{float(N['cov_clu_jack_t_20']) - float(N['cov_clu_cr_t_20']):.1f}"; N["jack_vs_mol"] = f"{float(N['cov_clu_jack_t_20']) - float(N['cov_mol_boot_20']):.1f}"
    N["neff_frac"] = f"{1 / float(N['deff_med']):.2f}"
    # H1 decision rule (pre-registered): upper bound of a binomial 95% interval below 0.95 in >= half of high-ICC cells
    c = h[(h.m == 20) & (h.method == "mol_boot")].copy(); c["ub"] = c.coverage + 1.96 * np.sqrt(c.coverage * (1 - c.coverage) / c.R)
    hi = c[c.icc_med >= c.icc_med.median()]; N["h1_all"] = f"{100 * (c.ub < 0.95).mean():.0f}"; N["h1_high"] = f"{100 * (hi.ub < 0.95).mean():.0f}"; N["h1_high_n"] = len(hi); N["h1_lt93"] = f"{100 * (c.coverage < 0.93).mean():.0f}"
    lowc = h[(h.m == 20) & (h.method == "clu_cr_t") & (h.coverage < 0.80)].groupby("dataset").size().sort_values(ascending=False)
    N["lowcells_text"] = ", ".join(f"{short(k)} ({v})" for k, v in lowc.items()); N["lowcells_n"] = int(lowc.sum())
    sgl = raw[(raw.tag == "singleton") & (raw.kind == "mae") & (raw.f <= 0.10)]
    N["sg_n_ds"] = int(sgl.dataset.nunique()); N["sg_m"] = int(sgl.m.iloc[0]); N["sg_ds_names"] = ", ".join(short(d) for d in sorted(sgl.dataset.unique()))
    for ca, g in sgl.groupby("ca"):
        for me in METH: N[f"sg_{ca}_{me}"] = p1(g[g.method == me].groupby("dataset").coverage.mean().mean())
        N[f"sg_{ca}_deff"] = f"{g.deff_med.median():.2f}"; N[f"sg_{ca}_icc"] = f"{g.icc_med.median():.2f}"; N[f"sg_{ca}_mA"] = f"{g.mA_med.median():.0f}"; N[f"sg_{ca}_nS"] = f"{g.nS_med.median():.0f}"
    import glob
    pr = []; icc_k = {"mae": [], "dmae": []}
    for f in sorted(glob.glob(os.path.join(R, "predictions", "*_s[0-9].npz"))):
        z = np.load(f); mod = [str(m) for m in z["models"]]; e = np.abs(z["preds"] - z["y"])
        for a, b in (("rf", "lgbm"), ("rf", "ridge"), ("knn", "rf"), ("lgbm", "mlp")): pr.append(np.corrcoef(e[mod.index(a)], e[mod.index(b)])[0, 1])
    for f in glob.glob(os.path.join(R, "coverage", "*_main_scaffold_scaffold_m20_n0_B500.npz")):
        z = np.load(f, allow_pickle=True)
        for k, n in enumerate(str(x) for x in z["names"]):
            if n.split(":")[0] in icc_k: icc_k[n.split(":")[0]].append(float(np.median(z["icc"][:, k])))
    N["pair_corr_med"] = f"{np.median(pr):.2f}"; N["icc_dmae"] = f"{np.median(icc_k['dmae']):.2f}"; N["icc_mae_cells"] = f"{np.median(icc_k['mae']):.2f}"
    bb = h[(h.m == 20) & (h.method == "mol_boot")].copy(); bb["rb"] = bb.bias / np.sqrt(np.maximum(bb.rmse_err ** 2 - bb.bias ** 2, 1e-12))
    N["bias_abs_med"] = f"{bb.rb.abs().median():.2f}"; N["bias_gt25"] = f"{100 * (bb.rb.abs() > 0.25).mean():.0f}"
    # fixed-dataset coverage-vs-m (datasets that reach m=160 / m=80)
    for tag, mmax in (("fx3", 160), ("fx6", 80)):
        dsx = sorted(h[h.m == mmax].dataset.unique()); N[f"{tag}_n"] = len(dsx); N[f"{tag}_names"] = ", ".join(short(d) for d in dsx)
        g = h[h.dataset.isin(dsx)].groupby(["method", "m", "dataset"]).coverage.mean().groupby(["method", "m"]).mean()
        for (me, mm), v in g.items(): N[f"{tag}_{me}_{mm}"] = p1(v)
    # B sensitivity (seed 0 only)
    b = raw[(raw.kind == "mae") & (raw.m == 20) & (raw.cs == "scaffold") & (raw.ca == "scaffold") & (raw.noise == 0) & (raw.seed == 0) & (raw.f <= 0.10)]
    for B in (200, 500, 2000):
        g = b[b.B == B]
        for me in ("mol_boot", "clu_boot"): N[f"B{B}_{me}"] = p1(g[g.method == me].groupby("dataset").coverage.mean().mean())
    # misspecification / noise
    ms = raw[(raw.kind == "mae") & (raw.m == 20) & (raw.f <= 0.10) & (raw.tag.isin(["misspec", "noise"]))]
    for (tag, cs, ca), g in ms.groupby(["tag", "cs", "ca"]):
        for me in ("mol_boot", "clu_boot", "clu_cr_t", "clu_jack_t"): N[f"rob_{tag}_{cs}_{ca}_{me}"] = p1(g[g.method == me].groupby("dataset").coverage.mean().mean())
    # data audit
    au = [r for r in json.load(open(os.path.join(ROOT, "data", "processed", "DATA_AUDIT.json"))) if "n_final" in r]
    N["n_datasets"] = len(au); N["n_mols_total"] = f"{sum(r['n_final'] for r in au):,}"; N["n_min_mols"] = min(r["n_final"] for r in au); N["n_max_mols"] = max(r["n_final"] for r in au)
    N["singleton_min"] = f"{100*min(r['scaffold_singleton_frac_of_clusters'] for r in au):.0f}"; N["singleton_max"] = f"{100*max(r['scaffold_singleton_frac_of_clusters'] for r in au):.0f}"
    for tag, d in (("f30", "results_frac30"), ("f70", "results_frac70")):
        s_ = sens(d)
        if s_:
            for me, v in s_[0].items(): N[f"{tag}_{me}"] = p1(v)
            N[f"{tag}_pools"] = s_[1]
    # ---- revision: confirmatory replication (Amendment 4), calibrated intervals, fixed-split diagnostic ----
    CF = os.path.join(ROOT, "results_confirm"); cj = json.load(open(os.path.join(CF, "confirmatory.json"))); cfm = pd.read_csv(os.path.join(CF, "coverage_by_m_method_confirm.csv"))
    N["cf_n"] = cj["n_datasets"]; N["cf_names"] = ", ".join(short(d) for d in cj["datasets"])
    auc = [r for r in json.load(open(os.path.join(CF if False else os.path.join(ROOT, "data", "processed_confirm"), "DATA_AUDIT.json"))) if "n_final" in r]
    N["cf_mols"] = f"{sum(r['n_final'] for r in auc):,}"; N["cf_mols_min"] = min(r["n_final"] for r in auc); N["cf_mols_max"] = max(r["n_final"] for r in auc)
    for me in ("mol_boot", "mol_t", "clu_boot", "clu_cr_t", "clu_jack_t"):
        N[f"cf_cov_{me}"] = p1(cj["coverage_m20"][me]); r_ = cfm[(cfm.method == me) & (cfm.m == 20)].iloc[0]; N[f"cf_lo_{me}"] = p1(r_.ci_lo); N[f"cf_hi_{me}"] = p1(r_.ci_hi)
        v = [d[me] for d in cj["per_dataset_m20"].values()]; N[f"cf_min_{me}"] = p1(min(v)); N[f"cf_max_{me}"] = p1(max(v))
    g_ = cj["gain_cr_t_minus_mol_boot_pp"]; N["cf_gain"], N["cf_gain_lo"], N["cf_gain_hi"] = (f"{x:.1f}" for x in g_)
    g_ = cj["gain_jack_minus_cr_t_pp"]; N["cf_jgain"], N["cf_jgain_lo"], N["cf_jgain_hi"] = (f"{x:.1f}" for x in g_)
    for c_ in ("C1_mol_boot_lt_90", "C2_cluster_lt_93", "C3_jack_ge_cr_plus_2pp_and_lt_93", "C4_cr_t_minus_mol_boot_ge_5pp"): N["cf_" + c_[:2]] = "held" if cj[c_] else "did not hold"
    N["cf_icc"] = f"{cj['median_icc']:.2f}"; N["cf_deff"] = f"{cj['median_deff']:.2f}"
    dfc = pd.DataFrame(cj["icc_deff_by_dataset"]).T; N["cf_deff_min"] = f"{dfc.deff_med.min():.2f}"; N["cf_deff_max"] = f"{dfc.deff_med.max():.2f}"
    kt = pd.read_csv(os.path.join(R, "calibration_lodo.csv")); ap = pd.read_csv(os.path.join(CF, "calibration_applied_confirm.csv"))
    for _, r_ in kt.iterrows():
        t_ = "cr" if r_.method == "clu_cr_t" else "jk"; N[f"k_{t_}_{int(r_.m)}"] = f"{r_.k_median:.2f}"; N[f"kmin_{t_}_{int(r_.m)}"] = f"{r_.k_min:.2f}"; N[f"kmax_{t_}_{int(r_.m)}"] = f"{r_.k_max:.2f}"
        N[f"lodo_{t_}_{int(r_.m)}"] = p1(r_.cov_lodo_mean); N[f"lodomin_{t_}_{int(r_.m)}"] = p1(r_.cov_lodo_min); N[f"lodo90_{t_}_{int(r_.m)}"] = f"{100 * r_.frac_datasets_ge90:.0f}"
    for _, r_ in ap.iterrows():
        t_ = "cr" if r_.method == "clu_cr_t" else "jk"; N[f"cal_{t_}_{int(r_.m)}"] = p1(r_.cov_calibrated); N[f"calmin_{t_}_{int(r_.m)}"] = p1(r_.cov_calibrated_min); N[f"calun_{t_}_{int(r_.m)}"] = p1(r_.cov_uncalibrated)
    N["cal_wratio_cr"] = f"{float(N['wratio_clu_cr_t']) * float(N['k_cr_20']):.2f}"; N["cal_wratio_jk"] = f"{float(N['wratio_clu_jack_t']) * float(N['k_jk_20']):.2f}"
    fs = pd.concat([pd.read_csv(os.path.join(R, "fixed_split_diagnostic.csv")), pd.read_csv(os.path.join(CF, "fixed_split_diagnostic_confirm.csv"))])
    gf = fs.groupby(["clusters", "dataset"])[["n_test", "icc", "deff_cr", "n_eff"]].median().reset_index(); N["fs_n"] = int(gf.dataset.nunique())
    for c_, t_ in (("scaffold", "sc"), ("butina_d04", "b4"), ("butina_d06", "b6")):
        x = gf[gf.clusters == c_]; N[f"fs_{t_}_deff"] = f"{x.deff_cr.median():.2f}"; N[f"fs_{t_}_deff_min"] = f"{x.deff_cr.min():.2f}"; N[f"fs_{t_}_deff_max"] = f"{x.deff_cr.max():.2f}"; N[f"fs_{t_}_icc"] = f"{x.icc.median():.2f}"
        N[f"fs_{t_}_gt12"] = f"{(x.deff_cr > 1.2).sum()}"; N[f"fs_{t_}_neff"] = f"{(x.n_eff / x.n_test).median():.2f}"
    N["fs_ntest_min"] = int(gf.n_test.min()); N["fs_ntest_max"] = int(gf.n_test.max()); N["fs_ntest_med"] = f"{gf.n_test.median():.0f}"
    # ---- Amendment 5: Ki datasets and new model families
    EX = json.load(open(os.path.join(ROOT, "results_ext", "extension.json"))); ki = EX["ki"]; nm = EX["newmodels"]
    aki = [r for r in json.load(open(os.path.join(ROOT, "data", "processed_ki", "DATA_AUDIT.json"))) if "n_final" in r]
    N["ki_n"] = ki["n"]; N["ki_names"] = ", ".join(short(d) for d in ki["datasets"]); N["ki_mols"] = f"{sum(r['n_final'] for r in aki):,}"
    for me in ("mol_boot", "mol_t", "clu_boot", "clu_cr_t", "clu_jack_t"):
        N[f"ki_cov_{me}"] = p1(ki["cov20"][me]); N[f"ki_min_{me}"] = p1(ki["ds_range20"][me][0]); N[f"ki_max_{me}"] = p1(ki["ds_range20"][me][1])
    N["ki_lo_mol_boot"], N["ki_hi_mol_boot"] = p1(ki["ci20"]["mol_boot"][0]), p1(ki["ci20"]["mol_boot"][1])
    for me, t_ in (("clu_cr_t", "cr"), ("clu_jack_t", "jk")): N[f"ki_cal_{t_}"] = p1(ki["cal20"][me]["mean"]); N[f"ki_calmin_{t_}"] = p1(ki["cal20"][me]["min"])
    N["ki_icc"] = f"{ki['icc']:.2f}"; N["ki_deff"] = f"{ki['deff']:.2f}"
    for e in ("E1", "E2", "E3"): N["ex_" + e] = "held" if EX[e] else "did not hold"
    N["nm_n"] = nm["n"]
    for me in ("mol_boot", "clu_boot", "clu_cr_t", "clu_jack_t"): N[f"nm_cov_{me}"] = p1(nm["cov20"][me])
    for ser in ("svr", "et"): N[f"nm_{ser}_mol_boot"] = p1(nm["cov20_by_model"][ser]["mol_boot"]); N[f"nm_{ser}_clu_cr_t"] = p1(nm["cov20_by_model"][ser]["clu_cr_t"])
    N["nm_cal_cr"] = p1(nm["cal20"]["clu_cr_t"]["mean"]); N["nm_calmin_cr"] = p1(nm["cal20"]["clu_cr_t"]["min"]); N["nm_cal_jk"] = p1(nm["cal20"]["clu_jack_t"]["mean"]); N["nm_calmin_jk"] = p1(nm["cal20"]["clu_jack_t"]["min"])
    nf = nm["not_fitted"]; N["nm_nf_n"] = nf["n"]; N["nm_nf_cr"] = p1(nf["cal_cr_t"]); N["nm_nf_crmin"] = p1(nf["cal_cr_t_min"]); N["nm_nf_jk"] = p1(nf["cal_jk"]); N["nm_nf_jkmin"] = p1(nf["cal_jk_min"])
    # ---- Amendment 6: AqSolDB and graph neural network
    E2 = json.load(open(os.path.join(ROOT, "results_ext", "extension2.json"))); aq = E2["aq"]; gn = E2["gnn"]
    aqa = [r for r in json.load(open(os.path.join(ROOT, "data", "processed_aq", "DATA_AUDIT.json"))) if "n_final" in r][0]
    N["aq_mols"] = f"{aqa['n_final']:,}"; N["aq_raw"] = f"{aqa['n_unique_molecules']:,}"; N["aq_scaf"] = f"{aqa['scaffold_n_clusters']:,}"
    for me in ("mol_boot", "clu_boot", "clu_cr_t", "clu_jack_t"): N[f"aq_cov_{me}"] = p1(aq["cov20"][me])
    N["aq_icc"] = f"{aq['icc']:.2f}"; N["aq_deff"] = f"{aq['deff']:.2f}"; N["aq_cells"] = aq["n_cells"]
    N["aq_cr_lo"], N["aq_cr_hi"] = p1(aq["cell_range20"]["clu_cr_t"][0]), p1(aq["cell_range20"]["clu_cr_t"][1])
    for m_ in (5, 10, 20, 40, 80, 160): N[f"aq_cal_cr_{m_}"] = p1(aq["cal_by_m"]["clu_cr_t"][str(m_)]); N[f"aq_cal_jk_{m_}"] = p1(aq["cal_by_m"]["clu_jack_t"][str(m_)])
    N["aq_cal_cr"] = N["aq_cal_cr_20"]; N["aq_cal_jk"] = N["aq_cal_jk_20"]; N["aq_svret_mol"] = p1(aq["svr_et_cov20"]["mol_boot"]); N["aq_svret_cal"] = p1(aq["svr_et_cal20"]["clu_cr_t"])
    N["gnn_n"] = gn["n"]
    for me in ("mol_boot", "clu_boot", "clu_cr_t", "clu_jack_t"): N[f"gnn_cov_{me}"] = p1(gn["cov20"][me])
    N["gnn_lo_mol_boot"], N["gnn_hi_mol_boot"] = p1(gn["ci"]["mol_boot"][0]), p1(gn["ci"]["mol_boot"][1])
    N["gnn_cal_cr"] = p1(gn["cal20"]["clu_cr_t"]["mean"]); N["gnn_calmin_cr"] = p1(gn["cal20"]["clu_cr_t"]["min"]); N["gnn_cal_jk"] = p1(gn["cal20"]["clu_jack_t"]["mean"]); N["gnn_calmin_jk"] = p1(gn["cal20"]["clu_jack_t"]["min"])
    nfg = gn["not_fitted"]; N["gnn_nf_n"] = nfg["clu_cr_t"]["n"]; N["gnn_nf_cr"] = p1(nfg["clu_cr_t"]["mean"]); N["gnn_nf_crmin"] = p1(nfg["clu_cr_t"]["min"]); N["gnn_nf_jk"] = p1(nfg["clu_jack_t"]["mean"]); N["gnn_nf_jkmin"] = p1(nfg["clu_jack_t"]["min"])
    for e in ("A1", "A2", "G1", "G2"): N["ex2_" + e] = "held" if E2[e] else "did not hold"
    # ---- Amendment 7: paired differences
    PC = json.load(open(os.path.join(ROOT, "results_ext", "paired_calibration.json")))
    N["pc_n"] = PC["new"]["clu_cr_t"]["20"]["n"]; N["pc_mol_boot"] = p1(PC["mol_boot_new20"]); N["pc_cr_unc"] = p1(PC["new"]["clu_cr_t"]["20"]["uncal"]); N["pc_jk_unc"] = p1(PC["new"]["clu_jack_t"]["20"]["uncal"])
    for me, t_ in (("clu_cr_t", "cr"), ("clu_jack_t", "jk")):
        for m_ in (5, 20, 40, 80): N[f"pc_{t_}_cal_{m_}"] = p1(PC["new"][me][str(m_)]["cal"]); N[f"pc_{t_}_min_{m_}"] = p1(PC["new"][me][str(m_)]["mn"])
        N[f"pc_k_{t_}_20"] = f"{PC['k'][me]['20']:.2f}"; N[f"pc_k_{t_}_5"] = f"{PC['k'][me]['5']:.2f}"; N[f"pc_lodo_{t_}_20"] = p1(PC["lodo"][me]["20"]["mean"]); N[f"pc_lodomin_{t_}_20"] = p1(PC["lodo"][me]["20"]["min"])
        N[f"pc_sv_{t_}"] = p1(PC["svret_new20"][me]["cal"]); N[f"pc_svmin_{t_}"] = p1(PC["svret_new20"][me]["mn"]); N[f"pc_svuncal_{t_}"] = p1(PC["svret_new20"][me]["uncal"])
    N["pc_sv_mol"] = p1(PC["svret_mol_boot20"])
    for e in ("P1", "P2", "P3"): N["ex3_" + e] = "held" if PC[e] else "did not hold"
    return N
if __name__ == "__main__":
    import sys; sys.path.insert(0, ROOT); N = compute(); print(len(N), "numbers"); print({k: N[k] for k in list(N)[:6]})
