# Pre-registered design (written 2026-12-23, BEFORE any model was trained or any result inspected)

## Working title
Do molecule-level confidence intervals overstate certainty? Cluster-aware uncertainty for model evaluation on chemical benchmarks.

## Problem
Benchmark papers report test-set metrics (MAE, RMSE, Spearman) with intervals/tests that treat test molecules as independent.
Test molecules are not independent draws: they come from congeneric series / shared scaffolds, and model errors are correlated within a series
(positive intra-cluster correlation, ICC). Classical survey statistics predicts that ignoring this inflates apparent precision by the design effect
DEFF = 1 + (m_bar - 1) * ICC. The statistics are classical (Cochran; Kish); the open empirical question is **how large the effect is on real chemical
benchmarks, for which models/metrics/clusterings, and whether practical cluster-aware reporting repairs it**. Prior art found: Ash et al. JCIM 2025
(method-comparison protocols: repeated resampling, effect sizes, Tukey); Bouthillier et al. MLSys 2021 (variance sources); Pernot & Savin arXiv 2003.00987
(probabilistic estimators, molecules as units). No study of test-molecule clustering was found; absence of evidence is NOT claimed as proof.

## Estimand (defined exactly)
Dataset D, clusters C (analysis clustering). For a training seed s: a random 50% of clusters form the training set T_s; remaining clusters form the **pool** P_s
(cluster-disjoint, so no train/test cluster leakage). A model f is trained on T_s. For a benchmark test set S = union of m clusters drawn uniformly without replacement
from the pool's clusters, the reported statistic is metric(f; S). The truth is theta_P = metric(f; P_s) (full pool). A 95% interval is *valid* if it covers theta_P in 95% of
draws of S. For paired comparison of models A,B on the same S: Delta = mean(|e_A|-|e_B|) over S vs theta_Delta on P_s.
Limitation (stated up front): the target is the finite pool, the training set is held fixed within each (seed, model) cell, and this quantifies test-set sampling
uncertainty only; training-set variability is treated separately in Exp 7.

## Hypotheses
H1: Molecule-level bootstrap/normal 95% CIs under-cover theta_P (coverage < 93%) on datasets with high residual ICC (ChEMBL series data), and coverage deteriorates as number of test clusters m grows (precision claimed grows with n, true precision is limited by m).
H2: Cluster bootstrap and cluster-robust (CR) intervals attain coverage within [93%, 97%] for m >= 20 clusters.
H3: For diverse sets (ESOL, Lipophilicity, FreeSolv) undercoverage is small (|coverage - 95%| < 2 points). If H3 is false the paper reports that.
H4 (null we will report if true): if DEFF ~ 1 everywhere, the paper's conclusion is that the problem is dataset-dependent and gives the diagnostic, not a universal alarm.
H5: Paired-difference tests (Delta) inherit the same problem; false-positive rate of molecule-level paired tests of H0: Delta = theta_Delta exceeds 5% where ICC of the paired differences is high.
H6: Misspecified analysis clustering (scaffold vs Butina) degrades coverage gracefully (never worse than molecule-level).

## Research questions -> experiments
RQ1 (Exp 1): How large are ICC(residual) and DEFF across datasets x models x clusterings?
RQ2 (Exp 2): Coverage/width of CI methods vs nominal: molecule bootstrap (B=500, percentile), molecule normal, cluster bootstrap (B=500, percentile), cluster-robust CR1 with t(m-1), DEFF-adjusted normal (proposed n_eff reporting), for MAE, RMSE, Spearman.
RQ3 (Exp 3, ablation of proposed protocol): remove (a) cluster resampling -> molecule bootstrap, (b) t(m-1) df correction, (c) n_eff reporting/DEFF scaling, (d) analysis-clustering choice.
RQ4 (Exp 4, robustness): vary m in {5,10,20,40,80}; misspecified analysis clusters; heavy-tailed noise injected into labels (10% of labels perturbed by 3 SD); removed singletons.
RQ5 (Exp 5, generalization): consistency across 12 datasets, 5 model families, 3 metrics; leave-one-dataset-out prediction of DEFF from dataset-level descriptors (cluster-size Gini, mean cluster size, singleton fraction).
RQ6 (Exp 6, efficiency): wall-clock cost of each CI method.
RQ7 (Exp 7, sensitivity): Butina distance thresholds {0.4, 0.6}, training fraction {0.3, 0.5, 0.7}, B in {200, 500, 2000}; contribution of training-set variability vs test-set variability.
RQ8 (Exp 8, error analysis): when/why do cluster-aware intervals fail (few clusters, one dominant cluster, heavy tails)?

