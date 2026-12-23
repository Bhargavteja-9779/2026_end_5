# Revision round 13: non-ChEMBL data and a graph neural network (response to "continue, improve more")

**Method note.** Self-conducted by the authoring AI agent; not independent peer review. Rejection risk cannot be eliminated; this round tested the two remaining scientific objections that were testable on a 4-core CPU: "all data are ChEMBL" and "no neural model".

## Pre-registration
Amendment 6 (hash in `PREREGISTRATION.sha256`) was written before AqSolDB was downloaded and before any neural network was trained. k(m) remained the values fitted on the original 11 datasets.

## Results
| Hypothesis | Outcome |
|---|---|
| A1 AqSolDB: molecule bootstrap < 90%, uncalibrated cluster-robust t < 93% | Held: 80.8% and 85.6% |
| A2 AqSolDB: calibrated cluster-robust t in 92-97% at m = 20 | Held: 93.8% (jackknife 94.5%; SVR/ExtraTrees 93.2%) |
| G1 graph network: molecule bootstrap < 90% | Held: 73.5% over 24 datasets |
| G2 graph network: calibrated cluster-robust t in 92-97% (all datasets and unseen) | Held: 95.0% over 24 datasets (lowest 88.0%); 94.9% over the 13 datasets not used to fit k (lowest 89.3%) |

## Counter-findings reported in the manuscript
1. **The calibration breaks down at large m on AqSolDB**: calibrated cluster-robust t coverage 93.8% (m = 20), 92.2% (40), 90.1% (80), 86.5% (160). The recommendation is now limited to m up to about 40, and the limitation and scorecard say so.
2. For the graph network the worst single datasets are further from nominal (88.0% overall minimum; jackknife 85.0%).
3. AqSolDB is one dataset (no dataset-level inference) and overlaps chemically with ESOL (disclosed). Median design effect there is only 1.04 although the intra-cluster correlation is 0.47, and molecule-bootstrap coverage (80.8%) is higher than for the other datasets.
4. The graph network is small, untuned and run with two seeds; no pretrained models were tried.

## Checks
* Same cleaning, split, leakage assertions and coverage code; the GNN adds a model class only. 62 tests pass.
* All new numbers computed from `results_ext/extension2.json`.
* Abstract 248 words; manuscript about 8,800 words including references, 39 PDF pages (length limits of JCIM unverified).

## Remaining rejection risks
Moderate novelty; calibration limited to m <= 40 and to the model/data families tested; no pretrained models; no coverage on published fixed splits; selected journal misses the user's 72-day cap (waived by the user); journal metrics, guidelines, author details, archive DOI and AI-policy check require a human.
