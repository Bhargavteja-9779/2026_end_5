"""Amendment 6: AqSolDB (A1, A2) and graph neural network (G1, G2).  python -m scripts.analyze_extension2"""
import os, json, numpy as np, pandas as pd
from src.common import ROOT, RESULTS
from src.statistics import analysis as A, calibration as C
OUT = os.path.join(ROOT, "results_ext"); os.makedirs(OUT, exist_ok=True)
ktab = C.k_table(C.ratios(os.path.join(RESULTS, "coverage")))
METH = ("mol_boot", "mol_t", "clu_boot", "clu_cr_t", "clu_jack_t"); out = {}
def cdir(d): return os.path.join(ROOT, d, "coverage")
# ---- AqSolDB: five original models, full grid
aq = A.load_long(cdir("results_aq")); h = aq[(aq.tag == "main") & (aq.kind == "mae") & (aq.f <= 0.10 + 1e-9)]
cells = h[h.m == 20]; out["aq"] = dict(n_cells=int(cells.groupby(["series", "seed"]).ngroups), cov20={me: float(cells[cells.method == me].coverage.mean()) for me in METH},
    cell_range20={me: [float(cells[cells.method == me].coverage.min()), float(cells[cells.method == me].coverage.max())] for me in METH}, icc=float(cells[cells.method == "clu_cr_t"].icc_med.median()), deff=float(cells[cells.method == "clu_cr_t"].deff_med.median()),
    by_m={me: {int(m): float(g.coverage.mean()) for m, g in h[h.method == me].groupby("m")} for me in METH})
rows = C.apply_R(C.ratios(cdir("results_aq")), ktab); rows.to_csv(os.path.join(OUT, "aq_calibrated.csv"), index=False); r20 = rows[rows.m == 20].set_index("method")
out["aq"]["cal20"] = {me: float(r20.loc[me].cov_calibrated) for me in ("clu_cr_t", "clu_jack_t")}; out["aq"]["cal_by_m"] = {me: {int(r.m): float(r.cov_calibrated) for r in rows[rows.method == me].itertuples()} for me in ("clu_cr_t", "clu_jack_t")}
# calibrated coverage per cell (model, seed) at m=20, to report spread
z = C.ratios(cdir("results_aq"))
k20 = float(ktab[(ktab.method == "clu_cr_t") & (ktab.m == 20)].k_median.iloc[0]); out["aq"]["k20"] = k20
out["A1"] = bool(out["aq"]["cov20"]["mol_boot"] < 0.90 and out["aq"]["cov20"]["clu_cr_t"] < 0.93); out["A2"] = bool(0.92 <= out["aq"]["cal20"]["clu_cr_t"] <= 0.97)
# ---- AqSolDB with svr/et
x = A.load_long(cdir("results_newmodels_aq")); hx = x[(x.tag == "main") & (x.kind == "mae") & (x.m == 20) & (x.series.isin(["svr", "et"]))]
out["aq"]["svr_et_cov20"] = {me: float(hx[hx.method == me].coverage.mean()) for me in METH}; out["aq"]["svr_et_cal20"] = {me: float(C.apply_R(C.ratios(cdir("results_newmodels_aq")), ktab).set_index(["method", "m"]).loc[(me, 20)].cov_calibrated) for me in ("clu_cr_t", "clu_jack_t")}
# ---- GNN
grp = {"orig": "results_gnn_orig", "conf": "results_gnn_conf", "ki": "results_gnn_ki", "aq": "results_gnn_aq"}; fr = []; R = {}; gof = {}
for g_, d_ in grp.items():
    if not os.path.isdir(cdir(d_)) or not os.listdir(cdir(d_)): continue
    y_ = A.load_long(cdir(d_)); y_["group"] = g_; fr.append(y_); rr = C.ratios(cdir(d_)); R.update(rr); gof.update({k[0]: g_ for k in rr})
G = pd.concat(fr); hg = G[(G.tag == "main") & (G.kind == "mae") & (G.m == 20) & (G.f <= 0.10 + 1e-9) & (G.series == "gnn")]
per = hg.groupby(["method", "dataset", "group"]).coverage.mean().reset_index(); per.to_csv(os.path.join(OUT, "gnn_per_dataset.csv"), index=False)
def agg(df, me): x_ = df[df.method == me].groupby("dataset").coverage.mean(); return x_
out["gnn"] = dict(n=int(per.dataset.nunique()), cov20={me: float(agg(per, me).mean()) for me in METH}, ds_range20={me: [float(agg(per, me).min()), float(agg(per, me).max())] for me in METH}, by_group={})
mae_gnn = {}
for me in METH: mean, lo, hi = A.boot_over_datasets(agg(per, me).values); out["gnn"].setdefault("ci", {})[me] = [lo, hi]
ap = C.apply_R(R, ktab); c = ap[ap.m == 20].set_index("method"); out["gnn"]["cal20"] = {me: dict(mean=float(c.loc[me].cov_calibrated), min=float(c.loc[me].cov_calibrated_min), n=int(c.loc[me].n_datasets)) for me in ("clu_cr_t", "clu_jack_t")}
nf = {k: v for k, v in R.items() if gof.get(k[0]) != "orig"}; cn = C.apply_R(nf, ktab); cn = cn[cn.m == 20].set_index("method")
out["gnn"]["not_fitted"] = {me: dict(mean=float(cn.loc[me].cov_calibrated), min=float(cn.loc[me].cov_calibrated_min), n=int(cn.loc[me].n_datasets)) for me in ("clu_cr_t", "clu_jack_t")}
for g_ in grp:
    Rg = {k: v for k, v in R.items() if gof.get(k[0]) == g_}
    if not Rg: continue
    cg = C.apply_R(Rg, ktab); cg = cg[cg.m == 20].set_index("method"); pg = per[per.group == g_]
    out["gnn"]["by_group"][g_] = dict(n=int(pg.dataset.nunique()), mol_boot=float(agg(pg, "mol_boot").mean()), clu_cr_t=float(agg(pg, "clu_cr_t").mean()), cal_cr_t=float(cg.loc["clu_cr_t"].cov_calibrated), cal_cr_t_min=float(cg.loc["clu_cr_t"].cov_calibrated_min), cal_jk=float(cg.loc["clu_jack_t"].cov_calibrated), cal_jk_min=float(cg.loc["clu_jack_t"].cov_calibrated_min))
out["G1"] = bool(out["gnn"]["cov20"]["mol_boot"] < 0.90); out["G2"] = bool(0.92 <= out["gnn"]["cal20"]["clu_cr_t"]["mean"] <= 0.97 and 0.92 <= out["gnn"]["not_fitted"]["clu_cr_t"]["mean"] <= 0.97)
# GNN accuracy context: median pool MAE per dataset relative to random forest is not part of the pre-registration; recorded for transparency
json.dump(out, open(os.path.join(OUT, "extension2.json"), "w"), indent=1); print(json.dumps({k: out[k] for k in ("A1", "A2", "G1", "G2")})); print(json.dumps(out["aq"], indent=0)[:1800]); print(json.dumps(out["gnn"], indent=0)[:3000])
