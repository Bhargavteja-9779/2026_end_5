"""Stage C: aggregate per-draw results into machine-readable tables/statistics (results/*.csv, results/statistics.json)."""
import os, glob, json, numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.contingency_tables import mcnemar
from statsmodels.stats.multitest import multipletests
from src.common import ROOT, RESULTS, load_config, rng_for
COV = os.path.join(RESULTS, "coverage"); RES = RESULTS

def load_long(cov=None):
    rows = []
    for f in sorted(glob.glob(os.path.join(cov or COV, "*.npz"))):
        if f.endswith("_spearman.npz"): continue
        z = np.load(f, allow_pickle=True); names, methods = z["names"], z["methods"]; hits, width, err, icc, deff, theta = (z[k] for k in ("hits", "width", "err", "icc", "deff", "theta"))   # decompress once
        R = hits.shape[0]; nS, mA, ms = z["nS"], z["mA"], z["maxshare"]
        base = dict(dataset=str(z["dataset"]), seed=int(z["seed"]), tag=str(z["tag"]), cs=str(z["cs"]), ca=str(z["ca"]), m=int(z["m"]), noise=int(z["noise"]), B=int(z["B"]),
                    M=int(z["M"]), f=float(z["f"]), R=R, nS_med=float(np.median(nS)), mA_med=float(np.median(mA)), maxshare_med=float(np.median(ms)))
        cov = hits.mean(0); wmean = np.nanmean(width, 0); wmed = np.nanmedian(width, 0); nanf = np.isnan(width).mean(0); bias = err.mean(0); rm = np.sqrt((err.astype(float) ** 2).mean(0)); im = np.median(icc, 0); dm = np.median(deff, 0)
        for k, nm in enumerate(names):
            kind, who = str(nm).split(":")
            for j, me in enumerate(methods):
                rows.append(dict(base, kind=kind, series=who, method=str(me), coverage=float(cov[j, k]), width=float(wmean[j, k]), width_med=float(wmed[j, k]), nan_frac=float(nanf[j, k]),
                                 bias=float(bias[k]), rmse_err=float(rm[k]), icc_med=float(im[k]), deff_med=float(dm[k]), theta=float(theta[k])))
    return pd.DataFrame(rows)

def boot_over_datasets(per_ds, B=5000, seed=0):
    """Percentile bootstrap over datasets (the unit of generalisation) of the mean of per-dataset values."""
    rng = rng_for(load_config()["master_seed"], "dsboot", seed); v = np.asarray(per_ds, float); idx = rng.integers(0, len(v), (B, len(v)))
    bs = v[idx].mean(1); return float(v.mean()), float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))

def mcnemar_cells(method_a, method_b, kind="mae", m=20, tag="main"):
    """Per-cell McNemar (unit = test draw) on hits; Holm-corrected over all cells; returns list of dict."""
    rows = []
    for f in sorted(glob.glob(os.path.join(COV, f"*_{tag}_scaffold_scaffold_m{m}_n0_B*.npz"))):
        z = np.load(f, allow_pickle=True)
        if float(z["f"]) > 0.10: continue
        names, methods = [str(x) for x in z["names"]], [str(x) for x in z["methods"]]; ja, jb = methods.index(method_a), methods.index(method_b); H = z["hits"]
        for k, nm in enumerate(names):
            if not nm.startswith(kind + ":"): continue
            a, b = H[:, ja, k].astype(bool), H[:, jb, k].astype(bool)
            tab = [[(a & b).sum(), (a & ~b).sum()], [(~a & b).sum(), (~a & ~b).sum()]]
            p = mcnemar(tab, exact=True).pvalue if (tab[0][1] + tab[1][0]) > 0 else 1.0
            rows.append(dict(dataset=str(z["dataset"]), seed=int(z["seed"]), series=nm, a_only=int(tab[0][1]), b_only=int(tab[1][0]), p=float(p)))
    if rows:
        adj = multipletests([r["p"] for r in rows], method="holm")[1]
        for r, q in zip(rows, adj): r["p_holm"] = float(q)
    return rows

