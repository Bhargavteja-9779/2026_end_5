"""All figures are generated from results/*.csv|json (no hand-entered numbers). Static, print-oriented: marker + linestyle + direct label carry identity as well as colour."""
import os, json, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from src.common import ROOT, RESULTS
FIG = os.path.join(RESULTS, "figures"); INK, MUTE, GRID = "#191919", "#666666", "#e6e6e6"
COL = {"mol_boot": "#257de0", "mol_t": "#00b894", "clu_boot": "#f47230", "clu_cr_t": "#191919", "clu_cr_z": "#f2a600", "deff_icc": "#ee7fac", "clu_cr_fpc": "#6a4ce2", "clu_jack_t": "#008a17"}
MK = {"mol_boot": "o", "mol_t": "s", "clu_boot": "^", "clu_cr_t": "D", "clu_cr_z": "v", "deff_icc": "P", "clu_cr_fpc": "X", "clu_jack_t": "*"}
LS = {"mol_boot": "-", "mol_t": "--", "clu_boot": "-", "clu_cr_t": "-", "clu_cr_z": ":", "deff_icc": "-.", "clu_cr_fpc": ":", "clu_jack_t": "-"}
LAB = {"mol_boot": "Molecule bootstrap", "mol_t": "Molecule t-interval", "clu_boot": "Cluster bootstrap", "clu_cr_t": "Cluster-robust, t(m-1)", "clu_cr_z": "Cluster-robust, z", "deff_icc": "Design-effect (ICC)", "clu_cr_fpc": "Cluster-robust + FPC", "clu_jack_t": "Cluster jackknife, t(m-1)"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": MUTE, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK, "text.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True, "savefig.dpi": 300, "figure.dpi": 120})
def _save(fig, name): os.makedirs(FIG, exist_ok=True); fig.savefig(os.path.join(FIG, name + ".png"), bbox_inches="tight", facecolor="white"); fig.savefig(os.path.join(FIG, name + ".pdf"), bbox_inches="tight"); plt.close(fig)
def short(d): return {"esol": "ESOL", "lipophilicity": "Lipophilicity", "freesolv": "FreeSolv", "bace": "BACE"}.get(d, d.replace("chembl_CHEMBL", "CHEMBL"))

def fig_workflow():
    fig, ax = plt.subplots(figsize=(10, 2.7)); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 30)
    boxes = ["Public data\nMoleculeNet, ChEMBL\nstandardise, de-duplicate", "Clusters\nBemis-Murcko scaffold;\nButina on ECFP4", "Cluster-disjoint split\ntrain | held-out pool\n(5 seeds)",
             "5 model families\npool predictions;\ntheta_P = pool metric", "R draws of m clusters\n8 interval methods\ncover theta_P ?"]
    w, gap = 16.0, 4.0
    for i, t in enumerate(boxes):
        x = 1.5 + i * (w + gap); ax.add_patch(FancyBboxPatch((x, 8), w, 15, boxstyle="round,pad=0.3,rounding_size=1.2", fc="#f5f5f5", ec=MUTE, lw=0.8)); ax.text(x + w / 2, 15.5, t, ha="center", va="center", fontsize=7)
        if i < len(boxes) - 1: ax.annotate("", xy=(x + w + gap - 0.4, 15.5), xytext=(x + w + 0.6, 15.5), arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.9))
    ax.text(50, 3, "Unit of analysis: dataset (11) > training seed (5) > test draw (R = 1000). Coverage is judged against the full held-out pool.", ha="center", fontsize=7.5, color=MUTE); _save(fig, "fig01_workflow")

