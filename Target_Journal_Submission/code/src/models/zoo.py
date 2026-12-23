import time, numpy as np
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.neural_network import MLPRegressor
import lightgbm as lgb
from sklearn.svm import SVR
from sklearn.ensemble import ExtraTreesRegressor

class Model:
    """fit(Xfp, Xdesc, y) / predict(...). Features: Morgan count fp (2048); lgbm also uses RDKit descriptors (train-median imputed)."""
    def __init__(self, name, params, seed, n_jobs=4):
        self.name, self.p, self.seed, self.n_jobs = name, params, seed, n_jobs
    def _prep(self, fp, desc):
        return np.log1p(fp)
    def fit(self, fp, desc, y):
        t = time.perf_counter(); n, p = self.name, self.p
        if n == "ridge": self.m = Ridge(alpha=p["alpha"]).fit(self._prep(fp, desc), y)
        elif n == "rf": self.m = RandomForestRegressor(n_estimators=p["n_estimators"], max_features=p["max_features"], min_samples_leaf=p["min_samples_leaf"],
                                                       n_jobs=self.n_jobs, random_state=self.seed).fit(self._prep(fp, desc), y)
        elif n == "lgbm":
            self.med = np.nanmedian(desc, 0); self.med[~np.isfinite(self.med)] = 0.0
            self.m = lgb.LGBMRegressor(n_estimators=p["n_estimators"], learning_rate=p["learning_rate"], num_leaves=p["num_leaves"], subsample=p["subsample"],
                                       subsample_freq=p["subsample_freq"], colsample_bytree=p["colsample_bytree"], random_state=self.seed, n_jobs=self.n_jobs, verbose=-1
                                       ).fit(self._X_lgb(fp, desc), y)
        elif n == "mlp":
            self.ymu, self.ysd = y.mean(), y.std() + 1e-9
            self.m = MLPRegressor(hidden_layer_sizes=tuple(p["hidden"]), alpha=p["alpha"], max_iter=p["max_iter"], early_stopping=True, validation_fraction=0.1,
                                  n_iter_no_change=15, random_state=self.seed).fit(self._prep(fp, desc), (y - self.ymu) / self.ysd)
        elif n == "svr":
            self.ymu, self.ysd = y.mean(), y.std() + 1e-9; self.Xb = (fp > 0).astype(np.float32); self.na = self.Xb.sum(1)
            self.m = SVR(kernel="precomputed", C=p["C"], epsilon=p["epsilon"]).fit(self._tani(self.Xb, self.Xb, self.na, self.na), (y - self.ymu) / self.ysd)
        elif n == "et":
            self.med = np.nanmedian(desc, 0); self.med[~np.isfinite(self.med)] = 0.0
            self.m = ExtraTreesRegressor(n_estimators=p["n_estimators"], max_features=p["max_features"], min_samples_leaf=p["min_samples_leaf"], n_jobs=self.n_jobs, random_state=self.seed).fit(np.where(np.isfinite(desc), desc, self.med), y)
        elif n == "knn": self.Xb = (fp > 0).astype(np.float32); self.ytr = y; self.na = self.Xb.sum(1)
        self.fit_time = time.perf_counter() - t; return self
    @staticmethod
    def _tani(A, Bm, na, nb):
        inter = A @ Bm.T; return inter / (na[:, None] + nb[None, :] - inter + 1e-9)
    def _X_lgb(self, fp, desc):
        d = np.where(np.isfinite(desc), desc, self.med); return np.hstack([fp, d])
    def predict(self, fp, desc):
        t = time.perf_counter(); n = self.name
        if n in ("ridge", "rf"): out = self.m.predict(self._prep(fp, desc))
        elif n == "lgbm": out = self.m.predict(self._X_lgb(fp, desc))
        elif n == "mlp": out = self.m.predict(self._prep(fp, desc)) * self.ysd + self.ymu
        elif n == "svr":
            Q = (fp > 0).astype(np.float32); out = self.m.predict(self._tani(Q, self.Xb, Q.sum(1), self.na)) * self.ysd + self.ymu
        elif n == "et": out = self.m.predict(np.where(np.isfinite(desc), desc, self.med))
        elif n == "knn":
            Q = (fp > 0).astype(np.float32); inter = Q @ self.Xb.T; sim = inter / (Q.sum(1)[:, None] + self.na[None, :] - inter + 1e-9)
            k = self.p["k"]; idx = np.argpartition(-sim, k - 1, axis=1)[:, :k]; w = np.take_along_axis(sim, idx, 1) + 1e-9
            out = (w * self.ytr[idx]).sum(1) / w.sum(1)
        self.pred_time = time.perf_counter() - t; return out
