# Review round 03: statistician

**Method note.** This round was carried out by the authoring AI agent under a distinct reviewer persona, with executable checks wherever a claim could be tested. It is not independent human peer review and does not replace it.

**Recommendation at this round:** major revision

## Checks performed
Recomputed from stored per-draw arrays: bias of the estimator relative to its sampling SD; fixed-dataset coverage-versus-m; within-dataset association of coverage with error concentration; H1 decision rule at cell level.

## Findings
| ID | Severity | Finding | Action | Status |
|---|---|---|---|---|
| S1 | MAJOR | Coverage-versus-m mixes datasets: 11 datasets at m <= 20, 8 at m = 40, 6 at m = 80, 3 at m = 160 (f <= 0.10 rule). The apparent trends could be composition effects. | Re-computed on fixed datasets (3 datasets reaching m = 160; 6 reaching m = 80). Molecule-bootstrap coverage 74.2 -> 70.6 (3 datasets); cluster methods plateau ~91 (fixed sets: 91.0, 90.7, 91.6). Reported in Results and in the hypothesis scorecard. | fixed |
| S2 | MAJOR | Is undercoverage caused by bias of the ratio estimator (clusters drawn with equal probability, truth is molecule-weighted)? | Median |bias|/SD = 0.07 at m = 20 (Monte Carlo noise alone is ~0.03); a bias of 0.1 SD costs <0.2 points of coverage. Not the cause. Added to Results. | fixed |
| S3 | MAJOR | Unit of inference: only 11 datasets; percentile bootstrap over 11 units is approximate; Wilcoxon p = 0.001 is the attainable floor, not strong evidence. | Added caveat to Methods and Limitations; inference on the headline gap rests on effect size and consistency (270/275 cells). | fixed |
| S4 | MINOR | Models and seeds share test-set draws within a dataset, so cells are dependent. | Averaged within dataset before inference; stated in Methods. | fixed |
| S5 | MINOR | Error-concentration association is confounded with pool size (rho = -0.71 between top-5 share and number of clusters). | Added within-dataset (demeaned) association: rho = -0.70 for cluster-robust t. Labelled post hoc. | fixed |
| S6 | MINOR | The H1 decision rule used a normal approximation to the binomial; irrelevant at coverages near 0.75 and R = 1000 but should be stated. | Stated as a binomial interval; rule satisfied by 100% of cells. | fixed |
| S7 | MINOR | No correction for testing 7 hypotheses. | Hypotheses are reported descriptively with effect sizes; no p-value-based claims across hypotheses. | accepted |
| S8 | OPEN | No calibration of a nominal level that would deliver 95% actual coverage; recommendations stop short of an inflation factor. | Stated as limitation / future work. | open |
