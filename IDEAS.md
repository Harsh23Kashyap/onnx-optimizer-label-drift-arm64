# Ideas

## Candidates

1. Runtime attribution: rerun the original against optimized comparison with ONNX Runtime graph optimizations disabled for both models, and compare the original model against itself at the two runtime levels. Separates optimizer-caused from runtime-caused differences. Cost: four sessions per model, CPU minutes.
2. Score margin filter: report the share of top-10 differences where the swapped classes' scores differ by more than a tolerance (for example 1e-4 relative), to separate rounding-level swaps from real changes. Cost: arithmetic on saved scores.
3. Version drift: repeat the default comparison with onnxoptimizer 0.4.2 and the current onnxruntime to see whether the format upgrade difference still exists. Cost: a second environment.
4. Pass ordering: apply the fuse and eliminate passes in two or three alternative orders and count crashes and differences, the gap named in the paper's Section 9. Cost: larger, many model variants.
5. Batch size: compare outputs at batch 1 against batch 8 for the same images, since kernel choice in ONNX Runtime can depend on batch shape. Cost: needs models with a dynamic batch axis; the opset 9 hub models have a fixed batch of 1, so this is weak here.

## Novelty check

Not searched (quick depth). Closest paper already met in the reading: DiTOX itself (arXiv 2505.01892 v5), whose per-pass localization (Sections 3.2 and 3.5) isolates individual optimizer passes while keeping the ONNX Runtime configuration fixed and unreported. Whether later work varies the runtime optimization level for this attribution is unknown.

## Chosen hypothesis

Design change before the seal (2026-12-06). The first choice was candidate 1, runtime attribution. The development slice showed it cannot resolve its endpoint here: 0 of 100 ResNet50-caffe2 images differ with ONNX Runtime optimizations on or off, and a one-off check that moved all 269 weights out of the graph inputs (unlocking constant folding) still gave 0 of 100 differences and a largest top-10 score change of 0.0 (results/power-check-dev/). With no differences in either arm, the ratio test has nothing to divide. The registered hypothesis replaces it with candidate 6 below.

6. Thread count: the paper ran with ONNX Runtime's default threading on Intel CPUs; this baseline used one thread. Multi-threaded reductions can change summation order and so the last bits of a score.

Registered hypothesis: with ONNX Runtime's default thread pool, the original and default-optimized ResNet50-caffe2 differ in top-10 lists on some inputs, and the share exceeds the share seen between two runs of the original model alone. Mechanism check: the optimizer changes the IR version (3 to 4) and graph inputs, which changes how ONNX Runtime partitions and schedules the graph.

Outcomes that can be told apart, on the same 120 images:

- Optimizer-caused: at least 5 of 120 differ between original and optimized, and the original-versus-rerun count is at most a quarter of that.
- Run-to-run variation: at least 5 differ, but the rerun count is above a quarter of it.
- Reported rate excluded on this platform: fewer than 5 differ and the Wilson 95% upper bound is below 3.25% (a quarter of the reported 13%).

### Superseded candidate 1 hypothesis (not registered, kept for the record)

Hypothesis: for ResNet50-caffe2 opset 9, the top-10 differences between the original and the default-optimized model come from ONNX Runtime graph optimizations that apply to the optimized model only, because the optimizer's format upgrade removes the weights from the graph inputs. Mechanism check: the optimized model has fewer graph inputs than the original (weights no longer listed as inputs).

Outcomes that can be told apart, on the same images:

- Runtime route supported: top-10 difference rate with runtime optimizations disabled for both arms (D_none) is at most one quarter of the rate with them enabled (D_all), and the original model compared against itself at the two runtime levels differs on few images (below D_all / 4) because the runtime cannot fold its input-listed weights.
- Optimizer route supported: D_none is at least three quarters of D_all.
- In between, or both rates below 5 differing images: inconclusive.