def fig_coverage_vs_m():
    d = pd.read_csv(os.path.join(RESULTS, "coverage_by_m_method.csv")); fig, ax = plt.subplots(figsize=(5.4, 3.7))
    ax.axhspan(0.93, 0.97, color="#eeeeee", zorder=0); ax.axhline(0.95, color=MUTE, lw=0.8, ls="--")
    for me in ["mol_boot", "mol_t", "clu_boot", "clu_cr_t", "deff_icc"]:
        g = d[d.method == me].sort_values("m")
        if g.empty: continue
        ax.fill_between(g.m, g.ci_lo, g.ci_hi, color=COL[me], alpha=0.12, lw=0); ax.plot(g.m, g.coverage, color=COL[me], marker=MK[me], ls=LS[me], lw=1.6, ms=5, label=LAB[me])
    ax.set_xscale("log", base=2); ax.set_xticks(sorted(d.m.unique())); ax.set_xticklabels(sorted(d.m.unique())); ax.set_xlabel("Test clusters m (scaffolds)"); ax.set_ylabel("Empirical coverage of nominal 95% CI (MAE)")
    ax.set_ylim(0.6, 1.0); ax.legend(frameon=False, fontsize=7.5, loc="lower left", ncol=2, columnspacing=1.0); ax.text(ax.get_xlim()[0], 0.952, " nominal", fontsize=7, color=MUTE, va="bottom"); _save(fig, "fig02_coverage_vs_m")

def fig_dataset_dumbbell():
    d = pd.read_csv(os.path.join(RESULTS, "coverage_by_dataset_m20.csv")); a = d[d.method == "mol_boot"].set_index("dataset").coverage; b = d[d.method == "clu_cr_t"].set_index("dataset").coverage
    c = d[d.method == "clu_cr_t"].set_index("dataset").deff; order = a.sort_values().index; fig, ax = plt.subplots(figsize=(5.4, 3.6)); y = np.arange(len(order))
    ax.hlines(y, a[order], b[order], color="#bbbbbb", lw=2); ax.scatter(a[order], y, color=COL["mol_boot"], marker="o", s=34, label=LAB["mol_boot"], zorder=3); ax.scatter(b[order], y, color=COL["clu_cr_t"], marker="D", s=30, label=LAB["clu_cr_t"], zorder=3)
    ax.axvline(0.95, color=MUTE, ls="--", lw=0.8); ax.set_yticks(y); ax.set_yticklabels([short(i) for i in order]); ax.set_xlabel("Coverage at m = 20 scaffolds (mean over models and seeds)"); ax.legend(frameon=False, fontsize=7.5, loc="upper left"); ax.set_xlim(0.58, 0.97); ax.grid(axis="y", visible=False); _save(fig, "fig03_dataset_coverage_m20")

def fig_deff():
    d = pd.read_csv(os.path.join(RESULTS, "icc_deff_by_dataset_model.csv")); order = d.groupby("dataset").deff.median().sort_values().index; fig, ax = plt.subplots(figsize=(5.4, 3.4))
    data = [d[d.dataset == o].deff.values for o in order]; ax.boxplot(data, vert=True, tick_labels=[short(o) for o in order], flierprops=dict(marker=".", ms=3), medianprops=dict(color=COL["clu_boot"], lw=1.6), boxprops=dict(color=MUTE), whiskerprops=dict(color=MUTE), capprops=dict(color=MUTE))
    ax.axhline(1, color=MUTE, ls="--", lw=0.8); ax.set_yscale("log"); ax.set_yticks([1.0, 1.2, 1.4, 1.6, 1.8]); ax.set_yticklabels(["1.0", "1.2", "1.4", "1.6", "1.8"]); ax.yaxis.set_minor_formatter(plt.NullFormatter()); ax.set_ylabel("Design effect of the MAE estimate (m = 20)"); plt.setp(ax.get_xticklabels(), rotation=40, ha="right"); ax.grid(axis="x", visible=False); _save(fig, "fig04_design_effect")

