# Review round 08: competing researcher (hostile)

**Method note.** This round was carried out by the authoring AI agent under a distinct reviewer persona, with executable checks wherever a claim could be tested. It is not independent human peer review and does not replace it.

**Recommendation at this round:** reject (before rebuttal); major revision after

## Critique
1. "This is textbook survey statistics. Everyone knows scaffold-split test sets are correlated and that the cluster bootstrap undercovers with few clusters."
2. "Your estimand is artificial. Benchmarks are not random draws of clusters, so your coverage numbers describe an experiment, not a benchmark."
3. "The jackknife was picked after seeing H2 fail; it is p-hacking in the coverage domain."
4. "Why not conformal intervals or repeated-split variance, which the field already uses?"
5. "Eleven datasets; five conventional models; no graph networks. Ecological validity is low."
6. "ESOL has design effect 1 yet undercovers; so your mechanism is not the one you advertise."

## Responses and actions
| # | Response | Action |
|---|---|---|
| 1 | Conceded in part. The paper now states the tools are classical and no estimator is new; the value claimed is magnitude on chemical data plus a negative control. | Reframed Introduction and Discussion. |
| 2 | Conceded as the main limitation. The negative control and discussion show how the result depends on test composition. | Limitation 1 and Discussion rewritten. |
| 3 | The jackknife is explicitly labelled post hoc (Amendment 3), all pre-existing arrays reproduced bit-identically, and the pre-specified H2 failure is reported first. | No change. |
| 4 | Fair. Neither conformal nor repeated-split intervals address the same estimand (a confidence interval for a metric on a fixed model and test set). Not tested. | Added to Limitations as untested alternative. |
| 5 | Conceded. | Stated. |
| 6 | Accepted: the manuscript already says correlation within scaffolds is not the only cause (SE bias, noise in SE estimates). | Wording sharpened. |

## Residual threat
Rejection for "incremental" remains likely; there is no experiment inside this study that removes that risk.
