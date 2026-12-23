"""Exp 5 (leave-one-dataset-out DEFF prediction), Exp 6 (computational cost), Exp 7 (training vs test-sampling variance)."""
import os, glob, json, time, numpy as np, pandas as pd
from scipy import stats
from src.common import ROOT, RESULTS, load_config, rng_for
from src.statistics.intervals import all_intervals, METHODS

def pool_descriptors():
    rows = []
    for f in sorted(glob.glob(os.path.join(RESULTS, "predictions", "*_s0.npz"))):
        z = np.load(f); name = os.path.basename(f)[:-7]; sc = z["scaffold"]; _, cnt = np.unique(sc, return_counts=True); n = len(sc)
        srt = np.sort(cnt); gini = 1 - 2 * ((srt.cumsum() - srt / 2).sum() / (srt.sum() * len(srt)))
        rows.append(dict(dataset=name, pool_n=n, pool_clusters=len(cnt), mean_cluster_size=n / len(cnt), singleton_frac=float((cnt == 1).mean()), gini=float(gini), max_share=float(cnt.max() / n)))
    return pd.DataFrame(rows)

def exp5_lodo(df_long, m=20):
    d = df_long[(df_long.tag == "main") & (df_long.kind == "mae") & (df_long.method == "clu_cr_t") & (df_long.m == m) & (df_long.f <= 0.10)]
    y = d.groupby("dataset").deff_med.mean().rename("deff").reset_index(); X = pool_descriptors().merge(y, on="dataset")
    out = {"n_datasets": len(X), "feature_results": {}}; yv = np.log(X.deff.values)
    for feat in ["mean_cluster_size", "singleton_frac", "gini", "max_share"]:
        xv = X[feat].values; pred = np.zeros(len(X))
        for i in range(len(X)):
            tr = np.arange(len(X)) != i; b = np.polyfit(xv[tr], yv[tr], 1); pred[i] = np.polyval(b, xv[i])
        base = np.array([yv[np.arange(len(X)) != i].mean() for i in range(len(X))])
        rho = stats.spearmanr(pred, yv).statistic; rng = rng_for(load_config()["master_seed"], "lodo", feat)
        perm = np.array([stats.spearmanr(pred, rng.permutation(yv)).statistic for _ in range(5000)])
        out["feature_results"][feat] = dict(lodo_rmse_log=float(np.sqrt(((pred - yv) ** 2).mean())), baseline_rmse_log=float(np.sqrt(((base - yv) ** 2).mean())),
                                           spearman=float(rho), perm_p=float((np.abs(perm) >= abs(rho)).mean()))
    X.to_csv(os.path.join(RESULTS, "dataset_descriptors.csv"), index=False); return out

def exp6_efficiency(reps=30):
    """Wall-clock per method for one test set (n~200 molecules, 20 clusters, 14 loss series, B=500)."""
    rng = np.random.default_rng(0); m = 20; sizes = rng.integers(5, 16, m); inv = np.repeat(np.arange(m), sizes); L = rng.gamma(2.0, 0.3, (len(inv), 14)); rows = []
    for me in METHODS:
        ts = []
        for _ in range(reps):
            t = time.perf_counter(); all_intervals(L, inv, 500, rng, methods=[me], M=300); ts.append(time.perf_counter() - t)
        rows.append(dict(method=me, n=len(inv), clusters=m, series=14, B=500, median_ms=1e3 * float(np.median(ts)), iqr_ms=[1e3 * float(np.quantile(ts, .25)), 1e3 * float(np.quantile(ts, .75))]))
    pd.DataFrame(rows).to_csv(os.path.join(RESULTS, "efficiency.csv"), index=False); return rows

def exp7_variance(m=20):
    """Between-split variance of pool MAE (training set AND pool composition vary with the split seed) vs within-split test-sampling variance at m clusters."""
    rows = []
    for dsf in sorted({os.path.basename(f).rsplit("_s", 1)[0] for f in glob.glob(os.path.join(RESULTS, "predictions", "*_s[0-9].npz"))}):
        thetas, within = [], []
        for s in range(5):
            f = os.path.join(RESULTS, "predictions", f"{dsf}_s{s}.npz"); c = glob.glob(os.path.join(RESULTS, "coverage", f"{dsf}_s{s}_main_scaffold_scaffold_m{m}_n0_B500.npz"))
            if not os.path.exists(f) or not c: continue
            z = np.load(f); zc = np.load(c[0], allow_pickle=True); k = [str(x) for x in zc["names"]].index("mae:rf")
            thetas.append(float(zc["theta"][k])); within.append(float(zc["err"][:, k].var(ddof=1)))
        if len(thetas) >= 3: rows.append(dict(dataset=dsf, model="rf", m=m, n_splits=len(thetas), var_between_split=float(np.var(thetas, ddof=1)), var_test_sampling=float(np.mean(within))))
    if not rows: return pd.DataFrame(columns=["dataset", "ratio_test_over_between"])
    d = pd.DataFrame(rows); d["ratio_test_over_between"] = d.var_test_sampling / d.var_between_split; d.to_csv(os.path.join(RESULTS, "variance_decomposition.csv"), index=False); return d

