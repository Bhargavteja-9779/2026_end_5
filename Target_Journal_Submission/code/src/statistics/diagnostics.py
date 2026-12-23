"""Exp 8 error analysis: is under-coverage due to biased standard errors, or to non-normality of the sampling distribution?
For each cell and MAE series: true SD of (estimate - theta) over draws; mean/median estimated SE (interval width / 3.92) per method; share of draws with |err|/SE > 1.96."""
import os, glob, numpy as np, pandas as pd
from scipy import stats
from src.common import RESULTS
def main(ms=(20, 80)):
    rows = []
    for m in ms:
        for f in sorted(glob.glob(os.path.join(RESULTS, "coverage", f"*_main_scaffold_scaffold_m{m}_n0_B500.npz"))):
            z = np.load(f, allow_pickle=True)
            if float(z["f"]) > 0.10: continue
            names, meth = [str(x) for x in z["names"]], [str(x) for x in z["methods"]]; E, W = z["err"], z["width"]
            for k, nm in enumerate(names):
                if not nm.startswith("mae:"): continue
                err = E[:, k].astype(float); sd = err.std(ddof=1); row = dict(dataset=str(z["dataset"]), seed=int(z["seed"]), model=nm[4:], m=m, true_sd=sd, skew=stats.skew(err), excess_kurt=stats.kurtosis(err), bias=err.mean())
                for me in ("mol_t", "clu_cr_z", "deff_icc"):
                    se = W[:, meth.index(me), k].astype(float) / 3.92; row[f"se_mean_over_sd_{me}"] = se.mean() / sd; row[f"se_median_over_sd_{me}"] = np.median(se) / sd
                    row[f"tail_{me}"] = float((np.abs(err) / np.maximum(se, 1e-12) > 1.96).mean())
                    row[f"se_cv_{me}"] = se.std() / se.mean()
                rows.append(row)
    d = pd.DataFrame(rows); d.to_csv(os.path.join(RESULTS, "se_diagnostics.csv"), index=False); return d
if __name__ == "__main__":
    d = main(); pd.set_option("display.width", 200)
    g = d.groupby("m")[[c for c in d.columns if c.startswith(("se_", "tail_", "skew", "excess", "bias"))]].median().T; print(g.round(3))
