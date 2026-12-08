# Claims

Every sentence and number intended for the site or the email, with its evidence label and pointers. Paper numbers (13%, 1%, 5500) come from DiTOX Table 3, arXiv 2505.01892 v5.

## C1 (fresh reproduced)

With the default ONNX Runtime thread count, the default onnxoptimizer passes changed the ResNet50-caffe2 top-10 label list on 0 of 120 images (Wilson 95% interval 0% to 3.10%); the paper reports 13% of 5500 images.

Evidence: results/extension-run-1/summary.json#/models/resnet50-caffe2-v1-9/opt_vs_orig_threads_default/top10/differ; results/extension-run-1/summary.json#/models/resnet50-caffe2-v1-9/opt_vs_orig_threads_default/top10/wilson95/1; results/extension-validation.json#/recomputed/resnet50-caffe2-v1-9/opt_vs_orig_threads_default/top10; results/rerun.json#/matched; BASELINE_FIDELITY.md

Display values: 0, 120, 95, 0%, 3.10%, 13%, 5500, 10, 50

## C2 (fresh reproduced)

The upper bound of 3.10% is below the registered precision floor of 3.25%, so the sealed decision rule gives the verdict: reported rate excluded on this platform.

Evidence: results/extension-run-1/summary.json#/models/resnet50-caffe2-v1-9/verdict; PROTOCOL.md; results/freeze.json

Display values: 3.10%, 3.25%

## C3 (fresh reproduced)

The control, two runs of the original model at the same default threading, differed on 0 of 120 images; the single-thread comparison of original against optimized also gave 0 of 120.

Evidence: results/extension-run-1/summary.json#/models/resnet50-caffe2-v1-9/orig_rerun_threads_default/top10/differ; results/extension-run-1/summary.json#/models/resnet50-caffe2-v1-9/opt_vs_orig_threads_1/top10/differ

Display values: 0, 120

## C4 (fresh reproduced)

Top-1 and top-5 label lists differed on 0 of 120 images in all three comparisons for both models.

Evidence: results/extension-run-1/summary.json#/models/resnet50-caffe2-v1-9/opt_vs_orig_threads_default/top1/differ; results/extension-run-1/summary.json#/models/resnet50-caffe2-v1-9/opt_vs_orig_threads_default/top5/differ; results/extension-run-1/summary.json#/models/shufflenet-9/opt_vs_orig_threads_default/top5/differ

Display values: 1, 5, 0, 120

## C5 (fresh reproduced)

ShuffleNetV1 differed on 0 of 120 images at top-10; the paper reports 1%, below the 3.10% upper bound, so this model is inconclusive.

Evidence: results/extension-run-1/summary.json#/models/shufflenet-9/opt_vs_orig_threads_default/top10/differ; results/extension-run-1/summary.json#/models/shufflenet-9/verdict

Display values: 0, 120, 1%, 3.10%, 10

## C6 (fresh reproduced)

The optimizer ran without error, raised the IR version from 3 to 4 on both models, left node counts at 176 and 203, and cut ResNet50-caffe2 graph inputs from 270 to 269 while ShuffleNetV1 stayed at 282.

Evidence: results/extension-run-1/summary.json#/models/resnet50-caffe2-v1-9/ir_out; results/extension-run-1/summary.json#/models/resnet50-caffe2-v1-9/nodes_out; results/extension-run-1/summary.json#/models/resnet50-caffe2-v1-9/graph_inputs_out; results/extension-run-1/summary.json#/models/shufflenet-9/nodes_out; results/extension-run-1/summary.json#/models/shufflenet-9/graph_inputs_out

Display values: 3, 4, 176, 203, 270, 269, 282

## C7 (separately implemented local validation)

The largest shift in a shared top-10 score of any session against the single-thread original was 2.92e-06 for ResNet50-caffe2 and 3.16e-06 for ShuffleNetV1.

Evidence: results/extension-validation.json#/recomputed/resnet50-caffe2-v1-9/max_score_drift_vs_orig_t1; results/extension-validation.json#/recomputed/shufflenet-9/max_score_drift_vs_orig_t1

Display values: 2.92e-06, 3.16e-06, 10

## C8 (actual local execution)

On 100 development images the single-thread baseline also found 0 ResNet50-caffe2 top-10 differences (Wilson upper bound 3.7%), outside the stated tolerance.

Evidence: results/baseline-dev/summary.json#/models/resnet50-caffe2-v1-9/opt_vs_orig_ort_all/top10/differ; BASELINE_FIDELITY.md

Display values: 100, 0, 3.7%, 10

## C9 (separately implemented local validation)

A separately implemented validator recomputed every count and the verdict and rejected 6 of 6 planted corruptions.

Evidence: results/extension-validation.json#/passed; results/extension-validation.json#/corruption_tests

Display values: 6

## C10 (clean rerun)

A clean rerun matched the sealed run on 53 of 53 compared fields, with byte-identical per-image rows.

Evidence: results/rerun.json#/matched; results/rerun.json#/compared

Display values: 53

## C11 (unrun)

Not run: an x86 CPU with onnxruntime 1.21.1, ILSVRC2017 inputs with per-model preprocessing, and the paper's other 11 Table 3 classifiers.

Evidence: PROTOCOL.md

Display values: 86, 1.21.1, 2017, 11, 3
