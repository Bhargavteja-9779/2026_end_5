"""Stage A: cluster-disjoint train/pool split (by Murcko scaffold), train every model, save pool predictions. Resumable (skips finished cells)."""
import os, sys, json, time, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from src.common import load_config, rng_for, set_seed, detect_hardware, ROOT, RESULTS
from src.models.zoo import Model
PROC, PRED = os.path.join(ROOT, "data", os.environ.get("CAE_PROC", "processed")), os.path.join(RESULTS, "predictions")

def split_clusters(scaf, frac, rng):
    u = np.unique(scaf); perm = rng.permutation(u); ntr = int(round(frac * len(u)))
    tr = set(perm[:ntr].tolist()); is_tr = np.array([c in tr for c in scaf]); return np.where(is_tr)[0], np.where(~is_tr)[0]

def run_cell(args):
    dataset, seed, cfg, frac, tag, model_names = args
    out = os.path.join(PRED, f"{dataset}_s{seed}{tag}.npz")
    if os.path.exists(out): return out, "cached"
    d = pd.read_parquet(os.path.join(PROC, dataset + ".parquet")); Z = np.load(os.path.join(PROC, dataset + "_X.npz"))
    fp, desc, y = Z["fp"], Z["desc"], d["y"].values.astype(float)
    rng = rng_for(cfg["master_seed"], "split", dataset, seed); tr, po = split_clusters(d["scaffold"].values, frac, rng)
    assert not (set(d["scaffold"].values[tr]) & set(d["scaffold"].values[po])), "scaffold leakage between train and pool"
    assert not (set(d["smiles"].values[tr]) & set(d["smiles"].values[po])), "duplicate molecule across train/pool"
    preds, times = [], {}
    for mn in model_names:
        set_seed(cfg["master_seed"] + seed)
        if mn == "gnn":
            from src.models.gnn import GNN, featurise
            if "graphs" not in locals(): graphs = featurise(d["smiles"].values)
            m = GNN(cfg["model_params"][mn], seed=cfg["master_seed"] + seed).fit([graphs[i] for i in tr], y[tr]); p = m.predict([graphs[i] for i in po])
        else:
            m = Model(mn, cfg["model_params"][mn], seed=cfg["master_seed"] + seed).fit(fp[tr], desc[tr], y[tr]); p = m.predict(fp[po], desc[po])
        preds.append(p); times[mn] = dict(fit_s=m.fit_time, predict_s=m.pred_time, n_train=len(tr), n_pool=len(po))
    np.savez_compressed(out, pool_idx=po, train_idx=tr, y=y[po], preds=np.stack(preds), models=np.array(model_names), scaffold=d["scaffold"].values[po],
                        butina_d04=d["butina_d04"].values[po], butina_d06=d["butina_d06"].values[po], y_train_mean=y[tr].mean(), y_sd=y.std())
    json.dump(times, open(out.replace(".npz", "_times.json"), "w")); return out, "trained"

def main(datasets, seeds, frac=0.5, tag="", model_names=None, cfg=None, workers=1):
    cfg = cfg or load_config(); model_names = model_names or cfg["models"]; os.makedirs(PRED, exist_ok=True)
    jobs = [(ds, s, cfg, frac, tag, model_names) for ds in datasets for s in seeds]
    for j in jobs:
        t = time.time(); out, st = run_cell(j); print(f"{os.path.basename(out)} {st} {time.time()-t:.1f}s", flush=True)

if __name__ == "__main__":
    cfg = load_config(); print(detect_hardware())
    ds = sys.argv[1].split(",") if len(sys.argv) > 1 else None
    names = [f[:-8] for f in sorted(os.listdir(PROC)) if f.endswith(".parquet")]
    main(ds or names, cfg["train_seeds"], cfg["train_fraction"], cfg=cfg)
