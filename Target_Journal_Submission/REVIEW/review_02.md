# Review round 02: novelty and prior-art reviewer

**Method note.** This round was carried out by the authoring AI agent under a distinct reviewer persona, with executable checks wherever a claim could be tested. It is not independent human peer review and does not replace it.

**Recommendation at this round:** major revision; novelty is the main risk

## Prior-art checks performed
* Verified-in-ledger prior work: Ash et al. 2025 (method-comparison protocols), Fooladi et al. 2025 (OOD evaluation), Pernot & Savin 2020, Bouthillier et al. 2021, Landrum & Riniker 2024, Yang et al. 2019, Wu et al. 2018, Sheridan 2013. All reference records were checked in Crossref, Open Library, or by web search (`supplementary/reference_ledger.csv`).
* Two further extended web searches this round (cluster-robust / design-effect / ICC for molecular benchmark test sets; clustered-bootstrap coverage for test-set metrics). No chemistry-specific study of test-set interval validity under molecular clustering was found. General ML sources show the cluster bootstrap is used for correlated test windows and that it can undercover with few clusters (blog and preprint-level material, not cited).
* Absence of a paper in our searches is not evidence that none exists; the manuscript says so.

## Findings
| ID | Severity | Finding | Action | Status |
|---|---|---|---|---|
| N1 | MAJOR | All statistical tools (design effect, CR1/CR3, cluster bootstrap) are classical; the "contribution" risks being "known statistics applied to a new domain". | Introduction states plainly that no new estimator is proposed; contribution framed as quantified evidence on chemical benchmarks plus a reporting protocol. | fixed in framing; risk remains |
| N2 | MAJOR | Undercoverage of cluster-robust and cluster-bootstrap intervals with few clusters is known in the statistics literature, so Result 2 is not itself new. | Discussion now says so and cites Cameron & Miller 2015 and Bell & McCaffrey 2002; our added value is the magnitude on chemical data. | fixed |
| N3 | MINOR | Overlap with Ash et al. and Fooladi et al. (JCIM 2025) must be described accurately. | Described by title-level scope only; the manuscript does not claim details of those papers that we did not read in full. | fixed |
| N4 | MINOR | Several 2026 arXiv items turned up in searches only as snippets. | Not cited (unverified). | n/a |

## Assessment
Novelty is modest: an empirical measurement, a negative control, and a practical protocol. Value to JCIM readers is plausible; novelty remains the most likely ground for rejection.
