"""Post hoc exploratory experiment: test sets drawn from singleton-scaffold molecules only (like the rare-scaffold test sets of deterministic scaffold splits);
analysis clusters = scaffold (no dependence by construction) or Butina d=0.4 / 0.6 (dependence between similar scaffolds). Output: results/coverage/*_singleton_*.npz"""
import os, sys, glob
os.environ.setdefault("OMP_NUM_THREADS", "1")
from src.common import load_config, ROOT
from src.evaluation import coverage
cfg = load_config(); names = sorted(os.path.basename(f)[:-8] for f in glob.glob(os.path.join(ROOT, "data", "processed", "*.parquet")))
cfg2 = dict(cfg, _only_singleton=True, _singleton_m=int(sys.argv[1]) if len(sys.argv) > 1 else 30)
coverage.main(names, cfg["train_seeds"], cfg2, cfg["R_full"], workers=4, spearman=False)
