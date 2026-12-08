# validate

- `validate_extension.py <run-name> <record-name>`: separate validator; imports nothing from src/ or scripts/. Recomputes cohort, counts, intervals and verdict and runs 6 planted corruptions. Needs the cached images and models.
- `compare_rerun.py`: compares extension-run-1 with extension-rerun-1 and wrote results/rerun.json (refuses to overwrite).
