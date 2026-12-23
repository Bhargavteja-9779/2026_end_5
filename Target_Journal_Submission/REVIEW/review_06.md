# Review round 06: compute, efficiency and reproducibility reviewer

**Method note.** This round was carried out by the authoring AI agent under a distinct reviewer persona, with executable checks wherever a claim could be tested. It is not independent human peer review and does not replace it.

**Recommendation at this round:** minor revision

## Checks performed
Parsed run logs: model training for all 55 cells took about 8 minutes; the full coverage grid took about 93 CPU-minutes summed over workers (the pipeline used 4 workers). Quick mode: 20 s. Hardware recorded in `results/logs/hardware.json` (4 CPU cores, no GPU). Interval timings measured per test set.

## Findings
| ID | Severity | Finding | Action | Status |
|---|---|---|---|---|
| C1 | MINOR | The first draft of the Data Availability section claimed "about 6 CPU hours" without support. | Replaced by the measured figure (about 100 CPU-minutes summed over workers). | fixed |
| C2 | MINOR | `hardware.json` was not saved for the main run. | Written now (detected hardware of the machine that ran everything). | fixed |
| C3 | MINOR | Per-draw arrays total about 830 MB, too large for a review package. | Package ships `raw_results.csv` (one row per cell, method, metric), tables, figures, statistics, and logs; per-draw arrays regenerate with `run_all.py --mode full`. | accepted |
| C4 | MINOR | Timings come from a shared container and vary a few percent between runs (cluster-robust t: 0.16-0.17 ms). | Reported with 2 decimals, labelled as median per test set; no ranking claim among the three fastest. | accepted |
| C5 | INFO | No GPU or large-model experiments; all methods run in milliseconds. | n/a | n/a |
