import os, platform, random, yaml, numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RESULTS = os.path.join(ROOT, os.environ.get("CAE_RESULTS", "results"))   # quick mode writes to results_quick/
def load_config(path=None):
    return yaml.safe_load(open(path or os.path.join(ROOT, "config", "default.yaml")))
def set_seed(seed):
    random.seed(seed); np.random.seed(seed % (2**32 - 1))
    try:
        import torch; torch.manual_seed(seed)
    except ImportError: pass
def rng_for(*key):
    """Deterministic Generator from a tuple of ints/strings (master seed first)."""
    ints = [k if isinstance(k, int) else int.from_bytes(__import__("hashlib").sha256(str(k).encode()).digest()[:4], "little") for k in key]
    return np.random.default_rng(np.random.SeedSequence(ints))
def detect_hardware():
    """CPU / CUDA / Apple-MPS detection. The pipeline's models are CPU-only (scikit-learn, LightGBM); the report is logged for reproducibility."""
    hw = {"cpu_count": os.cpu_count(), "platform": platform.platform(), "device": "cpu"}
    try:
        import torch
        if torch.cuda.is_available(): hw["device"] = "cuda"
        elif getattr(torch.backends, "mps", None) and torch.backends.mps.is_available(): hw["device"] = "mps"
    except ImportError: hw["torch"] = "not installed (not required)"
    return hw