def fig_ablation():
    d = pd.read_csv(os.path.join(RESULTS, "coverage_by_dataset_m20.csv")); ms = ["mol_boot", "mol_t", "clu_boot", "clu_cr_z", "clu_cr_t", "clu_jack_t", "deff_icc"]
    cov = d.groupby("method").coverage.mean().reindex(ms); wd = d.pivot(index="dataset", columns="method", values="width"); rel = (wd[ms].div(wd["mol_boot"], axis=0)).median().reindex(ms)
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.0), sharey=True, gridspec_kw={"wspace": 0.08}); y = np.arange(len(ms))[::-1]
    for ax, v, lab, ref in ((axs[0], cov, "Coverage at m = 20 (nominal 0.95)", 0.95), (axs[1], rel, "Median width / molecule-bootstrap width", 1.0)):
        ax.hlines(y, ref if ref == 1.0 else v.min() - 0.02, v.values, color="#cccccc", lw=1.5)
        for yy, m_ in zip(y, ms): ax.scatter(v[m_], yy, color=COL[m_], marker=MK[m_], s=42, zorder=3, edgecolor="white", linewidth=0.5)
        ax.axvline(ref, color=MUTE, ls="--", lw=0.8); ax.set_xlabel(lab); ax.grid(axis="y", visible=False)
    axs[0].set_yticks(y); axs[0].set_yticklabels([LAB[m_] + (" *" if m_ == "clu_jack_t" else "") for m_ in ms]); axs[0].set_xlim(0.70, 0.97); axs[1].set_xlim(0.9, 1.75)
    fig.text(0.01, -0.09, "* post hoc, exploratory (Amendment 3)", fontsize=6.5, color=MUTE); _save(fig, "fig05_ablation")

def fig_robustness(df):
    sub = df[(df.kind == "mae") & (df.method.isin(["mol_boot", "clu_boot", "clu_cr_t"])) & (df.m == 20) & (df.f <= 0.10)]
    cond = {"main": "scaffold->scaffold", "misspec": None, "noise": "label outliers"}; rows = []
    for (tag, cs, ca, noise), g in sub.groupby(["tag", "cs", "ca", "noise"]):
        if tag == "Bsens": continue
        lab = "10% label outliers" if tag == "noise" else (f"sample {cs.replace('butina_', 'B')} / analyse {ca.replace('butina_', 'B')}" if tag != "main" else "sample = analyse = scaffold")
        for me, gg in g.groupby("method"): rows.append(dict(cond=lab, method=me, cov=gg.groupby("dataset").coverage.mean().mean()))
    r = pd.DataFrame(rows).pivot(index="cond", columns="method", values="cov").sort_values("clu_cr_t"); fig, ax = plt.subplots(figsize=(5.8, 3.4)); y = np.arange(len(r))
    for me in ["mol_boot", "clu_boot", "clu_cr_t"]: ax.scatter(r[me], y, color=COL[me], marker=MK[me], s=34, label=LAB[me], zorder=3)
    ax.axvline(0.95, color=MUTE, ls="--", lw=0.8); ax.set_yticks(y); ax.set_yticklabels(r.index, fontsize=7); ax.set_xlabel("Coverage (m = 20, mean over datasets)"); ax.set_xlim(0.64, 0.97); ax.legend(frameon=False, fontsize=7.5, loc="upper left", bbox_to_anchor=(0.0, 1.16), ncol=3, columnspacing=1.0, handletextpad=0.2); ax.grid(axis="y", visible=False); _save(fig, "fig06_robustness")

def fig_error(df):
    S = json.load(open(os.path.join(RESULTS, "statistics.json"))); rho = S["exp8b_error_concentration_posthoc"]["clu_cr_t"]["spearman_cov_vs_top5_share"]
    s = df[(df.tag == "main") & (df.kind == "mae") & (df.method == "clu_cr_t") & (df.f <= 0.10)]; ec = pd.read_csv(os.path.join(RESULTS, "error_concentration.csv"))
    g20 = s[s.m == 20].merge(ec, on=["dataset", "seed", "series"]); fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.1), gridspec_kw={"wspace": 0.35})
    axs[0].scatter(g20.top5_share, g20.coverage, color=COL["clu_cr_t"], s=12, alpha=0.6, edgecolor="none"); axs[0].axhline(0.95, color=MUTE, ls="--", lw=0.8)
    axs[0].set_xlabel("Share of pool's total |error| in its 5 worst scaffolds"); axs[0].set_ylabel("Cluster-robust t coverage (m = 20)"); axs[0].text(0.97, 0.05, f"Spearman rho = {rho:.2f}\n({len(g20)} cells; post hoc)", transform=axs[0].transAxes, ha="right", fontsize=7.5)
    g = s.groupby("m").coverage.agg(["mean", lambda v: v.quantile(.1), lambda v: v.quantile(.9)]); axs[1].fill_between(g.index, g.iloc[:, 1], g.iloc[:, 2], color=COL["clu_cr_t"], alpha=0.12); axs[1].plot(g.index, g["mean"], color=COL["clu_cr_t"], marker="D", ms=4)
    axs[1].axhline(0.95, color=MUTE, ls="--", lw=0.8); axs[1].set_xscale("log", base=2); axs[1].set_xticks(sorted(g.index)); axs[1].set_xticklabels(sorted(g.index)); axs[1].set_xlabel("Test clusters m"); axs[1].set_ylabel("Coverage: mean and 10-90% of cells"); _save(fig, "fig07_error_analysis")

