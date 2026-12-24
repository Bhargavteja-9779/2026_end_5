"""Width-inflation calibration of symmetric cluster-aware intervals (post hoc idea, out-of-sample evaluation; pre-registration Amendment 4).
For a symmetric interval est +/- w/2, scaling the half-width by k covers iff |err| <= k*w/2, so the coverage of any k can be computed from stored per-draw (err, width).
k_d(m) = 95th percentile of |err|/(w/2) over all draws, models and seeds of dataset d at m.  k(m) = median_d k_d(m).  LODO: dataset d is evaluated with the median over the OTHER datasets."""
import os, glob, json, numpy as np, pandas as pd
from src.common import RESULTS, ROOT
SYM = ["clu_cr_t", "clu_jack_t"]

def ratios(cov_dir, fmax=0.10, prefix="mae:"):
    out = {}   # (dataset, m, method) -> array of |err| / (w/2)
    for f in sorted(glob.glob(os.path.join(cov_dir, "*_main_scaffold_scaffold_m*_n0_B500.npz"))):
        z = np.load(f, allow_pickle=True)
        if float(z["f"]) > fmax: continue
        names = [str(x) for x in z["names"]]; meth = [str(x) for x in z["methods"]]; cols = [i for i, n in enumerate(names) if n.startswith(prefix)]
        err, W = np.abs(z["err"][:, cols]), z["width"][:, :, cols]
        for me in SYM:
            w = W[:, meth.index(me), :]; r = np.where(w > 0, err / (w / 2.0), np.inf); out.setdefault((str(z["dataset"]), int(z["m"]), me), []).append(r.ravel())
    return {k: np.concatenate(v) for k, v in out.items()}

def k_table(R):
    ds = sorted({k[0] for k in R}); rows = []
    for me in SYM:
        for m in sorted({k[1] for k in R}):
            kd = {d: float(np.quantile(R[(d, m, me)], 0.95)) for d in ds if (d, m, me) in R}
            if len(kd) < 3: continue
            lod = []
            for d in kd:
                others = np.median([v for e, v in kd.items() if e != d]); lod.append(float((R[(d, m, me)] <= others).mean()))
            rows.append(dict(method=me, m=m, n_datasets=len(kd), k_median=float(np.median(list(kd.values()))), k_min=min(kd.values()), k_max=max(kd.values()),
                             cov_uncalibrated=float(np.mean([(R[(d, m, me)] <= 1.0).mean() for d in kd])), cov_lodo_mean=float(np.mean(lod)), cov_lodo_min=float(np.min(lod)), frac_datasets_ge90=float(np.mean(np.array(lod) >= 0.90))))
    return pd.DataFrame(rows)

def apply_to(cov_dir, ktab): return apply_R(ratios(cov_dir), ktab)

def apply_R(R, ktab):
    rows = []
    for me in SYM:
        for m in sorted({k[1] for k in R}):
            kk = ktab[(ktab.method == me) & (ktab.m == m)]
            if kk.empty: continue
            k = float(kk.k_median.iloc[0]); ds = sorted({d for (d, mm, e) in R if mm == m and e == me})
            if not ds: continue
            cu = [float((R[(d, m, me)] <= 1.0).mean()) for d in ds]; cc = [float((R[(d, m, me)] <= k).mean()) for d in ds]
            rows.append(dict(method=me, m=m, n_datasets=len(ds), k_applied=k, cov_uncalibrated=float(np.mean(cu)), cov_calibrated=float(np.mean(cc)), cov_calibrated_min=float(np.min(cc))))
    return pd.DataFrame(rows)

def main():
    R = ratios(os.path.join(RESULTS, "coverage")); kt = k_table(R); kt.to_csv(os.path.join(RESULTS, "calibration_lodo.csv"), index=False); return kt
if __name__ == "__main__": print(main().round(3).to_string())
