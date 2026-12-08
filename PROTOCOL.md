# Protocol: thread count and the DiTOX top-10 differences

## Status at registration

UNRUN; locally frozen on 2026-12-06 by `prt seal` (results/freeze.json). The development baseline and one power check ran before the seal on 100 development images (results/exposure-ledger.md).

## Question

The DiTOX paper (arXiv 2505.01892 v5, Table 3) reports that the default onnxoptimizer passes change the top-10 labels of ResNet50-caffe2 opset 9 on 13% of 5500 images. Our single-threaded baseline saw 0 of 100. Does ONNX Runtime's default multi-threading produce differences between the original and optimized model, and are they larger than the differences between two runs of the original alone?

## Hypothesis

With the default thread pool, the original and optimized ResNet50-caffe2 differ in top-10 lists on at least 5 of 120 images, and two runs of the original differ on at most a quarter as many. Mechanism check: the optimized model has IR version 4 against 3 for the original and a different graph input count (269 against 270), recorded per model in the summary.

## Data

Imagenette2-320 validation images (3925 JPEGs, a 10-class ImageNet subset from fast.ai), shared cache path in environment/README.md. Labels unused. Models: ONNX Model Hub resnet50-caffe2-v1-9.onnx and shufflenet-9.onnx, hashes checked by the runner.

## Evaluation cohort

Rule fixed now: drop the 100 development images (every 39th in sorted path order from index 0), sort the other 3825, shuffle with Python `random.Random(254)`, take the first 120. The development slice was used before the seal; the cohort was not.

## Methods

For each model: optimize with `onnxoptimizer.optimize` default passes and `onnx.checker.check_model`; build five ONNX Runtime CPU sessions with ENABLE_ALL: original and optimized at 1 thread, original and optimized at the default thread count (intra_op_num_threads 0), and a second original session at the default thread count. Preprocess each image once (resize shorter side to 256, center crop 224, ImageNet mean and std) and feed the same tensor to all five. Record the top-10 labels and scores. Runner: scripts/run_extension.py, library src/ditox_lite.py and scripts/common.py.

## Control

The strongest equally informed control is the original model run twice in two sessions with the same default threading (orig_tN against orig_tN_rerun). It sees the same inputs, threads and runtime; only the optimizer is absent. The single-thread original against optimized comparison is a second control that removes threading.

## Primary endpoint

Number of the 120 cohort images whose ResNet50-caffe2 top-10 label list differs between original and optimized at the default thread count, with its Wilson 95% interval. Numerical target for "reproduced": interval includes 13%. Precision floor: with 0 events the upper bound must fall below 3.25% (a quarter of 13%); 0 of 120 gives 3.10%, and 0 of 115 gives 3.23%, so 120 is the smallest round cohort that clears it.

## Analysis plan

- Independent unit: one image; all arms are paired on the same image, no clustering beyond the 10 Imagenette classes, which is not modeled.
- Minimum detectable effect: at n = 120, a true rate of 13% gives about 15.6 expected differing images; the chance of fewer than 5 is below 0.1% (binomial), so the reported rate would be seen if it held here.
- Discordant-pair floor: the optimizer-caused verdict needs at least 5 differing images in the primary comparison.
- Decision rule (coded in `verdict`): at least 5 differ and the rerun count is at most a quarter of that: optimizer-caused. At least 5 differ and the rerun count is above a quarter: run-to-run variation. Fewer than 5 and upper bound below 3.25%: reported rate excluded on this platform (the tie or equivalence outcome). Anything else: inconclusive.
- Method: counts and Wilson intervals; no test statistic beyond them. Seeds: cohort seed 254; inference has no random seed.
- Inconclusive: fewer than 5 differing images with an upper bound at or above a quarter of the reported rate, which by the precision floor applies only to ShuffleNetV1 (reported 1%).

## Secondary measures

- ShuffleNetV1 with the same five sessions (reported top-10 1%; not resolvable below about 3.1% at n = 120).
- Top-1 and top-5 counts, Kendall tau below 1 counts, and the single-thread comparison.
- Optimizer crash status, IR versions, node and graph input counts.
- Largest top-10 score difference, from the saved scores.

## Costs

About 2 minutes of CPU (estimate from the 38.5 s development run with 4 sessions on 100 images), under 300 MB of disk for the environment, no network during the run.

## Rerun tolerance

A clean rerun must give identical counts for every single-thread comparison. For the default-thread comparisons, counts may differ by at most 2 images per comparison, and the verdict must not change.

## Failure handling

An optimizer crash is recorded with its error and counts as a DiTOX-style finding, not a failed run. A model hash mismatch or broken seal stops the run. Any failed attempt keeps its directory and logs; a correction is written as AMENDMENT-1.md with a new run directory, never by editing outputs.

## Validation scope

Validated: the comparison code on a hand-built ONNX model (unit tests), the seal and no-overwrite guards, and cohort disjointness. Not validated: equivalence of our preprocessing to DiTOX's per-model preprocessing, behaviour on x86 CPUs, ONNX Runtime 1.21.1, and ILSVRC2017 inputs.

## Unrun

- The sealed extension: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- The clean rerun: the same command with the argument `extension-rerun-1` appended, which writes to results/extension-rerun-1/.
- The paper's other 11 Table 3 classifiers and the detection models.
