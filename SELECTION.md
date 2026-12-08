# Paper selection

Quick depth (speed first): two candidates shortlisted from the official publication list and arXiv; the first passed the feasibility gate, so no further papers were surveyed.

## Candidate 1: DiTOX: Fault Detection and Localization in the ONNX Optimizer

- Venue and year: ACM SIGPLAN International Conference on Compiler Construction (CC 2026), February 2026
- Authors: Nikolaos Louloudakis, Ajitha Rajan (last author). Both listed with the University of Edinburgh; the paper is on her official publication list.
- Open access: https://arxiv.org/abs/2505.01892 (v5, 14 pages); DOI 10.1145/3771775.3786265
- Code: https://github.com/luludak/DiTOX (commit 55d68868a08f292cc1c26e8f42605841d8d9c2ca), LICENSE file read: Apache License 2.0
- Tool under test: onnxoptimizer (pip), https://github.com/onnx/optimizer, Apache License 2.0
- Models: ONNX Model Hub (https://github.com/onnx/models), repository LICENSE Apache License 2.0; small classifiers are a few MB, ResNet50-caffe2 opset 9 is about 102 MB (goes in the shared cache)
- Data: the paper uses the ILSVRC2017 validation set (5500 images), which needs an ImageNet account. Differential testing compares original against optimized outputs and needs no labels, so a public, openly licensed image set can stand in. The substitute has not been picked yet; this is a setting difference to record in BASELINE_FIDELITY.md.
- Feasibility gate:
  - Authorship: pass (Rajan is a co-author, Edinburgh affiliation)
  - Access: pass (arXiv PDF and LaTeX source downloaded)
  - Artifact: pass (Apache 2.0 Python code; pip packages onnx, onnxruntime, onnxoptimizer; no compile from source)
  - Data: pass with substitution (public images instead of ILSVRC2017)
  - Compute fit: pass (CPU inference of small ONNX classifiers; the authors ran on Intel i5 and i7 laptops)
  - Scale: pass for the larger effects. Table 3 reports ResNet50-caffe2 top-5 and top-10 label differences of 2% and 13%, and ShuffleNetV1 0.7% and 1%; these should show on a few hundred images. The 0.02% rows (about 1 image in 5500) will not show at that scale, and the plan must say so.
  - Estimate (conservative, unrun): about 5 models by 300 images, original plus default fuse/eliminate optimized, under 15 minutes on CPU per run, so under 30 minutes with the clean rerun.
- Substance scores: scientific value 22/30, centrality 22/25 (her current testing line: differential testing of AI compilers), headroom 15/20, scale invariance 10/15, application and fit 8/10. Total 77/100.

## Candidate 2: A Selective Quantization Tuner for ONNX Models (SeQTO)

- Venue and year: ICSE 2026 NIER track, April 2026
- Authors: Nikolaos Louloudakis, Ajitha Rajan (last author), University of Edinburgh
- Open access: https://arxiv.org/abs/2507.12196 (v2, 5 pages)
- Code and license: not checked, because candidate 1 passed first
- Feasibility gate: not run beyond the abstract. The abstract reports deployment across CPU and GPU devices and accuracy and size trade-offs on 4 models; the GPU half would not reproduce on this laptop.
- Substance scores (from the abstract only): scientific value 15/30, centrality 18/25, headroom 12/20, scale invariance 9/15, application and fit 6/10. Total 60/100.

## Chosen paper

Chosen paper: DiTOX (candidate 1). It passed every gate item with pip-installable Apache 2.0 code, public models, label-free differential testing that accepts public images, and a CPU-only primary experiment. It also outscored candidate 2 on centrality and on how much of the result can run here. Reproduction target: the default fuse/eliminate differential test on a small set of ONNX Model Hub classifiers (Table 3 rows with the larger effects, such as ResNet50-caffe2 and ShuffleNetV1), reporting top-1, top-5 and top-10 label disagreement rates with the image count as denominator.