def exp8_error_analysis(df, methods=("clu_cr_t", "clu_boot", "clu_jack_t")):
    """Which cells fail? Rank association (across cells at fixed m, f<=0.10) between coverage and (i) largest-cluster share of the test set, (ii) test-set size; plus failure rates."""
    out = {}
    for me in methods:
        s = df[(df.tag == "main") & (df.kind == "mae") & (df.method == me) & (df.f <= 0.10)]; r = {}
        for m in (20, 80):
            g = s[s.m == m]
            if len(g) > 10:
                r[f"m{m}"] = dict(n_cells=len(g), spearman_cov_vs_maxshare=float(stats.spearmanr(g.coverage, g.maxshare_med).statistic), spearman_cov_vs_nS=float(stats.spearmanr(g.coverage, g.nS_med).statistic),
                                  frac_cells_below_0p90=float((g.coverage < 0.90).mean()), frac_cells_below_0p80=float((g.coverage < 0.80).mean()), frac_cells_ge_0p93=float((g.coverage >= 0.93).mean()))
        out[me] = r
    return out

def exp8b_error_concentration(df, m=20):
    """POST HOC exploratory. Is low coverage explained by how concentrated the pool's total absolute error is in a few scaffold clusters?
    Per pool (dataset, seed) and model: share of total |error| carried by the 5 largest-loss clusters; Spearman vs cluster-robust / jackknife coverage at m clusters."""
    rows = []
    for f in sorted(glob.glob(os.path.join(RESULTS, "predictions", "*_s[0-9].npz"))):
        z = np.load(f); name = os.path.basename(f)[:-4]; ds, sd = name.rsplit("_s", 1); sc = z["scaffold"]; models = [str(x) for x in z["models"]]
        for k, mo in enumerate(models):
            a = np.abs(z["preds"][k] - z["y"]); tot = pd.Series(a).groupby(sc).sum().values; srt = np.sort(tot)[::-1]
            rows.append(dict(dataset=ds, seed=int(sd), series=mo, top5_share=float(srt[:5].sum() / srt.sum()), n_clusters=len(srt)))
    c = pd.DataFrame(rows)
    out = {}
    for me in ("clu_cr_t", "clu_jack_t", "clu_boot"):
        s_ = df[(df.tag == "main") & (df.kind == "mae") & (df.method == me) & (df.f <= 0.10) & (df.m == m)][["dataset", "seed", "series", "coverage"]].merge(c, on=["dataset", "seed", "series"])
        dm = s_.assign(cov_c=s_.coverage - s_.groupby("dataset").coverage.transform("mean"), top_c=s_.top5_share - s_.groupby("dataset").top5_share.transform("mean"))
        out[me] = dict(n_cells=len(s_), spearman_cov_vs_top5_share=float(stats.spearmanr(s_.coverage, s_.top5_share).statistic), spearman_cov_vs_n_clusters=float(stats.spearmanr(s_.coverage, s_.n_clusters).statistic),
                       spearman_within_dataset=float(stats.spearmanr(dm.cov_c, dm.top_c).statistic), spearman_top5_vs_n_clusters=float(stats.spearmanr(s_.top5_share, s_.n_clusters).statistic))
    c.to_csv(os.path.join(RESULTS, "error_concentration.csv"), index=False); return out

def main(df_long):
    """Quick mode (3 datasets, 1 seed) cannot support some analyses (variance decomposition needs >= 2 seeds, LODO needs >= 5 datasets): those are skipped and recorded.
    In full mode any failure raises."""
    quick = RESULTS.rstrip("/").endswith("quick"); S = json.load(open(os.path.join(RESULTS, "statistics.json")))
    def run(name, fn):
        try: S[name] = fn()
        except Exception as e:
            if not quick: raise
            S[name] = f"skipped in quick mode: {type(e).__name__}: {e}"
    run("exp5_lodo", lambda: exp5_lodo(df_long)); run("exp8_error_analysis", lambda: exp8_error_analysis(df_long)); run("exp8b_error_concentration_posthoc", lambda: exp8b_error_concentration(df_long)); run("exp6_efficiency", exp6_efficiency)
    def _v():
        v = exp7_variance(); return dict(median_ratio_test_over_between=float(v.ratio_test_over_between.median()) if len(v) else None, n_datasets=len(v))
    run("exp7_variance", _v)
    json.dump(S, open(os.path.join(RESULTS, "statistics.json"), "w"), indent=1, default=float)
