# Review round 10: final adversarial reviewer (attempt to break the study)

**Method note.** This round was carried out by the authoring AI agent under a distinct reviewer persona, with executable checks wherever a claim could be tested. It is not independent human peer review and does not replace it.

**Recommendation at this round:** no fatal flaw found; major open items listed

## Attacks tried and outcomes
| Attack | Result |
|---|---|
| Abstract/table numbers differ from stored results | All results numbers are generated from `results/*.csv|json` by `scripts/manuscript_numbers.py`; 492 numeric tokens traced; none unexplained. |
| Cluster bootstrap and CR variance implemented wrongly | Unit tests match statsmodels; independent re-simulation matches stored coverage within Monte Carlo error. |
| Leakage between train and pool | 55 per-cell assertions pass; asserted again at training time. |
| Seed selection after seeing results | Seeds 0-4 and master seed 20261223 fixed in the pre-registration before any result. |
| Weakened baselines | The baseline is the standard molecule bootstrap with B = 500 (B sensitivity 200/2000 shown); molecule t-interval also reported. |
| Hidden negative results | H2 failure, H3 failure, SE-bias diagnostics, the m-trend of the ICC method, the not-run singleton-removal experiment, and the unrecorded ChEMBL release are all reported. |
| Quick mode untested | Fixed; runs in 20 s. |
| Citation fabrication | 24/24 ledger entries verified in Crossref, Open Library or by search; manuscript cites 20 of them; no unverified preprint is cited. |
| Claim of novelty | Hedged; "to our knowledge" and "search not exhaustive". |
| Inconsistency between abstract and discussion on generality | Reconciled via the negative control. |

## Remaining weaknesses (unchanged by this review)
1. Estimand mismatch with fixed benchmark splits (open).
2. No experiment on a published deterministic scaffold-split benchmark.
3. Novelty modest; post hoc jackknife not confirmed on new data.
4. JCIM JCR quartile, impact factor, APC and author guidelines unverified.
5. The user's 72-day acceptance limit is not met by the chosen journal.
6. Authors, affiliations, COI, archive DOI are placeholders.
