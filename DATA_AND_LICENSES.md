# Data and licenses

| Item | Source | License | In this folder |
|---|---|---|---|
| Our code (src, scripts, tests, validate, website) | this package | MIT (LICENSE) | yes |
| ResNet50-caffe2 opset 9, ShuffleNet opset 9 | ONNX Model Hub, https://github.com/onnx/models | Apache License 2.0 (repository LICENSE) | no, shared cache; sha256 in environment/README.md |
| Imagenette2-320 validation images (3925 JPEGs) | https://s3.amazonaws.com/fast-ai-imageclas/imagenette2-320.tgz (fast.ai) | not checked in this package; the images are a subset of ImageNet, whose terms apply | no, shared cache; not redistributed |
| DiTOX paper | https://arxiv.org/abs/2505.01892 v5 | arXiv listing | no |
| DiTOX code | https://github.com/luludak/DiTOX at 55d68868a08f292cc1c26e8f42605841d8d9c2ca | Apache License 2.0 | no; read only, not copied |
| onnx 1.17.0, onnxruntime 1.20.1, onnxoptimizer 0.3.13, numpy 1.26.4, pytest 8.3.4 | PyPI | Apache 2.0 (onnx, onnxoptimizer), MIT (onnxruntime), BSD (numpy), MIT (pytest) | lock file only |

results/ holds per-image rows with Imagenette file names, top-10 labels and scores, but no image pixels.