def main():
    os.makedirs(RES, exist_ok=True); df = load_long(); df.to_csv(os.path.join(RES, "raw_results.csv"), index=False)
    S = {}
    head = df[(df.tag == "main") & (df.kind == "mae") & (df.f <= 0.10)]
    S["n_rows_raw_results"] = len(df)
    # --- Exp 2: headline coverage by method and m (dataset-level mean, bootstrap over datasets)
    out = []
    for (m, me), g in head.groupby(["m", "method"]):
        per_ds = g.groupby("dataset").coverage.mean(); mean, lo, hi = boot_over_datasets(per_ds.values)
        out.append(dict(m=m, method=me, n_datasets=len(per_ds), coverage=mean, ci_lo=lo, ci_hi=hi, width=g.width.mean()))
    pd.DataFrame(out).to_csv(os.path.join(RES, "coverage_by_m_method.csv"), index=False)
    # --- per dataset table at m=20
    pd.DataFrame(head[head.m == 20].groupby(["dataset", "method"]).agg(coverage=("coverage", "mean"), width=("width", "mean"), icc=("icc_med", "median"),
                 deff=("deff_med", "median"), nS=("nS_med", "median"), cells=("coverage", "size")).reset_index()).to_csv(os.path.join(RES, "coverage_by_dataset_m20.csv"), index=False)
    # --- secondary metrics (RMSE = 'mse' series, paired MAE difference = 'dmae') and Spearman
    sec = df[(df.tag == "main") & (df.f <= 0.10) & (df.m == 20) & df.kind.isin(["mae", "mse", "dmae"])].groupby(["kind", "method", "dataset"]).coverage.mean().groupby(["kind", "method"]).mean().unstack("method")
    sec.to_csv(os.path.join(RES, "coverage_by_metric_m20.csv"))
    sp = []
    for f in sorted(glob.glob(os.path.join(COV, "*_spearman.npz"))):
        z = np.load(f, allow_pickle=True); h = z["hits"]; sp.append(dict(dataset=str(z["dataset"]), seed=int(z["seed"]), mol_boot=float(h[:, 0].mean()), clu_boot=float(h[:, 1].mean()), w_ratio=float(np.nanmedian(z["width"][:, 1] / z["width"][:, 0]))))
    if sp: pd.DataFrame(sp).groupby("dataset").mean(numeric_only=True).to_csv(os.path.join(RES, "coverage_spearman_m20.csv"))
    # --- Exp 1: ICC / DEFF by dataset x model (m = 20, cluster-robust)
    e1 = head[(head.m == 20) & (head.method == "clu_cr_t")].groupby(["dataset", "series"]).agg(icc=("icc_med", "median"), deff=("deff_med", "median")).reset_index()
    e1.to_csv(os.path.join(RES, "icc_deff_by_dataset_model.csv"), index=False)
    # --- paired comparisons (McNemar per cell, Holm) + dataset-level Wilcoxon
    for a, b in [("mol_boot", "clu_cr_t"), ("mol_boot", "clu_boot"), ("clu_cr_t", "clu_boot")]:
        rows = mcnemar_cells(a, b); S[f"mcnemar_{a}_vs_{b}"] = dict(n_cells=len(rows), n_sig_holm=int(sum(r["p_holm"] < 0.05 for r in rows)),
                                                                    n_a_only_gt_b_only=int(sum(r["a_only"] > r["b_only"] for r in rows)))
        pd.DataFrame(rows).to_csv(os.path.join(RES, f"mcnemar_{a}_vs_{b}.csv"), index=False)
        g = head[(head.m == 20) & head.method.isin([a, b])].groupby(["dataset", "method"]).coverage.mean().unstack()
        if len(g) >= 6:
            d = (g[b] - g[a]) * 100; w = stats.wilcoxon(d, alternative="two-sided") if (d != 0).any() else None
            mean, lo, hi = boot_over_datasets(d.values)
            S[f"dataset_level_{b}_minus_{a}_coverage_pp"] = dict(n_datasets=len(d), mean_pp=mean, ci=[lo, hi], wilcoxon_p=None if w is None else float(w.pvalue),
                                                                 matched_pairs_rank_biserial=None if w is None else float(1 - 2 * w.statistic / (len(d) * (len(d) + 1) / 2)))
    json.dump(S, open(os.path.join(RES, "statistics.json"), "w"), indent=1, default=float)
    from src.statistics import extra; extra.main(df); return df

if __name__ == "__main__": main()
