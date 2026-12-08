# Gap

## Demonstrated

DiTOX (Louloudakis and Rajan, CC 2026, arXiv 2505.01892 v5) runs 130 ONNX Model Hub models through the ONNX Optimizer and compares original and optimized outputs under ONNX Runtime on CPU. It reports 15 bugs (14 new) across 9 of 47 passes, crashes or broken models for 12 of 130 models under the default fuse and eliminate passes, and output differences for 28 of 93 classifiers (30.1%). For classifiers on 5500 ILSVRC2017 validation images, top-1 never changed, top-5 changed for up to 2% and top-10 for up to 13% of inputs (Table 3). Eleven of the 13 classifier rows in Table 3 are attributed to the implicit model format upgrade on opsets 7 to 9; the other two to fuse_bn_into_conv.

## Reproducible here

The default fuse and eliminate comparison on two opset 9 classifiers from Table 3, ResNet50-caffe2 (top-10 13%) and ShuffleNetV1 (top-10 1%), on CPU with the repository's pinned onnx, onnxoptimizer and onnxruntime versions. Images come from Imagenette2-320 instead of ILSVRC2017; the test is label free, so only the input distribution changes. The 0.02% rows (about 1 image in 5500) cannot be resolved at a few hundred images and are out of scope.

## Weakness

The paper attributes the opset 7 to 9 differences to the format upgrade but does not separate two routes by which an upgrade could change outputs: (a) onnxoptimizer's rewritten graph computes different floating point values, or (b) the upgraded graph no longer lists weights as graph inputs, which lets ONNX Runtime's own graph optimizations (constant folding, Conv and BatchNorm fusion) run on the optimized model but not on the original. Under (b) the difference is produced by the runtime, and the reported share depends on the runtime's optimization level, which the paper does not report. The comparison also counts any reordering within the top-10 as a difference, including swaps between classes whose scores differ by rounding error.

## Prior work

DiTOX itself studies each pass alone and the default bundle (Sections 3.2, 3.5) but not the runtime optimization level. The paper's Section 9 lists pass ordering and other optimizers (TVM, OpenVINO) as open. No novelty search was run at quick depth; the closest work met in the reading is DiTOX's own per-pass localization, which isolates passes but holds the runtime configuration fixed.

## Outcomes

- Useful: with ONNX Runtime graph optimizations disabled for both arms, the top-10 difference rate on ResNet50-caffe2 falls to near zero while it stays near the paper's value with them enabled. That would place the cause in the runtime, not the optimizer.
- Useful in the other direction: the difference persists at the same rate with runtime optimizations disabled, which places it in onnxoptimizer's graph rewrite.
- Tie or inconclusive: both rates are low (fewer than 5 differing images per arm on the cohort), so the cohort cannot tell the routes apart.
- Failure: the baseline does not show the paper's ordering (ResNet50-caffe2 top-10 above ShuffleNetV1) with current pinned versions, in which case the extension has nothing to explain.
- Update after the development slice: both arms of the runtime attribution showed 0 of 100 differences, so the registered test moved to thread count (IDEAS.md, PROTOCOL.md). The same useful, tie and failure logic applies to it.
