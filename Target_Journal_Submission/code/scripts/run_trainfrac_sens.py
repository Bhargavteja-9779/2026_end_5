"""Exp 7 sensitivity: training fraction 0.3 and 0.7 (headline setting m=20 only). Outputs to results_frac30/ and results_frac70/."""
import os, sys, glob, subprocess
frac, tag = float(sys.argv[1]), sys.argv[2]
os.environ["CAE_RESULTS"] = tag; os.environ.setdefault("OMP_NUM_THREADS", "1")
from src.common import load_config, ROOT
from src.training import train_models
from src.evaluation import coverage
cfg = load_config(); names = sorted(os.path.basename(f)[:-8] for f in glob.glob(os.path.join(ROOT, "data", "processed", "*.parquet")))
os.environ["OMP_NUM_THREADS"] = "4"; train_models.main(names, cfg["train_seeds"], frac, cfg=cfg)
cfg2 = dict(cfg, _only_m20=True); coverage.main(names, cfg["train_seeds"], cfg2, cfg["R_full"], workers=4, spearman=False)
