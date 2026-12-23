#!/usr/bin/env python
"""End-to-end reproduction.  python run_all.py --mode quick|full   (quick: 3 datasets, 1 seed, 40 draws -> results_quick/; full: everything -> results/)"""
import argparse, os, sys, time, json
ap = argparse.ArgumentParser(); ap.add_argument("--mode", choices=["quick", "full"], default="quick"); ap.add_argument("--workers", type=int, default=4)
ap.add_argument("--skip-download", action="store_true"); a = ap.parse_args()
os.environ["CAE_RESULTS"] = "results_quick" if a.mode == "quick" else "results"
os.environ.setdefault("OMP_NUM_THREADS", "1")
from src.common import load_config, detect_hardware, ROOT, RESULTS
cfg = load_config(); t0 = time.time(); os.makedirs(os.path.join(RESULTS, "logs"), exist_ok=True)
hw = detect_hardware(); print("hardware:", hw); json.dump(hw, open(os.path.join(RESULTS, "logs", "hardware.json"), "w"))
raw = os.path.join(ROOT, "data", "raw", "PROVENANCE.json")
if not a.skip_download and not os.path.exists(raw):
    from src.data import download; download.main_ = None
    import runpy; runpy.run_module("src.data.download", run_name="__main__")
proc = os.path.join(ROOT, "data", "processed", "DATA_AUDIT.json")
if not os.path.exists(proc):
    import runpy; sys.argv = ["clean"]; runpy.run_module("src.preprocessing.clean", run_name="__main__")
names = [f[:-8] for f in sorted(os.listdir(os.path.join(ROOT, "data", "processed"))) if f.endswith(".parquet")]
if a.mode == "quick": names, seeds, R, spear = ["esol", "bace", "chembl_CHEMBL217"], [0], cfg["R_quick"], False
else: seeds, R, spear = cfg["train_seeds"], cfg["R_full"], True
from src.training import train_models; train_models.main(names, seeds, cfg["train_fraction"], cfg=cfg)
from src.evaluation import coverage; coverage.main(names, seeds, cfg, R, workers=a.workers, spearman=spear)
from src.statistics import analysis; analysis.main()
try:
    from src.visualization import figures, tables; figures.main()
    if a.mode == 'full': tables.main()   # table 7 and some tables need the full set of experiments
except ImportError: print("figures module not present yet")
print(f"done in {time.time()-t0:.0f}s -> {RESULTS}")
