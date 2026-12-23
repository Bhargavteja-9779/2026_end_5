"""Confirmatory replication (pre-registration Amendment 4): download -> clean -> train -> coverage for the confirmatory ChEMBL targets,
in separate directories (data/processed_confirm, results_confirm) so the main results are untouched.   python -m scripts.run_confirmatory"""
import os, sys, json
os.environ["CAE_RESULTS"] = "results_confirm"; os.environ["CAE_PROC"] = "processed_confirm"; os.environ.setdefault("OMP_NUM_THREADS", "1")
import yaml
from src.common import load_config, ROOT
from src.data import download
cfg = load_config(); tg = cfg["chembl_targets_confirm"]
os.makedirs(download.RAW, exist_ok=True); prov = {}
if not all(os.path.exists(os.path.join(download.RAW, f"chembl_{t}.json")) for t in tg):
    download.fetch_chembl(dict(cfg, chembl_targets=tg), prov); json.dump(prov, open(os.path.join(download.RAW, "PROVENANCE_confirm.json"), "w"), indent=1)
from src.preprocessing import clean
from concurrent.futures import ProcessPoolExecutor
names = [f"chembl_{t}" for t in tg]
if not os.path.exists(os.path.join(clean.PROC, "DATA_AUDIT.json")):
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(clean.process, names))
    os.makedirs(clean.PROC, exist_ok=True); json.dump(res, open(os.path.join(clean.PROC, "DATA_AUDIT.json"), "w"), indent=1)
    for r in res: print(r, flush=True)
aud = [r for r in json.load(open(os.path.join(clean.PROC, "DATA_AUDIT.json"))) if "n_final" in r]
keep = [r["dataset"] if "dataset" in r else r.get("name") for r in aud]; print("analysed:", keep, flush=True)
from src.training import train_models
from src.evaluation import coverage
os.environ["OMP_NUM_THREADS"] = "4"; train_models.main(keep, cfg["train_seeds"], cfg["train_fraction"], cfg=cfg)
coverage.main(keep, cfg["train_seeds"], cfg, cfg["R_full"], workers=4, spearman=False)
print("confirmatory done", flush=True)
