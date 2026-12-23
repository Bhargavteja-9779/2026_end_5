# Revision round 11: response to the user's request to "improvise more and remove all rejections"

**Method note.** Self-conducted by the authoring AI agent. It is not independent peer review. Rejection risk cannot be removed by an author; this round attacked the specific rejection grounds identified in rounds 2, 5, 8 and 9 with new experiments, and the outcome of each is reported whether or not it helped.

## Rejection grounds from earlier rounds and what was done
| Ground (round) | New work | Result | Status |
|---|---|---|---|
| "Only describes a problem; no remedy; 'textbook statistics'" (2, 8) | Width-calibration factors k(m) fitted on the 11 original datasets (median of dataset-level 95th percentile of abs error / half-width), tested leave-one-dataset-out and, unchanged, on new data. | Calibrated cluster-robust t: LODO 94.3% at m = 20; on the six new datasets 95.1% (lowest dataset 93.0%). Price: about 2.1 times the molecule-bootstrap width. | Improves contribution; calibration is post hoc in origin, its test is not. |
| "Jackknife and other findings are post hoc / possibly p-hacked" (3, 8, 9) | Amendment 4 written and hashed BEFORE downloading six further ChEMBL targets (CHEMBL1824, 4005, 325, 251, 230, 244) with four numerical hypotheses C1-C4. | All four held: molecule bootstrap 73.0%, cluster bootstrap 89.1%, cluster-robust t 86.2%, jackknife 90.2% (+4.0 points over cluster-robust t). | Resolved for repeatability; same data source and not blinded (stated). |
| "Estimand does not match fixed benchmark splits" (5, 8, 9) | Design effect on DeepChem-style deterministic scaffold splits for all 17 datasets. | Scaffold clusters are empty by construction (DEFF 1.00); Butina 0.4 gives median DEFF 1.24 (up to 2.02), Butina 0.6 1.44 (up to 3.30). Coverage on fixed splits cannot be measured (no truth). | Partly resolved: the limitation is now quantified and an actionable recommendation (use similarity clusters) follows. Not resolved: no coverage on a published fixed split. |
| "Eleven datasets only" (3, 5) | Six more datasets, 17 in total. | Same conclusions. | Reduced. |
| "No calibration of nominal level" (3, S8) | See first row. | | Resolved for random-cluster test sets. |

## Findings of this round (honest counter-findings)
1. Calibration factors vary across datasets (k at m = 20 from 1.21 to 2.01); leave-one-dataset-out minimum coverage 86.5% for cluster-robust t and 84.5% for the jackknife, and 91% of datasets reach at least 90%. The manuscript states that a single dataset can still be miscalibrated.
2. Calibrated intervals are about twice as wide as the molecule bootstrap; a reader can reasonably argue this is the honest width, not a defect.
3. The confirmatory set is all ChEMBL IC50 data with the same models; it supports repeatability, not generality. Stated in Limitations.
4. Coverage of calibrated intervals for m = 80 and 160 rests on 2 and 1 confirmatory datasets; Table 8 shows them but the text does not claim them.
5. No claim is made for RMSE, other metrics, other model families (e.g., graph networks), or fixed splits.

## Technical checks
* New unit tests (calibration recovers nominal coverage when datasets share an error distribution; flags a shortfall when one dataset is different). Suite: 62 passed.
* The confirmatory run used the unchanged pipeline via environment-variable redirection of the data and results directories; the main results files were not touched (statistics.json and raw_results.csv reproduced as before).
* All new numbers in the manuscript are produced by `manuscript_numbers.py` from result files; the numeric-token audit found no new untraced values.

## Remaining rejection risks (not removable by this agent)
1. Novelty remains moderate (classical estimators, empirical calibration).
2. No coverage evidence on published fixed splits or on other data sources (e.g. time splits, graph models).
3. The selected journal does not meet the user's 72-day acceptance cap (measured median 85 days); impact factor, quartile, APC and guidelines unverified.
4. AI-authorship policy, author details, archive DOI: human actions.
