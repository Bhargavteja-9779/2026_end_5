# Review round 04: machine-learning methodology and code reviewer

**Method note.** This round was carried out by the authoring AI agent under a distinct reviewer persona, with executable checks wherever a claim could be tested. It is not independent human peer review and does not replace it.

**Recommendation at this round:** minor revision after fixes

## Checks performed
* Ran the full test suite (60 tests): 4 interval tests (CR matches statsmodels; singleton clusters reduce to iid; ICC recovery; synthetic-truth coverage), 55 per-cell leakage tests (no scaffold or SMILES shared between train and pool), and 1 new independent re-implementation test.
* New test `tests/test_independent_coverage.py` re-simulates one cell (CHEMBL203, seed 0, random forest, m = 20) with a different RNG stream and code that shares nothing with `src/statistics/intervals.py` (pandas + statsmodels cluster covariance + plain numpy bootstrap) and requires agreement with the stored coverage within Monte Carlo error. Passed.
* Ran `run_all.py --mode quick` end to end.
* Checked NaN handling: NaN only where a method is undefined by design (finite-population variant in misspecified/singleton designs).

## Findings
| ID | Severity | Finding | Action | Status |
|---|---|---|---|---|
| M1 | MAJOR | `run_all.py --mode quick` crashed in the variance-decomposition step (needs >= 2 split seeds). The smoke test had never been executed before this review. | Added guards: quick mode skips analyses that cannot run and records the reason; full mode still raises. Quick run now finishes in 20 s. | fixed |
| M2 | MAJOR | Interval code was only validated against its own pipeline. | Independent re-implementation test added (passes). | fixed |
| M3 | MINOR | Hyperparameters are fixed, untuned; models differ in tuning effort. | Intentional and pre-registered; the study concerns evaluation uncertainty, not ranking. | accepted |
| M4 | MINOR | Test draws are shared across models within a cell (paired design). | Stated; models are never treated as independent replicates. | accepted |
| M5 | MINOR | `README` said quick mode used 50 draws; config uses 40. | README states 40 draws and notes the pre-registration text (50); the pre-registration file itself is left unedited. | fixed |
| M6 | MINOR | Bit-exact reproducibility is not guaranteed (multi-threaded libraries; live ChEMBL download). | Disclosed in README; SHA-256 of the downloaded files recorded. | accepted |
| M7 | MINOR | `scripts/run_trainfrac_sens.py` and the singleton experiment were added after the main run. | Disclosed as post hoc in the manuscript. | accepted |
