# Baseline fidelity

Written before the baseline ran (2026-12-06). The Verdict section is filled after the run.

## Reported

DiTOX (arXiv 2505.01892 v5), Table 3, default fuse and eliminate setting, ILSVRC2017 validation, 5500 images, share of inputs whose top-K label list differs between the original and the optimized model:

- ResNet50-caffe2 (opset 9): top-1 0%, top-5 2%, top-10 13%.
- ShuffleNetV1 (opset 9): top-1 0%, top-5 0.7%, top-10 1%.
- Section 6.2: top-1 never changed in any classifier.
- Both rows are among the 11 the paper attributes to the implicit format version upgrade on opsets 7 to 9.

The authors release aggregate result files (results/classification in the code repository) but no per-image outputs on images we can obtain, so a released-output replay is not possible. This baseline is the smallest run that can show the reported ordering, on the development slice only.

## Ours

- Images: Imagenette2-320 validation (fast.ai, a 10-class subset of ImageNet; 3925 JPEGs), not ILSVRC2017. Labels are not used. Development slice: 100 images, every 39th image in sorted path order from index 0.
- Models: ONNX Model Hub `resnet50-caffe2-v1-9.onnx` (sha256 822daa93...ba0dd) and `shufflenet-9.onnx` (sha256 3642c540...309e6f), validated/ tree on the main branch, downloaded 2026-12-06.
- Software: onnx 1.17.0, onnxoptimizer 0.3.13 (the repository's pins), onnxruntime 1.20.1 (repository pin; the paper text names 1.21.1), Python 3.11, macOS arm64 CPU, one thread.
- Preprocessing: resize shorter side to 256, center crop 224, ImageNet mean and std, for both models. DiTOX uses per-model preprocessing; both arms of the comparison get the identical tensor, so this changes the inputs, not the comparison.
- Comparison: an image counts as different at K when the original and optimized top-K label lists are not identical. Kendall tau below 1 (the DiTOX criterion) is also recorded.
- Optimizer call: `onnxoptimizer.optimize(model)` with default passes, then `onnx.checker.check_model`, which is what `python -m onnxoptimizer in out` does.

## Tolerance

Stated before running. The baseline reproduces the paper's ordering if all of these hold on the 100-image slice:

1. Top-1 differs on at most 1 of 100 images for each model.
2. ResNet50-caffe2 top-10 differs on more images than ShuffleNetV1 top-10.
3. The Wilson 95% interval for the ResNet50-caffe2 top-10 rate includes 13%. With 100 images, 13 differing images give an interval of about 7.8% to 21%.
4. ShuffleNetV1 top-10 differs on at most 5 of 100 images (reported 1%).

If item 3 fails because the rate is near 0, the likely cause is a version change in onnxoptimizer or onnxruntime, and that is recorded as a discrepancy, not tuned away.

## Verdict

Outside tolerance (actual local execution, 2026-12-06, 38.5 s; receipt results/receipts/baseline-dev.json.gz, outputs results/baseline-dev/).

- ResNet50-caffe2: 0 of 100 images differ at top-1, top-5 and top-10, under ONNX Runtime ENABLE_ALL and under DISABLE_ALL. Wilson 95% upper bound 3.7%, which excludes the reported 13% (item 3 fails). If the true rate were 13%, the chance of 0 in 100 is 0.87^100, about 9e-7.
- ShuffleNetV1: 0 of 100 at every K (items 1 and 4 hold; reported 1% is not resolvable at 100).
- Item 2 fails: neither model differs, so the ordering is not shown.
- Optimizer effect seen: IR version 3 raised to 4 for both models; node count unchanged (176 and 203). ResNet50-caffe2 graph inputs fell from 270 to 269; ShuffleNetV1 stayed at 282. Weights stay listed as graph inputs, so ONNX Runtime warns that it will not constant-fold them in either arm.

Discrepancy decision: the paper's Table 3 top-10 rate for ResNet50-caffe2 does not reproduce with the repository's pinned versions on macOS arm64, single thread. Settings that differ from the paper and could explain it: x86 CPUs (Intel i5 and i7), ONNX Runtime 1.21.1, default multi-threading, ILSVRC2017 inputs, per-model preprocessing. This is recorded, not tuned away; the extension design was changed in response (see IDEAS.md and PROTOCOL.md).
