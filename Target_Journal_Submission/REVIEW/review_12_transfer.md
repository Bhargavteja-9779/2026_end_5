# Revision round 12: transfer of the findings and the calibration (response to "improvise more, remove all rejection issues")

**Method note.** Self-conducted by the authoring AI agent; not independent peer review. No author can remove all rejection issues. This round targeted the scientific ones that remained after round 11 and could be tested with the compute available (4 CPU cores, no GPU).

## Gaps from round 11 and what was done
| Remaining gap | New work (pre-registered as Amendment 5 before data retrieval and model training; hash in `PREREGISTRATION.sha256`) | Outcome |
|---|---|---|
| Replication shared data type (IC50) with the main study | Six Ki-based ChEMBL targets (CHEMBL205, 214, 224, 228, 233, 234; 29,753 molecules), five original models, full m grid | E1 held (molecule bootstrap 74.2%, cluster-robust t 86.6%); E2 held (calibrated cluster-robust t 95.4%, lowest dataset 93.0%; jackknife 95.4%, lowest 93.3%) |
| Only five conventional fingerprint-based models | Two further families with fixed hyperparameters: Tanimoto-kernel SVR and ExtraTrees on RDKit descriptors, run on all 23 datasets at m = 20 | E3 held (molecule bootstrap 73.9%, calibrated cluster-robust t 94.9%); on the 12 datasets not used to fit k: 95.3% (lowest 92.9%), jackknife 95.3% (lowest 93.2%) |
| "Calibration may be in-sample" | Report the 12 unseen datasets separately (above); on the 11 datasets where k was fitted the new models gave 94.4% (lowest 89.2%) | Consistent; the in-sample set is the weakest |

## Honest counter-findings
1. The calibration costs about twice the width of the molecule bootstrap; no free lunch is claimed.
2. For the original datasets with new models the worst dataset is at 89.2% (cluster-robust t) and 87.0% (jackknife): a single dataset can still be miscalibrated.
3. All data are ChEMBL (20 of 23) or MoleculeNet; no time split or prospective data; no graph neural networks or pretrained models were tried (compute limits on CPU).
4. The new models ran at m = 20 only.
5. Hypotheses E1-E3 were set by the same agent that had seen earlier results; thresholds were fixed beforehand but the process is not independent.

## Checks
* Pipeline reuse: the same cleaning, split, leakage assertions and coverage code were used; new models only added to the model zoo (existing runs unaffected, 62 tests pass).
* Numeric audit of the new section: all numbers computed from `results_ext/extension.json`; only table labels and design constants were untraced.
* Manuscript is now about 8,200 words including references; JCIM's length limits could not be verified and may require trimming.

## Remaining rejection risks (unchanged in kind)
Novelty is moderate; no graph/pretrained models; no coverage on published fixed splits; the user's 72-day cap is not met by the selected journal (median 85 days); journal metrics, article charge and guidelines unverified; author details, archive DOI and AI-policy compliance require a human.
