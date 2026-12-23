"""Leakage audit as executable tests: every saved cell must be scaffold-disjoint and duplicate-free between train and pool."""
import glob, os, numpy as np, pandas as pd, pytest
from src.common import ROOT, RESULTS
PROC = os.path.join(ROOT, "data", "processed")
FILES = sorted(glob.glob(os.path.join(RESULTS, "predictions", "*_s[0-9].npz")))

@pytest.mark.skipif(not FILES, reason="no trained cells yet")
@pytest.mark.parametrize("f", FILES)
def test_cell_no_leakage(f):
    z = np.load(f); name = os.path.basename(f).rsplit("_s", 1)[0]; d = pd.read_parquet(os.path.join(PROC, name + ".parquet"))
    tr, po = z["train_idx"], z["pool_idx"]
    assert len(set(tr) & set(po)) == 0
    assert len(set(d["scaffold"].values[tr]) & set(d["scaffold"].values[po])) == 0, "scaffold shared between train and pool"
    assert len(set(d["smiles"].values[tr]) & set(d["smiles"].values[po])) == 0, "identical molecule in train and pool"
    assert len(set(d["ikey"].values[tr]) & set(d["ikey"].values[po])) == 0, "same InChIKey connectivity layer in train and pool"
    assert np.allclose(z["y"], d["y"].values[po]), "pool labels misaligned"
    assert z["preds"].shape == (5, len(po)) and np.isfinite(z["preds"]).all()
