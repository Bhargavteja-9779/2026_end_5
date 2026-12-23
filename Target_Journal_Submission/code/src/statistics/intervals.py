"""Confidence-interval methods for a mean-type metric of per-molecule losses, with and without cluster structure.

All functions take L: (n, K) array of per-molecule loss series (K series evaluated on the *same* test set, e.g. one per model or per model pair),
and inv: (n,) integer cluster labels 0..m-1 (analysis clusters, restricted to the test set).
Methods (names are used throughout the code base / manuscript):
  mol_t     : mean +/- t_{n-1} * sd/sqrt(n)                        (molecules assumed independent)
  mol_boot  : percentile bootstrap over molecules                   (the de-facto practice)
  clu_boot  : percentile bootstrap over clusters (ratio estimator)
  clu_cr_t  : cluster-robust (CR1) ratio-estimator variance, t_{m-1}   <- recommended protocol
  clu_cr_z  : same with normal quantile                            (ablation of the t(m-1) correction)
  clu_cr_fpc: CR1 variance x (1 - m/M) (finite pool of M clusters), t_{m-1}  (sensitivity analysis only)
  clu_jack_t: leave-one-cluster-out jackknife variance (CR3-type), t_{m-1}  (post-hoc exploratory, Amendment 3)
  deff_icc  : iid SE * sqrt(DEFF), DEFF = 1 + (n/m - 1) * ICC_anova, t_{m-1}  (classical design-effect adjustment)
RMSE is handled by passing squared errors and applying sqrt to the interval (monotone transform).
"""
import numpy as np
from scipy import stats

METHODS = ["mol_t", "mol_boot", "clu_boot", "clu_cr_t", "clu_cr_z", "deff_icc", "clu_cr_fpc", "clu_jack_t"]

def _cluster_sums(L, inv):
    m = int(inv.max()) + 1
    s = np.stack([np.bincount(inv, weights=L[:, k], minlength=m) for k in range(L.shape[1])], 1)   # (m, K)
    nc = np.bincount(inv, minlength=m).astype(float)                                              # (m,)
    return s, nc

def icc_anova(L, inv):
    """One-way ANOVA ICC (per column) with unbalanced-design n0 correction; returns (icc (K,), deff (K,))."""
    n, K = L.shape; s, nc = _cluster_sums(L, inv); m = len(nc)
    if m < 2 or n <= m: return np.zeros(K), np.ones(K)
    gm = L.mean(0); cm = s / nc[:, None]
    msb = (nc[:, None] * (cm - gm) ** 2).sum(0) / (m - 1)
    ssw = ((L - cm[inv]) ** 2).sum(0); msw = ssw / (n - m)
    n0 = (n - (nc ** 2).sum() / n) / (m - 1)
    icc = np.clip((msb - msw) / np.maximum(msb + (n0 - 1) * msw, 1e-300), 0.0, 1.0)
    return icc, 1.0 + (n / m - 1.0) * icc

def cr_variance(L, inv):
    """CR1 variance of the ratio estimator R = sum_c s_c / sum_c n_c (equals mean when clusters are singletons up to small-sample factor)."""
    s, nc = _cluster_sums(L, inv); m = len(nc); n = nc.sum()
    R = s.sum(0) / n
    resid = s - nc[:, None] * R[None, :]
    var = (m / max(m - 1, 1)) * (resid ** 2).sum(0) / n ** 2
    return R, var, m

def all_intervals(L, inv, B, rng, alpha=0.05, methods=METHODS, M=None):
    n, K = L.shape; out = {}; mean = L.mean(0)
    s, nc = _cluster_sums(L, inv); m = len(nc)
    if "mol_t" in methods:
        se = L.std(0, ddof=1) / np.sqrt(n); q = stats.t.ppf(1 - alpha / 2, n - 1)
        out["mol_t"] = (mean - q * se, mean + q * se)
    if "mol_boot" in methods:
        idx = rng.integers(0, n, (B, n)); bs = L[idx].mean(1)
        out["mol_boot"] = (np.quantile(bs, alpha / 2, axis=0), np.quantile(bs, 1 - alpha / 2, axis=0))
    if "clu_boot" in methods:
        if m < 2: out["clu_boot"] = (np.full(K, np.nan),) * 2
        else:
            ci = rng.integers(0, m, (B, m)); num = s[ci].sum(1); den = nc[ci].sum(1)[:, None]; bs = num / den
            out["clu_boot"] = (np.quantile(bs, alpha / 2, axis=0), np.quantile(bs, 1 - alpha / 2, axis=0))
    if "clu_cr_t" in methods or "clu_cr_z" in methods:
        R, var, _ = cr_variance(L, inv); se = np.sqrt(var)
        if m < 2: nan = np.full(K, np.nan); out["clu_cr_t"] = out["clu_cr_z"] = (nan, nan)
        else:
            qt = stats.t.ppf(1 - alpha / 2, m - 1); qz = stats.norm.ppf(1 - alpha / 2)
            out["clu_cr_t"] = (R - qt * se, R + qt * se); out["clu_cr_z"] = (R - qz * se, R + qz * se)
    if "clu_cr_fpc" in methods:
        if m < 2 or M is None: nan = np.full(K, np.nan); out["clu_cr_fpc"] = (nan, nan)
        else:
            R_, var_, _ = cr_variance(L, inv); se = np.sqrt(var_ * max(1.0 - m / M, 0.0)); qt = stats.t.ppf(1 - alpha / 2, m - 1)
            out["clu_cr_fpc"] = (R_ - qt * se, R_ + qt * se)
    if "clu_jack_t" in methods:
        if m < 3: nan = np.full(K, np.nan); out["clu_jack_t"] = (nan, nan)
        else:   # leave-one-cluster-out jackknife variance of the ratio estimator (CR3-type), t_{m-1}; consumes no random numbers
            S_, N_ = s.sum(0), nc.sum(); Rloo = (S_[None, :] - s) / (N_ - nc)[:, None]; Rbar = Rloo.mean(0)
            se = np.sqrt((m - 1) / m * ((Rloo - Rbar) ** 2).sum(0)); R_ = S_ / N_; qt = stats.t.ppf(1 - alpha / 2, m - 1); out["clu_jack_t"] = (R_ - qt * se, R_ + qt * se)
    if "deff_icc" in methods:
        _, deff = icc_anova(L, inv); se = L.std(0, ddof=1) / np.sqrt(n) * np.sqrt(deff)
        q = stats.t.ppf(1 - alpha / 2, max(m - 1, 1)); out["deff_icc"] = (mean - q * se, mean + q * se)
    return {k: v for k, v in out.items() if k in methods}

def effective_n(L, inv):
    """n_eff = n / DEFF_CR with DEFF_CR = Var_CR / Var_iid (per column). Reported as a diagnostic next to every metric."""
    n = L.shape[0]; _, var_cr, _ = cr_variance(L, inv)
    var_iid = L.var(0, ddof=1) / n
    deff = np.maximum(var_cr / np.maximum(var_iid, 1e-300), 1e-6)
    return n / deff, deff
