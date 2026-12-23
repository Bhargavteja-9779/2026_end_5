import numpy as np, pytest
from scipy import stats
import statsmodels.api as sm
from src.statistics.intervals import all_intervals, cr_variance, icc_anova, effective_n

def _data(rng, m=30, nbar=5, sd_c=1.0, sd_e=1.0):
    sizes = rng.integers(1, 2 * nbar, m); inv = np.repeat(np.arange(m), sizes)
    a = rng.normal(0, sd_c, m); L = (a[inv] + rng.normal(0, sd_e, len(inv)))[:, None]
    return L, inv

def test_cr_matches_statsmodels_cluster_robust():
    rng = np.random.default_rng(0); L, inv = _data(rng)
    R, var, m = cr_variance(L, inv)
    res = sm.OLS(L[:, 0], np.ones(len(L))).fit(cov_type="cluster", cov_kwds={"groups": inv})
    assert np.isclose(R[0], res.params[0]); assert np.isclose(np.sqrt(var[0]), res.bse[0], rtol=1e-9)

def test_singleton_clusters_reduce_to_iid():
    rng = np.random.default_rng(1); L = rng.normal(size=(200, 1)); inv = np.arange(200)
    _, var, _ = cr_variance(L, inv); assert np.isclose(np.sqrt(var[0]), L.std(ddof=1) / np.sqrt(200), rtol=0.01)
    _, deff = effective_n(L, inv); assert abs(deff[0] - 1) < 0.02

def test_icc_recovers_known_value():
    rng = np.random.default_rng(2); vals = []
    for _ in range(200):
        L, inv = _data(rng, m=60, nbar=6, sd_c=1.0, sd_e=1.0); vals.append(icc_anova(L, inv)[0][0])
    assert abs(np.mean(vals) - 0.5) < 0.04

def test_coverage_synthetic_known_truth():
    """Synthetic random-effects population with true mean 0: iid intervals must under-cover, cluster-robust must be near nominal."""
    rng = np.random.default_rng(3); hits = {k: 0 for k in ["mol_t", "mol_boot", "clu_boot", "clu_cr_t", "deff_icc"]}; R = 600
    for _ in range(R):
        L, inv = _data(rng, m=30, nbar=8, sd_c=1.0, sd_e=1.0)
        ci = all_intervals(L, inv, B=300, rng=rng)
        for k in hits: hits[k] += (ci[k][0][0] <= 0 <= ci[k][1][0])
    cov = {k: v / R for k, v in hits.items()}
    assert cov["mol_t"] < 0.85 and cov["mol_boot"] < 0.85          # DEFF ~ 1+(8-1)*0.5 = 4.5 -> severe under-coverage
    assert 0.92 < cov["clu_cr_t"] < 0.98 and 0.90 < cov["clu_boot"] < 0.98 and 0.90 < cov["deff_icc"] < 0.99
