# Cluster-aware uncertainty for model evaluation on chemical benchmarks - code package

Reproduces every number, table and figure of the manuscript *Do Molecule-Level Confidence Intervals Overstate Certainty? Cluster-Aware Uncertainty for Model Evaluation on Chemical Benchmarks*.

## What it does
1. Downloads public data (MoleculeNet ESOL, Lipophilicity, FreeSolv, BACE; ChEMBL IC50 data for eight targets) and records SHA-256 of each file (`data/raw/PROVENANCE.json`).
2. Cleans and clusters molecules (RDKit standardisation, InChIKey de-duplication, Bemis-Murcko scaffolds, Butina clusters), writes `data/processed/` and `DATA_AUDIT.json`.
3. Splits each dataset into train / held-out pool by whole scaffold clusters (5 seeds), trains 5 model families, stores pool predictions.
4. Draws R = 1000 test sets of m whole clusters from each pool, builds 8 interval types and records whether each covers the metric on the full pool.
5. Analyses coverage, width, ICC / design effect, McNemar and dataset-level statistics, diagnostics, error analysis, then makes figures and tables.

## Quick start
```bash
pip install -r requirements.txt            # or: conda env create -f environment.yml
python run_all.py --mode quick             # 3 datasets, 1 seed, 40 test draws per cell -> results_quick/  (a few minutes; checks the pipeline, NOT the paper numbers)
python run_all.py --mode full              # all datasets, 5 seeds, R = 1000 -> results/ (about 100 CPU-minutes summed over workers; roughly 35 min on 4 cores)
python -m pytest tests -q                  # 4 statistical unit tests + 55 per-cell leakage tests (need the full run's predictions for the leakage tests)
```
Network access is needed once, for the downloads (`--skip-download` re-uses `data/raw/`). ChEMBL data are fetched live from the public API; the release is not recorded, so re-downloading later may yield slightly different records. The SHA-256 values in `data/raw/PROVENANCE.json` identify the files used in the paper.

## Layout
| Path | Content |
|---|---|
| `config/default.yaml` | all settings: seeds, datasets, models and hyperparameters, m grid, B, R |
| `experiments/PREREGISTRATION.md` (+ `.sha256`) | design written before any result, with three dated amendments (the third is post hoc) |
| `src/data`, `src/preprocessing` | download, cleaning, clustering |
| `src/models`, `src/training` | model zoo and the cluster-disjoint split / training |
| `src/statistics/intervals.py` | the eight interval methods, ICC, design effect, effective n |
| `src/evaluation/coverage.py` | test-set sampling and coverage simulation |
| `src/statistics/analysis.py`, `extra.py`, `diagnostics.py` | statistics, LODO, variance decomposition, error analysis, SE diagnostics |
| `src/visualization` | figures and tables from stored results |
| `scripts/` | training-fraction sensitivity, manuscript number extraction and DOCX builder |
| `tests/` | unit and leakage tests |
| `results/` | `raw_results.csv`, `statistics.json`, CSV tables, figures, logs, per-test-set arrays |

## Using the interval methods on your own benchmark
```python
import numpy as np
from src.statistics.intervals import all_intervals, effective_n
L = np.abs(y_true - y_pred)[:, None]          # per-molecule loss, shape (n, 1)
clusters = scaffold_ids                       # integer cluster label per test molecule, 0..m-1
ci = all_intervals(L, clusters, B=500, rng=np.random.default_rng(0), methods=["clu_cr_t", "clu_jack_t", "clu_boot"])
n_eff, deff = effective_n(L, clusters)
```
Cluster-aware intervals were still optimistic in our experiments (about 85-90% actual coverage for nominal 95%); see the paper.

## Determinism and compute
Seeds derive from `master_seed` and hashed keys (`src/common.rng_for`); training uses fixed seeds; results should reproduce on the same library versions (`requirements.txt`). CPU only. Multi-threaded library calls can change floating-point summation order slightly; coverage counts were stable in our re-run (385 stored arrays identical when the jackknife method was added).

## Known limitations of the package
* `--mode quick` uses 40 draws (the pre-registration text mentions 50); it is a smoke test.
* The experiment that removes singleton clusters (pre-registered) was not implemented.

## Revision additions (pre-registration Amendment 4)
* `python -m scripts.run_confirmatory` (about 35 min on 4 cores): downloads six further ChEMBL targets (`chembl_targets_confirm` in the config), cleans, trains and runs the coverage grid into `data/processed_confirm/` and `results_confirm/`.
* `python -m src.statistics.calibration` (k(m) factors, leave-one-dataset-out) then `python -m scripts.analyze_confirmatory` (C1-C4 and calibrated coverage on the confirmatory datasets).
* `python -m scripts.fixed_split_diagnostic` (run once with `CAE_PROC=processed_confirm CAE_DIAG_OUT=results_confirm/fixed_split_diagnostic_confirm.csv` for the new set): design effect on deterministic scaffold splits.
* Amendment 5: `sh scripts/run_extension.sh` (about 1 hour on 4 cores; Ki download + 5 models + full grid, then SVR/ExtraTrees at m = 20 on the three dataset groups), then `python -m scripts.analyze_extension` (E1-E3, writes `results_ext/`).
* Amendment 6: `sh scripts/run_extension2.sh` (about 1.5 hours; AqSolDB download and runs, graph network on all datasets with seeds 0 and 1; needs `torch` CPU build), then `python -m scripts.analyze_extension2`.
* Amendment 7 (no new compute): `python -m scripts.analyze_paired_calibration` (factors for paired MAE differences; writes `results_ext/paired_calibration.json`).
* `python -m scripts.make_revision_artifacts` writes Tables 7-9 and Figure 8; `python -m scripts.build_manuscript` then rebuilds the DOCX.
* The ChEMBL release version is not recorded.
