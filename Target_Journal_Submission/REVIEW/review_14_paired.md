# Revision round 14: calibration for paired model comparisons; length (response to "improvise more, remove all remaining rejection risks")

**Method note.** Self-conducted by the authoring AI agent; not independent peer review. No author can remove all rejection risks; this round closed the last testable item that needed no new compute.

## What was done
* **Amendment 7** (hash in `PREREGISTRATION.sha256`) was written before any width factor for paired MAE differences had been computed. Raw coverage for these intervals had already been seen, so the analysis is labelled exploratory; the factors themselves are fitted on the 11 original datasets and tested out of sample.
* Results (m = 20, 13 confirmatory, Ki and AqSolDB datasets): molecule bootstrap 79.5%; uncalibrated cluster-robust t 90.2%; uncalibrated jackknife 93.4%; calibrated cluster-robust t 94.2% (lowest dataset 91.5%) and jackknife 94.6% (lowest 92.5%). For SVR vs ExtraTrees: calibrated cluster-robust t 93.9% and jackknife 94.3%. P1-P3 all held. Factors are close to 1 (jackknife 1.06 at m = 20), i.e. the **uncalibrated jackknife is already a near-nominal default for paired comparisons** up to about 40 clusters; at m = 80 the lowest dataset falls to 87%, and m = 160 rests on two datasets.
* **Length.** Three secondary subsections (training-versus-test variability, predictors of the design effect, computing cost) were moved to the Supporting Information. Main text is about 8,100 words excluding tables and references, 40 PDF pages including SI. This is probably still long for the journal (limits unverified); the submitting author may need to trim further.

## Honest limits
1. Paired-difference calibration is exploratory in status (raw coverage seen earlier).
2. Not tested for RMSE, Spearman correlation or other metrics (RMSE intervals are asymmetric, so a half-width factor is not defined in the same way).
3. Graph-network comparisons have no pair (one model), so they are not covered.

## Remaining rejection risks
Moderate novelty; calibration limited to m <= ~40 and to the model and data families tested; no pretrained models; no coverage evidence on published fixed splits; long manuscript; the selected journal misses the user's 72-day cap (waived by the user); journal metrics, guidelines, author details, archive DOI and AI-policy check require a human.
