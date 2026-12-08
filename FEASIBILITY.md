# Feasibility

Checked 2026-12-06 on macOS arm64, CPU.

- Tool versions installed: CPython 3.11.15, onnx 1.17.0, onnxruntime 1.20.1, onnxoptimizer 0.3.13, numpy 1.26.4, pillow 11.1.0, pytest 8.3.4 (uv 0.11.31; lockfile environment/uv.lock).
- Install commands used: `uv lock -p 3.11` and `uv sync -p 3.11` in environment/, with the shared uv cache. A first attempt on Python 3.12 failed: no 0.3.13 wheel for 3.12, and the source download timed out. A second attempt stalled downloading scipy (23.7 MiB); scipy was removed and Kendall tau reimplemented.
- Inputs pinned: two ONNX Model Hub models with sha256 (environment/README.md); Imagenette2-320 validation, 3925 images, already in the shared cache.
- Preflight: 8 of 8 unit tests pass (tests/test_ditox_lite.py), including a tiny ONNX model optimized and run at both runtime levels, the seal refusal and the no-overwrite rule.
- Cost seen: the development baseline (2 models, 100 images, 4 sessions each) took 38.5 s; the power check took 19.3 s. The registered run (2 models, 120 images, 5 sessions each) should take under 2 minutes (estimate, unrun).
- Disk: models 108 MB in the shared cache; package environment under 300 MB.
- Not feasible here: the paper's ILSVRC2017 inputs (account required), x86 Intel CPUs, and the 0.02% rows of Table 3.
