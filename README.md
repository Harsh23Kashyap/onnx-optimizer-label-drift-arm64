# ONNX Optimizer label changes on an arm64 CPU

[Study website](https://harsh23kashyap.github.io/onnx-optimizer-label-drift-arm64/)

A reproduction and small extension of one result from DiTOX (Louloudakis and Rajan, "DiTOX: Fault Detection and Localization in the ONNX Optimizer", CC 2026, arXiv 2505.01892 v5). This is independent work; it is not affiliated with or endorsed by the authors or the University of Edinburgh.

## Question
DiTOX Table 3 reports that the default onnxoptimizer passes change the ResNet50-caffe2 top-10 label list on 13% of 5500 ILSVRC2017 images. Does that rate appear on an Apple arm64 CPU with onnxruntime 1.20.1, and does default multi-threading add differences beyond a rerun control?

## Finding
- ResNet50-caffe2 (opset 9), original against optimized at default threads: 0 of 120 images differ at top-10, Wilson 95% interval 0% to 3.10%. The registered target, an interval that includes 13%, was missed. The upper bound is below the 3.25% precision floor, so the sealed rule gives "reported rate excluded on this platform". We read this as a difference in setup. It does not show an error in the paper.
- Control: two sessions of the original model at default threads differ on 0 of 120. Original against optimized at one thread: 0 of 120.
- ShuffleNetV1 (opset 9): 0 of 120 in all three comparisons; the reported 1% is below our 3.10% bound, so this model is inconclusive.
- Top-1 and top-5 lists differ on 0 of 120 images everywhere. The largest top-10 score shift was 2.92e-06 (ResNet50-caffe2) and 3.16e-06 (ShuffleNetV1).

Full numbers: FINDINGS.md, CLAIMS.md, claims.json.

## What was reproduced, extended and measured
- Reproduced: the DiTOX comparison (top-K label lists before and after optimization, Kendall tau below 1 counts as different), reimplemented in src/ditox_lite.py, on two of the paper's Table 3 classifiers. Dev baseline on 100 images: 0 of 100 differ, outside the stated tolerance (BASELINE_FIDELITY.md).
- Extended: a sealed test of default threading against a rerun control on 120 cohort images (PROTOCOL.md, sealed in results/freeze.json).
- Checked: a separately written validator (validate/) recomputed every count and the verdict and rejected 6 of 6 planted corruptions; a clean rerun matched on 53 of 53 compared fields with byte-identical per-image rows.

## The application
website/ is a static page with the paper's aim and method, the reproduction, one interval chart and a case workbench: pick a model, one of the 120 images and a session, and see the rank ledger, the score table and a JSON export. website/tools/check_export.py checks an export against the site data.

## Run it
Inputs (about 110 MB of models plus the Imagenette2-320 archive) live outside this folder in `../../cache/`; environment/README.md lists URLs and sha256 values.

```
cd environment && uv sync -p 3.11 --frozen && cd ..
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
environment/.venv/bin/python scripts/run_extension.py my-run-1
python3 validate/validate_extension.py my-run-1 my-run-1
cd website && npm ci && npm run build && npm run check && npm run preview
```

run_extension.py refuses to write into an existing results folder, so pick a new run name each time. The validator writes results/<record>-validation.json and also refuses to overwrite.

## Evidence labels
Each claim in claims.json carries one: actual local execution, separately implemented local validation, clean rerun, fresh reproduced, unrun.

## Limits
One machine type (Apple arm64), one onnxruntime version (1.20.1, the paper used 1.21.1), two of the paper's 13 Table 3 classifiers, Imagenette (10 classes) instead of ILSVRC2017, one shared preprocessing for both models, and 120 images, which cannot resolve rates near 1%. Not run: x86 CPUs, ILSVRC2017 inputs, per-model preprocessing, the other classifiers and the detection models.

## Licenses and credits
Our code is MIT (LICENSE). DiTOX, onnxoptimizer and the ONNX Model Hub are Apache License 2.0; see THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md. Images are not redistributed here.

## Assistance
Written with help from AI coding and writing tools; every number comes from the saved outputs in results/.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
