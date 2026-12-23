"""Stage B: resampling experiments. For each (dataset, training seed): draw R test sets (m whole clusters from the held-out pool), compute every
interval from the test set alone, record whether it covers the full-pool value theta_P. Uses saved pool predictions (no retraining)."""
import os, sys, json, time, numpy as np
from scipy import stats
from concurrent.futures import ProcessPoolExecutor
from src.common import load_config, rng_for, ROOT, RESULTS
from src.statistics.intervals import all_intervals, METHODS, icc_anova, effective_n
PRED, COV = os.path.join(RESULTS, "predictions"), os.path.join(RESULTS, "coverage")

def build_groups(seed, cfg):
    if cfg.get("_only_singleton"): return [dict(cs="singleton", ca=ca, m=cfg["_singleton_m"], noise=0, B=cfg["B"], tag="singleton") for ca in ("scaffold", "butina_d04", "butina_d06")]
    if cfg.get("_only_m20"): return [dict(cs="scaffold", ca="scaffold", m=20, noise=0, B=cfg["B"], tag="main")]
    g = []
    for m in cfg["m_grid"]: g.append(dict(cs="scaffold", ca="scaffold", m=m, noise=0, B=cfg["B"], tag="main"))
    for cs, ca in [("scaffold", "butina_d04"), ("scaffold", "butina_d06"), ("butina_d04", "scaffold"), ("butina_d06", "scaffold"), ("butina_d04", "butina_d04"), ("butina_d06", "butina_d06")]:
        g.append(dict(cs=cs, ca=ca, m=20, noise=0, B=cfg["B"], tag="misspec"))
    g.append(dict(cs="scaffold", ca="scaffold", m=20, noise=1, B=cfg["B"], tag="noise"))
    if seed == 0:
        for B in cfg["B_sens"]: g.append(dict(cs="scaffold", ca="scaffold", m=20, noise=0, B=B, tag="Bsens"))
    return g

def series(y, P, models, pairs):
    E = P - y[None, :]; A = np.abs(E).T; S = (E ** 2).T                # (n, K)
    mi = {m: i for i, m in enumerate(models)}
    D = np.stack([A[:, mi[a]] - A[:, mi[b]] for a, b in pairs], 1)
    names = [f"mae:{m}" for m in models] + [f"mse:{m}" for m in models] + [f"dmae:{a}-{b}" for a, b in pairs]
    return np.hstack([A, S, D]), names

def run_group(z, g, cfg, dataset, seed, R):
    y, P, models = z["y"].copy(), z["preds"], [str(m) for m in z["models"]]
    if g["cs"] == "singleton":   # post hoc exploratory: pool restricted to molecules that are their own scaffold cluster (as in deterministic scaffold-split test sets); dependence can then only arise between similar scaffolds
        _, inv_, cnt_ = np.unique(z["scaffold"], return_inverse=True, return_counts=True); keep = cnt_[inv_] == 1
        z = {k: (z[k][keep] if k in ("y", "scaffold", "butina_d04", "butina_d06") else (z[k][:, keep] if k == "preds" else z[k])) for k in z.files}
        z["singleton"] = np.arange(int(keep.sum())); y, P = z["y"].copy(), z["preds"]
    rng = rng_for(cfg["master_seed"], "draw", dataset, seed, g["cs"], g["ca"], g["m"], g["noise"], g["B"])
    if g["noise"]:
        hit = rng.random(len(y)) < 0.10; y[hit] += rng.choice([-1, 1], hit.sum()) * 3.0 * float(z["y_sd"])
    Lp, names = series(y, P, models, [tuple(p) for p in cfg["pairs"]]); theta_raw = Lp.mean(0)
    K = Lp.shape[1]; is_mse = np.array([n.startswith("mse") for n in names]); theta = np.where(is_mse, np.sqrt(np.where(is_mse, theta_raw, 0.0)), theta_raw)
    cs, ca = z[g["cs"]], z[g["ca"]]; ucs = np.unique(cs); M = len(ucs); f = g["m"] / M
    if f > 0.5: return None
    members = {c: np.where(cs == c)[0] for c in ucs}; methods = METHODS
    hits = np.zeros((R, len(methods), K), np.uint8); width = np.zeros((R, len(methods), K), np.float32); err = np.zeros((R, K), np.float32)
    nS = np.zeros(R, np.int32); mA = np.zeros(R, np.int32); maxshare = np.zeros(R, np.float32); icc = np.zeros((R, K), np.float32); deff = np.zeros((R, K), np.float32)
    for r in range(R):
        sel = rng.choice(ucs, g["m"], replace=False); idx = np.concatenate([members[c] for c in sel]); L = Lp[idx]
        _, inv = np.unique(ca[idx], return_inverse=True)
        ci = all_intervals(L, inv, g["B"], rng, methods=methods, M=M if g["ca"] == g["cs"] else None)
        est = L.mean(0)
        for j, mth in enumerate(methods):
            lo, hi = ci[mth]; lo = np.where(is_mse, np.sqrt(np.maximum(lo, 0)), lo); hi = np.where(is_mse, np.sqrt(np.maximum(hi, 0)), hi)
            hits[r, j] = (lo <= theta) & (theta <= hi); width[r, j] = hi - lo
        err[r] = np.where(is_mse, np.sqrt(np.where(is_mse, est, 0.0)), est) - theta; nS[r] = len(idx); mA[r] = inv.max() + 1; maxshare[r] = np.bincount(inv).max() / len(idx)
        icc[r], deff[r] = icc_anova(L, inv)[0], effective_n(L, inv)[1]
    return dict(hits=hits, width=width, err=err, nS=nS, mA=mA, maxshare=maxshare, icc=icc, deff=deff, theta=theta, names=np.array(names), methods=np.array(methods),
                M=M, f=f, pool_n=len(y), **{k: g[k] for k in ("cs", "ca", "m", "noise", "B")})

