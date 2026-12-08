# scripts

- `common.py`: shared paths into the cache, the dev and cohort split, and the per-model run loop. Sealed.
- `run_baseline.py`: the 100-image dev baseline (results/baseline-dev/).
- `dev_power_check.py`: the dev power check with weights removed from graph inputs (results/power-check-dev/).
- `run_extension.py [run-name]`: the sealed extension; writes results/<run-name>/ and refuses an existing folder. Sealed.
