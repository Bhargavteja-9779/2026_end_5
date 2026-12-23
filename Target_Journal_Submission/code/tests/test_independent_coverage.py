"""Independent re-implementation check (slow; skipped when predictions are missing).
Draws fresh test sets (a different RNG stream from the main pipeline) for one stored cell and recomputes coverage with code that shares nothing with
src/statistics/intervals.py (pandas groupby + statsmodels OLS cluster covariance + plain numpy bootstrap). Stored coverage must agree within Monte Carlo error."""
import os, glob, numpy as np, pytest
import statsmodels.api as sm
from scipy import stats
from src.common import RESULTS

CELL = ("chembl_CHEMBL203", 0, "rf")
PRED = os.path.join(RESULTS, "predictions", f"{CELL[0]}_s{CELL[1]}.npz")
COVF = glob.glob(os.path.join(RESULTS, "coverage", f"{CELL[0]}_s{CELL[1]}_main_scaffold_scaffold_m20_n0_B500.npz"))

@pytest.mark.skipif(not (os.path.exists(PRED) and COVF), reason="full-run results not present")
def test_independent_coverage_matches_stored():
    z = np.load(PRED); k = [str(m) for m in z["models"]].index(CELL[2]); err = np.abs(z["preds"][k] - z["y"]); sc = z["scaffold"]
    theta = err.mean(); clusters = {c: np.where(sc == c)[0] for c in np.unique(sc)}; keys = list(clusters); rng = np.random.default_rng(987654321); R = 400
    hit_cr = hit_mol = 0
    for _ in range(R):
        sel = rng.choice(len(keys), 20, replace=False); idx = np.concatenate([clusters[keys[i]] for i in sel]); g = np.concatenate([[j] * len(clusters[keys[i]]) for j, i in enumerate(sel)])
        a = err[idx]; res = sm.OLS(a, np.ones(len(a))).fit(cov_type="cluster", cov_kwds={"groups": g}, use_t=True); lo, hi = res.conf_int()[0]; hit_cr += lo <= theta <= hi
        bs = a[rng.integers(0, len(a), (500, len(a)))].mean(1); hit_mol += np.quantile(bs, 0.025) <= theta <= np.quantile(bs, 0.975)
    z2 = np.load(COVF[0], allow_pickle=True); names = [str(x) for x in z2["names"]]; meth = [str(x) for x in z2["methods"]]; col = names.index(f"mae:{CELL[2]}")
    stored_cr, stored_mol = z2["hits"][:, meth.index("clu_cr_t"), col].mean(), z2["hits"][:, meth.index("mol_boot"), col].mean()
    for new, old in ((hit_cr / R, stored_cr), (hit_mol / R, stored_mol)):
        se = np.sqrt(new * (1 - new) / R + old * (1 - old) / len(z2["hits"]))
        assert abs(new - old) < 4 * se + 0.01, (new, old, se)
