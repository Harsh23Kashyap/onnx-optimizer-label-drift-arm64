# Exposure ledger

Which images each run has seen, so the evaluation cohort stays unseen until the sealed run.

| Date | Run | Images | Slice | Outputs |
|---|---|---|---|---|
| 2026-12-06 | baseline-dev | 100 (every 39th sorted Imagenette2-320 val image from index 0) | development | results/baseline-dev/ |
| 2026-12-06 | power-check-dev | the same 100 | development | results/power-check-dev/ |

The evaluation cohort (120 images drawn from the other 3825 with seed 254) has not been read by any run. A unit test (test_cohort_disjoint_from_dev) lists cohort file names to check disjointness; it does not load or run them.
