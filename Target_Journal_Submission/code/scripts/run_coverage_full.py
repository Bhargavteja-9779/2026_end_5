import os, sys, glob
os.environ.setdefault("OMP_NUM_THREADS", "1")
from src.common import load_config, ROOT
from src.evaluation import coverage
cfg = load_config(); names = sorted(os.path.basename(f)[:-8] for f in glob.glob(os.path.join(ROOT, "data", "processed", "*.parquet")))
coverage.main(names, cfg["train_seeds"], cfg, cfg["R_full"], workers=4, spearman=True)
