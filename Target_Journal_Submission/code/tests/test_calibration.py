"""The calibration machinery must give ~95% leave-one-dataset-out coverage when datasets share one error/width ratio distribution, and must flag shortfalls otherwise."""
import numpy as np, pandas as pd
from src.statistics import calibration as C

def _R(scales, n=20000, seed=0):
    rng = np.random.default_rng(seed); return {(f"d{i}", 20, "clu_cr_t"): np.abs(rng.normal(size=n)) * s for i, s in enumerate(scales)}

def test_homogeneous_datasets_calibrate_to_nominal():
    R = _R([1.3] * 8); kt = C.k_table(R); r = kt[(kt.method == "clu_cr_t") & (kt.m == 20)].iloc[0]
    assert abs(r.k_median - 1.96 * 1.3) < 0.1 and abs(r.cov_lodo_mean - 0.95) < 0.01 and r.cov_uncalibrated < 0.8

def test_heterogeneous_datasets_show_min_shortfall():
    R = _R([1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 2.0]); kt = C.k_table(R); r = kt[(kt.method == "clu_cr_t")].iloc[0]
    assert r.cov_lodo_min < 0.85 and r.frac_datasets_ge90 < 1.0