def run_cell(args):
    dataset, seed, cfg, R = args; os.makedirs(COV, exist_ok=True)
    z = np.load(os.path.join(PRED, f"{dataset}_s{seed}.npz")); done = 0; t0 = time.time()
    for g in build_groups(seed, cfg):
        key = f"{dataset}_s{seed}_{g['tag']}_{g['cs']}_{g['ca']}_m{g['m']}_n{g['noise']}_B{g['B']}"; out = os.path.join(COV, key + ".npz")
        if os.path.exists(out): continue
        res = run_group(z, g, cfg, dataset, seed, R)
        if res is None: continue
        np.savez_compressed(out, tag=g["tag"], dataset=dataset, seed=seed, **res); done += 1
    return dataset, seed, done, time.time() - t0

def run_spearman(args):
    """Secondary metric: Spearman rho, molecule vs cluster bootstrap, m=20 scaffold clusters only (loop-based, so fewer draws)."""
    dataset, seed, cfg, R = args; os.makedirs(COV, exist_ok=True)
    out = os.path.join(COV, f"{dataset}_s{seed}_spearman.npz")
    if os.path.exists(out): return dataset, seed, 0, 0.0
    z = np.load(os.path.join(PRED, f"{dataset}_s{seed}.npz")); y, P = z["y"], z["preds"]; K = P.shape[0]; cs = z["scaffold"]; ucs = np.unique(cs); m = 20
    if len(ucs) < 2 * m: return dataset, seed, 0, 0.0
    members = {c: np.where(cs == c)[0] for c in ucs}; rng = rng_for(cfg["master_seed"], "spearman", dataset, seed); B = cfg["B_spearman"]; t0 = time.time()
    theta = np.array([stats.spearmanr(y, P[k]).statistic for k in range(K)])
    hits = np.zeros((R, 2, K), np.uint8); width = np.zeros((R, 2, K), np.float32)
    def rho_boot(idx_list):
        out_ = np.zeros((len(idx_list), K))
        for b, ii in enumerate(idx_list):
            ry = stats.rankdata(y[ii]); ry = ry - ry.mean()
            for k in range(K):
                rp = stats.rankdata(P[k][ii]); rp = rp - rp.mean(); out_[b, k] = (ry @ rp) / np.sqrt((ry @ ry) * (rp @ rp) + 1e-300)
        return out_
    for r in range(R):
        sel = rng.choice(ucs, m, replace=False); idx = np.concatenate([members[c] for c in sel]); n = len(idx)
        mol = [idx[rng.integers(0, n, n)] for _ in range(B)]
        clu = [np.concatenate([members[sel[c]] for c in rng.integers(0, m, m)]) for _ in range(B)]
        for j, lst in enumerate((mol, clu)):
            bs = rho_boot(lst); lo, hi = np.quantile(bs, 0.025, 0), np.quantile(bs, 0.975, 0)
            hits[r, j] = (lo <= theta) & (theta <= hi); width[r, j] = hi - lo
    np.savez_compressed(out, hits=hits, width=width, theta=theta, models=z["models"], methods=np.array(["mol_boot", "clu_boot"]), dataset=dataset, seed=seed, m=m)
    return dataset, seed, 1, time.time() - t0

def main(datasets, seeds, cfg, R, workers=4, spearman=True):
    jobs = [(d, s, cfg, R) for d in datasets for s in seeds]
    with ProcessPoolExecutor(workers) as ex:
        for d, s, n, t in ex.map(run_cell, jobs): print(f"coverage {d} s{s}: {n} groups, {t:.0f}s", flush=True)
        if spearman:
            for d, s, n, t in ex.map(run_spearman, [(d, s, cfg, cfg["R_spearman"]) for d, s, _, _ in jobs]): print(f"spearman {d} s{s}: {n}, {t:.0f}s", flush=True)
