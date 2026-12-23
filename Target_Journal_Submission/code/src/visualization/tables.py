"""Manuscript tables generated from results/*.csv|json -> results/tables/*.csv and *.md (no hand-typed numbers)."""
import os, json, numpy as np, pandas as pd
from src.common import ROOT, RESULTS
T = os.path.join(RESULTS, "tables")
LAB = {"mol_boot": "Molecule bootstrap", "mol_t": "Molecule t-interval", "clu_boot": "Cluster bootstrap", "clu_cr_t": "Cluster-robust, t(m-1)", "clu_cr_z": "Cluster-robust, z", "deff_icc": "Design-effect (ICC)", "clu_cr_fpc": "Cluster-robust + FPC", "clu_jack_t": "Cluster jackknife, t(m-1)"}
def short(d): return {"esol": "ESOL", "lipophilicity": "Lipophilicity", "freesolv": "FreeSolv", "bace": "BACE"}.get(d, d.replace("chembl_CHEMBL", "CHEMBL"))
def _w(df, name, floatfmt=3):
    os.makedirs(T, exist_ok=True); df.to_csv(os.path.join(T, name + ".csv"), index=False)
    open(os.path.join(T, name + ".md"), "w").write(df.to_markdown(index=False, floatfmt=f".{floatfmt}f") + "\n")

def main():
    df = pd.read_csv(os.path.join(RESULTS, "raw_results.csv")); audit = [r for r in json.load(open(os.path.join(ROOT, "data", "processed", "DATA_AUDIT.json")))]
    a = pd.DataFrame([dict(Dataset=short(r["dataset"]), Raw=r.get("n_raw_records"), Unique=r.get("n_unique_molecules"), Analysed=r.get("n_final", "dropped (<800)"),
                           Scaffolds=r.get("scaffold_n_clusters", ""), Singleton_frac=r.get("scaffold_singleton_frac_of_clusters", np.nan), Largest_frac=r.get("scaffold_max_cluster_frac", np.nan)) for r in audit]); _w(a, "table1_datasets")
    m = pd.read_csv(os.path.join(RESULTS, "coverage_by_m_method.csv")); m["Coverage [95% CI over datasets]"] = m.apply(lambda r: f"{100*r.coverage:.1f} [{100*r.ci_lo:.1f}, {100*r.ci_hi:.1f}]", axis=1)
    t2 = m.pivot(index="method", columns="m", values="Coverage [95% CI over datasets]").reindex(list(LAB)); t2.index = [LAB[i] for i in t2.index]; _w(t2.reset_index().rename(columns={"index": "Method"}), "table2_coverage_by_m")
    d = pd.read_csv(os.path.join(RESULTS, "coverage_by_dataset_m20.csv")); p = d.pivot(index="dataset", columns="method", values="coverage")
    t3 = pd.DataFrame({"Dataset": [short(i) for i in p.index], "Molecule bootstrap": 100 * p["mol_boot"].values, "Cluster bootstrap": 100 * p["clu_boot"].values, "Cluster-robust t": 100 * p["clu_cr_t"].values,
                       "ICC (median)": d[d.method == "clu_cr_t"].set_index("dataset").loc[p.index, "icc"].values, "DEFF (median)": d[d.method == "clu_cr_t"].set_index("dataset").loc[p.index, "deff"].values,
                       "Median n test": d[d.method == "clu_cr_t"].set_index("dataset").loc[p.index, "nS"].values}); _w(t3, "table3_per_dataset_m20", 2)
    wd = d.pivot(index="dataset", columns="method", values="width"); ab = pd.DataFrame({"Variant": [LAB[k] for k in LAB], "Coverage (%)": [100 * p[k].mean() for k in LAB], "Width ratio vs molecule bootstrap (median over datasets)": [(wd[k] / wd["mol_boot"]).median() for k in LAB]}); _w(ab, "table4_ablation", 2)
    r = df[(df.kind == "mae") & (df.m == 20) & (df.f <= 0.10) & df.method.isin(["mol_boot", "clu_boot", "clu_cr_t"]) & (df.tag != "Bsens")]
    r = r.assign(Condition=np.where(r.tag == "noise", "10% label outliers (3 SD)", np.where(r.tag == "main", "sample=analyse=scaffold", "sample " + r.cs.str.replace("butina_", "Butina ") + " / analyse " + r.ca.str.replace("butina_", "Butina "))))
    t5 = (r.groupby(["Condition", "method"]).apply(lambda g: 100 * g.groupby("dataset").coverage.mean().mean(), include_groups=False).unstack().reindex(columns=["mol_boot", "clu_boot", "clu_cr_t"])); t5.columns = [LAB[c] for c in t5.columns]; _w(t5.reset_index(), "table5_robustness", 1)
    S = json.load(open(os.path.join(RESULTS, "statistics.json")))
    rows = [dict(Comparison=k.replace("mcnemar_", "").replace("_vs_", " vs "), Cells=v["n_cells"], Significant_after_Holm=v["n_sig_holm"], Cells_first_method_covers_more=v["n_a_only_gt_b_only"]) for k, v in S.items() if k.startswith("mcnemar_")]; _w(pd.DataFrame(rows), "table6_mcnemar", 0)
    e = pd.read_csv(os.path.join(RESULTS, "efficiency.csv")); e["Method"] = e.method.map(LAB); _w(e[["Method", "median_ms"]].rename(columns={"median_ms": "Median ms per test set"}), "table7_efficiency", 2)
    print("tables ->", T)
if __name__ == "__main__": main()
