"""Generic stage runner (Amendment 5).  Examples:
  python -m scripts.run_stage --proc processed_ki --results results_ki --targets chembl_targets_ki --std-type Ki          # download+clean+train(5 models)+coverage(full grid)
  python -m scripts.run_stage --proc processed --results results_newmodels_orig --models svr,et --pairs svr-et --only-m20  # new models on existing processed data
"""
import os, sys, json, argparse
ap = argparse.ArgumentParser(); ap.add_argument("--proc", required=True); ap.add_argument("--results", required=True); ap.add_argument("--targets"); ap.add_argument("--std-type", default="IC50")
ap.add_argument("--models"); ap.add_argument("--pairs"); ap.add_argument("--only-m20", action="store_true"); ap.add_argument("--external"); ap.add_argument("--seeds"); a = ap.parse_args()
os.environ["CAE_RESULTS"] = a.results; os.environ["CAE_PROC"] = a.proc; os.environ.setdefault("OMP_NUM_THREADS", "4")
from src.common import load_config
cfg = load_config()
if a.targets:
    from src.data import download
    tg = cfg[a.targets]; os.makedirs(download.RAW, exist_ok=True)
    if not all(os.path.exists(os.path.join(download.RAW, f"chembl_{t}.json")) for t in tg):
        prov = {}; download.fetch_chembl(dict(cfg, chembl_targets=tg), prov, a.std_type); json.dump(prov, open(os.path.join(download.RAW, f"PROVENANCE_{a.proc}.json"), "w"), indent=1)
    from src.preprocessing import clean
    from concurrent.futures import ProcessPoolExecutor
    if not os.path.exists(os.path.join(clean.PROC, "DATA_AUDIT.json")):
        with ProcessPoolExecutor(4) as ex: res = list(ex.map(clean.process, [f"chembl_{t}" for t in tg]))
        os.makedirs(clean.PROC, exist_ok=True); json.dump(res, open(os.path.join(clean.PROC, "DATA_AUDIT.json"), "w"), indent=1)
        for r in res: print({k: r[k] for k in ("dataset", "n_final") if k in r}, flush=True)
if a.external:
    from src.data import download
    from src.preprocessing import clean
    from concurrent.futures import ProcessPoolExecutor
    os.makedirs(download.RAW, exist_ok=True); prov = {}
    if not os.path.exists(os.path.join(download.RAW, a.external + ".csv")): download.fetch_moleculenet({"moleculenet": {a.external: cfg["external"][a.external]}}, prov); json.dump(prov, open(os.path.join(download.RAW, f"PROVENANCE_{a.external}.json"), "w"), indent=1)
    if not os.path.exists(os.path.join(clean.PROC, "DATA_AUDIT.json")):
        res = [clean.process(a.external)]; os.makedirs(clean.PROC, exist_ok=True); json.dump(res, open(os.path.join(clean.PROC, "DATA_AUDIT.json"), "w"), indent=1); print(res, flush=True)
from src.training import train_models
from src.evaluation import coverage
names = [f[:-8] for f in sorted(os.listdir(train_models.PROC)) if f.endswith(".parquet")]; print("datasets:", names, flush=True)
if a.models:
    cfg = dict(cfg, models=a.models.split(","), pairs=[p.split("-") for p in a.pairs.split(",")])
if a.only_m20: cfg = dict(cfg, _only_m20=True)
seeds = [int(x) for x in a.seeds.split(",")] if a.seeds else cfg["train_seeds"]; cfg = dict(cfg, train_seeds=seeds)
train_models.main(names, seeds, cfg["train_fraction"], model_names=cfg["models"], cfg=cfg)
coverage.main(names, seeds, cfg, cfg["R_full"], workers=4, spearman=False); print("stage done", flush=True)
