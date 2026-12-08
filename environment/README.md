# Environment

Python 3.11 (uv), CPU only. From the package root on a fresh machine:

```
cd environment
uv sync -p 3.11 --frozen
.venv/bin/python -m pytest -q ../tests
```

Pins are in `pyproject.toml` and `uv.lock`: onnx 1.17.0, onnxruntime 1.20.1, onnxoptimizer 0.3.13 and numpy 1.26.4 match the DiTOX repository's requirements.txt; pytest 8.3.4 is for tests only. onnxoptimizer 0.3.13 ships macOS wheels for CPython 3.8 to 3.11 only (PyPI file list checked 2026-12-06), so Python 3.12 would build from source; that is why the environment uses 3.11. scipy was dropped: Kendall tau on distinct labels is computed directly in `src/ditox_lite.py`.

Inputs, stored outside the package in the shared cache (`../../cache/` from the package root):

| File | Source | sha256 |
|---|---|---|
| models/onnx-model-hub/resnet50-caffe2-v1-9.onnx (102489425 bytes) | https://media.githubusercontent.com/media/onnx/models/main/validated/vision/classification/resnet/model/resnet50-caffe2-v1-9.onnx | 822daa93e11ecd505f282eb16e02d7fa6d7a88a4db0c9f832320798e508ba0dd |
| models/onnx-model-hub/shufflenet-9.onnx (5723770 bytes) | https://media.githubusercontent.com/media/onnx/models/main/validated/vision/classification/shufflenet/model/shufflenet-9.onnx | 3642c54024f09d35236f325df9822e772596c394cd90fd8e98ca1d2eba309e6f |
| datasets/imagenette2-320/imagenette2-320/val (3925 JPEGs) | https://s3.amazonaws.com/fast-ai-imageclas/imagenette2-320.tgz | archive not re-hashed here |

The runners check both model hashes before use.