## Data (fixed a priori, before modelling)
MoleculeNet (DeepChem S3): ESOL (delaney-processed.csv), Lipophilicity, FreeSolv (SAMPL.csv), BACE (bace.csv, pIC50).
ChEMBL REST API (pChEMBL, IC50, relation '=', one record per canonical SMILES, median): CHEMBL203, CHEMBL217, CHEMBL240, CHEMBL301, CHEMBL2971, CHEMBL206, CHEMBL220, CHEMBL279
(targets named by ID are verified against the API's pref_name at download; selection was made from commonly studied, well-populated targets BEFORE looking at any model result).
Datasets with < 800 molecules after cleaning are dropped and reported as dropped (not replaced).

## Models (all CPU)
Ridge (ECFP4 counts, 2048); RandomForest (200 trees); LightGBM (ECFP4 counts + RDKit 2D descriptors); MLP (sklearn, 2 hidden layers); Tanimoto kNN (k=5) [series-local, expected high ICC].
Hyperparameters fixed a priori (config/default.yaml), NOT tuned on test pools; the aim is variation in residual structure, not model ranking.

## Seeds
Master seed 20261223. Training/cluster-split seeds s = 0..4. Test-draw RNG seed derived deterministically = hash(master, dataset, model, s, m). Replicates R = 1000 test draws per cell (quick mode: R = 50, 3 datasets).
Seeds fixed now; no seed selection after observing results.

## Statistical analysis plan
Coverage: proportion with Monte Carlo SE sqrt(p(1-p)/R); aggregated over (seed, model) using cell-level mean and cluster-level (dataset) bootstrap over cells; mixed summaries reported with 95% CIs.
Coverage comparison between methods: paired by draw (McNemar test with Holm correction across methods) - unit of analysis = test draw.
Width ratio and DEFF: median [IQR] per dataset. Effect size: coverage difference in percentage points.
Decision rules: H1 supported only if coverage 95% CI upper bound < 95% in >= half of high-ICC cells; otherwise reported as not supported. Results reported whether or not they favour the proposed protocol.

## Known threats (pre-declared)
ChEMBL labels pool heterogeneous assays (label noise); equal-probability cluster sampling is one idealised model of a benchmark test set (real scaffold-split test sets are deterministic); training variability treated separately; no GNN baselines (CPU budget).

---
## Amendment 1 (2026-12-23, still before any model training or result inspection)
Original file sha256 (before this amendment): 0bf2ac455cc80874243cbd320c33fc9169cbdc90d7d26327b6557611c3c60aee
* **Primary clustering** for both test-set sampling and analysis: Bemis-Murcko scaffold (the unit used by scaffold-split benchmarks).
  Butina on ECFP4 Tanimoto at distance 0.4 (tight series, sim >= 0.6) and distance 0.6 (loose families, sim >= 0.4) are sensitivity analyses (Exp 7) and the
  misspecification pairs of Exp 4. Molecules with no ring system share the empty scaffold; they are each treated as their own singleton cluster (documented choice, because an
  acyclic "scaffold" is not chemical-series information).
* Primary metric: MAE (RMSE and Spearman secondary). Primary m for headline tables: m = 20 clusters.
* Fingerprints: Morgan radius 2, 2048 count features (hashed). Descriptor set for LightGBM: RDKit 2D descriptors (non-finite values imputed with train medians).
* Dataset cap: at most 8000 molecules per dataset, chosen by a seeded random subsample (seed = master seed) applied after cleaning.

---
## Amendment 2 (2026-12-23; made after seeing pool sizes of ONE trained cell (ESOL seed 0: pool 433 molecules) but before ANY coverage/interval result)
* Test sets are sampled WITHOUT replacement from a finite pool of M clusters, so sampling fraction f = m/M matters (finite-population correction, FPC = 1 - f on the variance).
* Headline analyses use only cells with f <= 0.10. Cells with 0.10 < f <= 0.50 are reported separately as "high sampling fraction"; cells with f > 0.50 are skipped.
* Added method `clu_cr_fpc` (CR variance x (1 - m/M), t_{m-1}); used only for the high-sampling-fraction sensitivity analysis. It is not part of the recommended protocol unless M is known.
* Consequence stated in advance: for small pools (ESOL, ChEMBL D2/CDK2) only the small-m settings enter the headline.
* Misspecification/sensitivity clusterings (Butina) change the clusters used for SAMPLING test sets and ANALYSIS only; the train/pool split is always scaffold-disjoint (so Butina-similar molecules can straddle train/pool; this changes error levels but not the conditional-on-model coverage logic).
* Datasets after the pre-registered size rule: FreeSolv dropped (639 < 800). 11 datasets analysed (3 MoleculeNet + 8 ChEMBL).

---
## Amendment 3 (2026-12-23; POST-HOC, made after the full pre-registered run was analysed) - exploratory, clearly labelled
Observed (pre-registered run, results/raw_results_v1_before_jackknife.csv): H2 NOT supported - cluster-robust t(m-1) coverage 84.9% (m=20) and ~90% (m>=80); cluster bootstrap 87.6% -> ~91%; molecule bootstrap ~75%.
Diagnostic (results/se_diagnostics.csv, computed from stored per-draw output): mean estimated SE / true sampling SD = 0.66 (molecule t) , 0.81 (CR, m=20), 0.91 (CR, m=80); share of draws with |err|/SE > 1.96 = 22% (molecule), 15% (CR, m=20); sampling distribution only mildly skewed (median skew 0.6, excess kurtosis 0.5).
Post-hoc hypothesis H7: residual under-coverage of cluster-aware intervals is mainly small-sample downward bias of the CR1 sandwich variance (few, heterogeneous clusters), not non-normality; a leave-one-cluster-out jackknife variance (CR3-type) with t(m-1) should reduce it.
Action: add method `clu_jack_t` (deterministic, consumes no random numbers, so all other methods' draws and results must reproduce exactly - checked against the v1 file). Rerun the full grid. The original methods and results remain reported; `clu_jack_t` is reported as exploratory.
A studentised cluster bootstrap was considered and NOT run (it consumes random numbers and would change the draws; diagnostics indicate bias in SE, not skewness, as the main cause).

---
## Amendment 4 (2026-12-23; written AFTER the main study, the manuscript draft and the ten internal review rounds, and BEFORE any confirmatory data were downloaded) - confirmatory replication
Reason: the main study contains post hoc components (jackknife, negative control, error concentration) and eleven datasets. We therefore define a **confirmatory set** that is analysed with the unchanged pipeline.
Honesty note: this is not blinded; the main results are known. What is fixed here is the dataset list, the analysis and the decision thresholds, all before any confirmatory data are retrieved.
* **Confirmatory targets (fixed now, from commonly studied well-populated ChEMBL targets, chosen without looking at any data for them):** CHEMBL1824 (HER2), CHEMBL4005 (PI3K-alpha), CHEMBL325 (HDAC1), CHEMBL251 (adenosine A2a receptor), CHEMBL230 (COX-2), CHEMBL244 (factor Xa). Same record filters as the main study (human single protein, IC50, relation '=', nM, pChEMBL). Names are verified against the API pref_name at download and reported. A target with fewer than 800 molecules after cleaning is dropped and reported, not replaced.
* **Pipeline:** identical code, config, models, seeds 0-4, R = 1000, m grid, f <= 0.10 rule, 8000-molecule cap, results in a separate results directory so that the main results are not altered.
* **Confirmatory hypotheses (dataset-level means over the confirmatory datasets, MAE, m = 20, f <= 0.10):**
  * C1: molecule-bootstrap coverage < 90%.
  * C2: cluster bootstrap and cluster-robust t coverage < 93% (i.e. the shortfall persists).
  * C3: jackknife coverage exceeds cluster-robust t by >= 2 percentage points (and is still < 93%).
  * C4: cluster-robust t minus molecule bootstrap >= 5 percentage points.
  Outcomes will be reported whether or not they hold.
* **Calibrated intervals (post hoc idea, but evaluated out of sample):** for symmetric intervals (clu_cr_t, clu_jack_t) the half-width is multiplied by k(m), where k(m) is the median over the ORIGINAL 11 datasets of the dataset-level 95th percentile of |error| / half-width, computed over all draws of all models and seeds at that m. k(m) is fixed from the original datasets only and is then applied unchanged to the confirmatory datasets; no refitting. A leave-one-dataset-out version is reported for the original datasets.
* **Fixed-split diagnostic (descriptive):** design effect of absolute errors on DeepChem-style deterministic scaffold-split test sets (80/10/10, scaffold groups sorted by size, largest to train) using scaffold and Butina clusters.

---
## Amendment 5 (2026-12-23; written AFTER Amendment 4 results, BEFORE any Ki data were retrieved and BEFORE any new model was trained) - other measurement type and other model families
Reason: the replication of Amendment 4 shares data source (ChEMBL IC50), measurement type and model families with the main study. This amendment tests whether the findings and the calibration factors k(m) transfer. The factors k(m) stay exactly as fitted on the original 11 datasets (results/calibration_lodo.csv); nothing is refitted.
* **New measurement type (E1, E2).** Six human single-protein ChEMBL targets with **Ki** records (standard_type = Ki; same relation, unit, pChEMBL and quality filters; same pipeline, five original models, seeds 0-4, R = 1000, full m grid, f <= 0.10 rule, 8000-molecule cap): CHEMBL205 (carbonic anhydrase II), CHEMBL214 (5-HT1A), CHEMBL224 (5-HT2A), CHEMBL228 (serotonin transporter), CHEMBL233 (mu opioid receptor), CHEMBL234 (dopamine D3). Chosen from commonly studied Ki-rich targets without looking at any data. A target below 800 molecules after cleaning is dropped and reported.
* **New model families (E3).** Two models with fixed hyperparameters, chosen now: **svr** = epsilon-SVR with Tanimoto (min-max on binary Morgan r2 2048-bit) kernel, C = 5, epsilon = 0.1, on standardised labels; **et** = ExtraTrees, 300 trees, max_features = 0.3, min_samples_leaf = 1, on RDKit descriptors only (training-median imputation). Run on all datasets of Amendments 1-5 that pass the floor (11 original, 6 confirmatory, Ki set), headline cell only (m = 20, f <= 0.10), paired comparison svr vs et only.
* **Hypotheses (dataset-level means, MAE, m = 20):**
  * E1: on the Ki datasets, molecule-bootstrap coverage < 90% and cluster-robust t coverage (uncalibrated) < 93%.
  * E2: on the Ki datasets, the cluster-robust t interval calibrated with k(20) from the original datasets covers between 92% and 97%; the same for the jackknife with its k(20).
  * E3: for svr and et on all datasets, molecule-bootstrap coverage < 90% and calibrated cluster-robust t coverage between 92% and 97%.
  Outcomes are reported whether or not they hold. If E2 or E3 fail, the manuscript will say that the calibration does not transfer.

---
## Amendment 6 (2026-12-23; written AFTER Amendment 5 results, BEFORE the external dataset was downloaded and BEFORE any neural network was trained) - non-ChEMBL data and a graph neural network
Reason: remaining gaps after Amendment 5 are (i) all data except three MoleculeNet sets come from ChEMBL, (ii) no neural graph model. k(m) stays exactly as fitted on the original 11 datasets; nothing is refitted.
* **External dataset (A1, A2).** AqSolDB curated aqueous solubility (logS; 9,982 compounds from several sources; file `results/data_curated.csv` of github.com/mcsorkun/AqSolDB, SMILES column `SMILES`, label `Solubility`), the same cleaning pipeline, 8000-molecule cap. Not ChEMBL and not a single-assay set. It overlaps chemically with ESOL (a MoleculeNet solubility set); this is disclosed, not corrected. Run with the five original models over the full m grid, and with svr and et at m = 20. It is ONE dataset: no dataset-level inference is made; results are summarised over its 25 (model x seed) cells for the five original models.
  * A1: molecule-bootstrap coverage < 90% and uncalibrated cluster-robust t < 93% (mean over cells, m = 20).
  * A2: cluster-robust t calibrated with the original-data k(20) covers between 92% and 97% (mean over cells).
* **Graph neural network (G1, G2).** A message-passing network implemented in this repository (PyTorch, CPU): atom features (element one-hot over C,N,O,S,F,Cl,Br,I,P,other; degree; formal charge; hybridisation; aromatic; total Hs), bond features (type, conjugated, in ring), 3 message-passing layers with hidden size 128 and edge-conditioned sum aggregation, sum+mean readout, 2-layer MLP head, Adam lr 1e-3, weight decay 1e-5, batch size 64, 40 epochs, standardised labels, no early stopping and no tuning. Run on all datasets of Amendments 1-6 that pass the floor with split seeds 0 and 1 only (compute limit), headline cell only (m = 20, f <= 0.10), paired comparison not used.
  * G1: over all datasets, molecule-bootstrap coverage < 90%.
  * G2: calibrated cluster-robust t (k(20) from the original datasets) covers between 92% and 97% (mean over datasets), reported separately for the datasets not used to fit k.
  Outcomes are reported whether or not they hold; if G2 fails the manuscript will say that the calibration does not transfer to graph networks.

---
## Amendment 7 (2026-12-24; written BEFORE any calibration factor for paired differences was computed) - calibration for paired MAE differences (exploratory)
Honesty note: the raw coverage of the paired-difference intervals on all datasets has already been seen (Amendments 1-6). What has not been computed is any width factor for them, so this analysis is exploratory but its factors are evaluated out of sample.
* Series: the four pre-specified paired MAE differences (rf-lgbm, rf-ridge, knn-rf, lgbm-mlp) on the datasets of Amendments 1-6 that have them, and svr-et at m = 20 (Amendment 5 models; the graph network has no pair).
* Factors kd(m), fitted on the original 11 datasets only, exactly as k(m) for MAE (median over datasets of the dataset-level 95th percentile of |error| / half-width, over all draws and pairs), for cluster-robust t and the jackknife.
* Hypotheses (dataset-level means, m = 20): P1, uncalibrated molecule bootstrap < 90% (already seen, restated); P2, calibrated cluster-robust t and jackknife cover 92-97% on the 6 confirmatory datasets, the 6 Ki datasets and AqSolDB taken together (13 datasets); P3, the same for svr-et on all datasets at m = 20 not used to fit (12 plus AqSolDB). Also report m = 5, 10, 40 where available. The outcome is reported whether or not it holds.
