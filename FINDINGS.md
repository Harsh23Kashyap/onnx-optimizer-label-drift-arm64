# Findings

Paper: DiTOX (Louloudakis and Rajan, arXiv 2505.01892 v5), Table 3, default onnxoptimizer passes. All results below are actual local execution on macOS arm64 CPU with onnx 1.17.0, onnxoptimizer 0.3.13 and onnxruntime 1.20.1, on Imagenette2-320 validation images rather than ILSVRC2017.

## Primary result

ResNet50-caffe2 (opset 9), original against optimized at the default ONNX Runtime thread count: the top-10 label list differs on 0 of 120 cohort images, Wilson 95% interval 0% to 3.10%. The paper reports 13% of 5500 images. The registered target for "reproduced" was an interval that includes 13%; it does not. The upper bound is below the precision floor of 3.25% (a quarter of 13%), so under the sealed decision rule the verdict is "reported rate excluded on this platform". We read this as a difference in setup. The paper ran on x86 CPUs with onnxruntime 1.21.1, ILSVRC2017 inputs and per-model preprocessing, and none of those were tested here.

## Control beside it

Two runs of the original model in separate sessions at the same default threading: 0 of 120 images differ at top-10. The single-thread comparison of original against optimized, which removes threading: also 0 of 120. Top-1 and top-5 lists differ on 0 of 120 images in all three comparisons.

## Secondary results

- ShuffleNetV1 (opset 9): 0 of 120 at top-1, top-5 and top-10 in all three comparisons. The paper reports 1% at top-10, which is below our 3.10% upper bound, so this model is inconclusive.
- The optimizer ran without error on both models. It raised the IR version from 3 to 4 on both and left node counts unchanged (176 for ResNet50-caffe2, 203 for ShuffleNetV1). ResNet50-caffe2 graph inputs fell from 270 to 269; ShuffleNetV1 stayed at 282.
- The largest shift in a shared top-10 score of any session against the single-thread original was 2.92e-06 for ResNet50-caffe2 and 3.16e-06 for ShuffleNetV1, far too small to reorder labels on these images.

## What failed

- The baseline on 100 development images missed its tolerance: 0 of 100 ResNet50-caffe2 top-10 differences, Wilson upper bound 3.7%, against the reported 13%. The ordering between the two models could not be shown because neither model differed.
- A power check that removed the weights from the graph inputs also gave 0 of 100 differences, with a largest score change of 0.0.
- The first extension design, which tried to attribute differences to runtime settings, could not resolve its endpoint once the baseline showed no differences. It was replaced before the seal by the threading test above.

## Checks on the result

- A separately implemented validator recomputed the cohort, every count, every interval and the verdict from the saved rows, and rejected 6 of 6 planted corruptions.
- A clean rerun in the same locked environment matched the sealed run on 53 of 53 compared fields, and both per-image row files were byte-identical.

## Limits

- One machine type (Apple arm64), one onnxruntime version, two of the paper's classifiers.
- Imagenette is a 10-class subset of ImageNet. Images near a class boundary in the full 1000-class set may be rarer here, which could hide differences that ILSVRC2017 would show.
- Our preprocessing is the same for both models and does not copy DiTOX's per-model preprocessing. Both arms of every comparison got the identical tensor, so this changes the inputs, not the comparison.
- 120 images cannot resolve rates near 1%.

## Unrun

- The same comparison on an x86 CPU with onnxruntime 1.21.1, the setup the paper names.
- ILSVRC2017 validation inputs and per-model preprocessing.
- The paper's other 11 Table 3 classifiers and its detection models.