def fig_efficiency():
    e = pd.read_csv(os.path.join(RESULTS, "efficiency.csv")).sort_values("median_ms"); fig, ax = plt.subplots(figsize=(5.0, 2.8)); ax.barh([LAB[m] for m in e.method], e.median_ms, color=[COL[m] for m in e.method], height=0.6, edgecolor="white")
    ax.set_xscale("log"); ax.set_xlabel("Median wall-clock per test set (ms), n~200, m=20, 14 series, B=500"); ax.grid(axis="y", visible=False); _save(fig, "fig08_efficiency")

def fig_lodo():
    d = pd.read_csv(os.path.join(RESULTS, "dataset_descriptors.csv")); fig, ax = plt.subplots(figsize=(4.6, 3.3))
    ax.scatter(d.mean_cluster_size, d.deff, color=COL["clu_boot"], s=34, zorder=3)
    for _, r in d.iterrows(): ax.annotate(short(r.dataset), (r.mean_cluster_size, r.deff), fontsize=6.5, xytext=(3, 3 if r.dataset != "chembl_CHEMBL206" else -9), textcoords="offset points")
    ax.axhline(1, color=MUTE, ls="--", lw=0.8); ax.set_xlabel("Mean scaffold-cluster size in the pool (molecules)"); ax.set_ylabel("Design effect (m = 20)"); ax.set_xlim(1.4, 2.7); ax.set_ylim(0.97, 1.75); _save(fig, "fig09_deff_vs_structure")

def fig_data():
    a = pd.DataFrame([r for r in json.load(open(os.path.join(ROOT, "data", "processed", "DATA_AUDIT.json"))) if "n_final" in r]); fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.0)); y = np.arange(len(a))
    axs[0].barh(y, a.n_final, color="#9fc3ee", height=0.6, edgecolor="white"); axs[0].set_yticks(y); axs[0].set_yticklabels([short(i) for i in a.dataset], fontsize=7); axs[0].set_xlabel("Molecules after cleaning"); axs[0].grid(axis="y", visible=False)
    axs[1].barh(y - 0.17, a.scaffold_singleton_frac_of_clusters, height=0.32, color=COL["mol_boot"], label="Singleton scaffolds (fraction of clusters)"); axs[1].barh(y + 0.17, a.scaffold_max_cluster_frac, height=0.32, color=COL["clu_boot"], label="Largest scaffold (fraction of molecules)")
    axs[1].set_yticks(y); axs[1].set_yticklabels([]); axs[1].legend(frameon=False, fontsize=6.5, loc="upper center", bbox_to_anchor=(0.45, 1.22)); axs[1].set_xlim(0, 1.0); axs[1].grid(axis="y", visible=False); _save(fig, "fig10_datasets")

def main():
    df = pd.read_csv(os.path.join(RESULTS, "raw_results.csv"))
    for f in (fig_workflow, fig_coverage_vs_m, fig_dataset_dumbbell, fig_deff, fig_ablation, fig_efficiency, fig_lodo, fig_data): f()
    fig_robustness(df); fig_error(df); print("figures ->", FIG)
if __name__ == "__main__": main()
