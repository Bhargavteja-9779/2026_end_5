# Review round 05: dataset and external-validity reviewer

**Method note.** This round was carried out by the authoring AI agent under a distinct reviewer persona, with executable checks wherever a claim could be tested. It is not independent human peer review and does not replace it.

**Recommendation at this round:** major revision (limitations remain)

## Findings
| ID | Severity | Finding | Action | Status |
|---|---|---|---|---|
| D1 | MAJOR | Real benchmarks are usually one fixed (often deterministic) scaffold split; the estimand here is repeated random draws of whole clusters from a held-out pool. The conclusions might not transfer. | Negative control and discussion now show the problem depends on test composition; deterministic rare-scaffold test sets would presumably be less affected. Limitation 1 states the estimand mismatch. Not resolvable without new benchmark designs. | partly addressed, open |
| D2 | MAJOR | Eleven datasets, 8 from one source (ChEMBL IC50 pooled across assays) with assay noise; no time-split or prospective set. | Stated in Limitations (data). Landrum & Riniker 2024 cited for assay noise. | open |
| D3 | MINOR | Five datasets capped at 8000 molecules by seeded subsampling, which thins series and may lower within-cluster correlation. | Disclosed; effect direction stated (may understate the problem). Not tested. | open |
| D4 | MINOR | FreeSolv dropped (639 < 800). | Declared in pre-registration Amendment 2 and in Table 1. | accepted |
| D5 | MINOR | ChEMBL release version not recorded. | Disclosed; SHA-256 of files recorded. | accepted |
| D6 | MINOR | Scaffold clusters are a crude proxy for series; similar molecules with different scaffolds were not clustered in the headline. | Misspecification experiment with Butina clusters (d = 0.4, 0.6) included; results reported. | accepted |
| D7 | MINOR | Leakage: Butina-similar molecules can straddle the scaffold-disjoint split. | Stated in the pre-registration (Amendment 2). Affects error levels, not the conditional-on-model coverage logic. | accepted |
