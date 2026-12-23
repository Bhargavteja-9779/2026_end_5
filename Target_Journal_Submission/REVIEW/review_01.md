# Review round 01: general reviewer (cheminformatics methods)

**Method note.** This round was carried out by the authoring AI agent under a distinct reviewer persona, with executable checks wherever a claim could be tested. It is not independent human peer review and does not replace it.

**Recommendation at this round:** major revision (before fixes)

## Summary of the submission as understood
Pre-specified Monte Carlo study: coverage of nominal 95% intervals for test-set MAE when test sets are whole scaffold clusters; molecule-level intervals undercover, cluster-aware intervals help but do not reach nominal.

## Findings
| ID | Severity | Finding | Action | Status |
|---|---|---|---|---|
| G1 | MAJOR | The headline ("molecule-level intervals overstate certainty") is stated unconditionally, but could be a property of how test sets are generated (random draws of whole scaffold clusters) and not of molecule-level intervals. No control shows that the machinery gives nominal coverage when independence holds. | Added a post hoc negative control (test sets of singleton-scaffold molecules only, 8 datasets, m = 30): all intervals 92.7-94.4%, design effect 1.00. Headline, abstract, discussion and limitations now conditional on test composition. | fixed, rerun |
| G2 | MAJOR | Mislabelled output: the McNemar table column "First_method_misses_more" counted cells where the first method had *more discordant hits*, the opposite meaning. Dataset label "freesolv" was rendered "freESOLv" by a string replace. Figure 1 said 7 interval methods (there are 8). | Column renamed and prose rewritten; label map replaced by a dictionary; figure fixed. | fixed |
| G3 | MAJOR | The manuscript explained the good coverage of paired differences by cancellation of cluster-level noise, an untested statement. | Computed it: absolute errors of paired models correlate at median r = 0.76, but the ICC of the paired differences is still 0.36 (vs 0.41 for single-model errors), so weaker clustering does not explain it. Text now says the reason was not isolated. | fixed |
| G4 | MINOR | Recommendation "treat the confidence level as an upper bound" overgeneralised given the negative control. | Reworded to apply to test sets with multi-molecule series. | fixed |
| G5 | MINOR | Hypothesis H1 refers to "high-ICC cells" without a definition. | Operationalised as above-median ICC; reported 100% (138/138 cells) and 100% of all 275 cells. | fixed |
| G6 | MINOR | Abstract of 329 words. | Rewritten to 244 words. | fixed |

## Remaining concerns (not fixable by editing)
The estimand is a random-cluster test set; real benchmarks are fixed splits. Stated in Limitations and not resolved.
