"""Small message-passing network (Amendment 6). CPU PyTorch; fixed hyperparameters, no tuning, no early stopping.
Atom features: element one-hot, degree, formal charge, hybridisation, aromatic, total Hs. Bond features: type, conjugated, in ring.
Layer: h_i' = ReLU(W_s h_i + sum_j W_n [h_j || e_ij]) (+ residual), sum+mean readout, 2-layer MLP head."""
import time, numpy as np
from rdkit import Chem, RDLogger
RDLogger.DisableLog("rdApp.*")
EL = ["C", "N", "O", "S", "F", "Cl", "Br", "I", "P"]; HYB = [Chem.HybridizationType.SP, Chem.HybridizationType.SP2, Chem.HybridizationType.SP3, Chem.HybridizationType.SP3D, Chem.HybridizationType.SP3D2]
BT = [Chem.BondType.SINGLE, Chem.BondType.DOUBLE, Chem.BondType.TRIPLE, Chem.BondType.AROMATIC]
NA, NB = len(EL) + 1 + 6 + 3 + len(HYB) + 1 + 1 + 5, len(BT) + 2

def featurise(smiles):
    out = []
    for s in smiles:
        m = Chem.MolFromSmiles(s); X = []
        for a in m.GetAtoms():
            f = [0.0] * (len(EL) + 1); f[EL.index(a.GetSymbol()) if a.GetSymbol() in EL else len(EL)] = 1.0
            d = [0.0] * 6; d[min(a.GetDegree(), 5)] = 1.0; c = [0.0] * 3; c[int(np.clip(a.GetFormalCharge(), -1, 1)) + 1] = 1.0
            hy = [1.0 if a.GetHybridization() == h else 0.0 for h in HYB]; hs = [0.0] * 5; hs[min(a.GetTotalNumHs(), 4)] = 1.0
            X.append(f + d + c + hy + [float(a.GetIsAromatic()), float(a.IsInRing())] + hs)
        src, dst, E = [], [], []
        for b in m.GetBonds():
            e = [1.0 if b.GetBondType() == t else 0.0 for t in BT] + [float(b.GetIsConjugated()), float(b.IsInRing())]
            i, j = b.GetBeginAtomIdx(), b.GetEndAtomIdx(); src += [i, j]; dst += [j, i]; E += [e, e]
        out.append((np.array(X, np.float32).reshape(-1, NA), np.array(src, np.int64), np.array(dst, np.int64), np.array(E, np.float32).reshape(-1, NB)))
    return out

def _batch(graphs, idx):
    import torch
    xs, ss, ds, es, bi, off = [], [], [], [], [], 0
    for k, i in enumerate(idx):
        x, s, d, e = graphs[i]; xs.append(x); ss.append(s + off); ds.append(d + off); es.append(e); bi.append(np.full(len(x), k)); off += len(x)
    return (torch.from_numpy(np.concatenate(xs)), torch.from_numpy(np.concatenate(ss)), torch.from_numpy(np.concatenate(ds)), torch.from_numpy(np.concatenate(es)), torch.from_numpy(np.concatenate(bi)), len(idx))

class _Net:
    def __init__(self, hidden, layers):
        import torch, torch.nn as nn
        class Net(nn.Module):
            def __init__(s):
                super().__init__(); s.inp = nn.Linear(NA, hidden); s.ws = nn.ModuleList([nn.Linear(hidden, hidden) for _ in range(layers)]); s.wn = nn.ModuleList([nn.Linear(hidden + NB, hidden) for _ in range(layers)])
                s.head = nn.Sequential(nn.Linear(2 * hidden, hidden), nn.ReLU(), nn.Linear(hidden, 1))
            def forward(s, x, src, dst, e, bi, nb):
                h = torch.relu(s.inp(x))
                for ws, wn in zip(s.ws, s.wn):
                    msg = wn(torch.cat([h[src], e], 1)); agg = torch.zeros_like(h).index_add_(0, dst, msg); h = h + torch.relu(ws(h) + agg)
                sm = torch.zeros(nb, h.shape[1]).index_add_(0, bi, h); cnt = torch.zeros(nb).index_add_(0, bi, torch.ones(len(bi))).clamp(min=1)[:, None]
                return s.head(torch.cat([sm / 20.0, sm / cnt], 1)).squeeze(1)
        self.net = Net()

class GNN:
    def __init__(self, params, seed, n_threads=4): self.p, self.seed, self.nt = params, seed, n_threads
    def fit(self, graphs, y):
        import torch; t0 = time.perf_counter(); torch.set_num_threads(self.nt); torch.manual_seed(self.seed); rng = np.random.default_rng(self.seed)
        self.ymu, self.ysd = float(y.mean()), float(y.std() + 1e-9); yt = torch.from_numpy(((y - self.ymu) / self.ysd).astype(np.float32)); p = self.p
        self.w = _Net(p["hidden"], p["layers"]); net = self.w.net; opt = torch.optim.Adam(net.parameters(), lr=p["lr"], weight_decay=p["weight_decay"]); n = len(graphs)
        for ep in range(p["epochs"]):
            net.train(); perm = rng.permutation(n)
            for k in range(0, n, p["batch"]):
                idx = perm[k:k + p["batch"]]; opt.zero_grad(); loss = torch.nn.functional.mse_loss(net(*_batch(graphs, idx)), yt[idx]); loss.backward(); opt.step()
        self.fit_time = time.perf_counter() - t0; return self
    def predict(self, graphs):
        import torch; t0 = time.perf_counter(); net = self.w.net; net.eval(); out = []
        with torch.no_grad():
            for k in range(0, len(graphs), 256): out.append(net(*_batch(graphs, np.arange(k, min(k + 256, len(graphs))))).numpy())
        self.pred_time = time.perf_counter() - t0; return np.concatenate(out) * self.ysd + self.ymu
