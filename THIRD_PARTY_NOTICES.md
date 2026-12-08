# Third-party notices

## Unslop (design review checklist)
The site's design review used the Unslop skill and its signs list by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), commit 620163e, licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). No Unslop text or code is copied into the site; the review in website/UNSLOP_REVIEW.md follows its checklist.

## DiTOX code
https://github.com/luludak/DiTOX at commit 55d68868a08f292cc1c26e8f42605841d8d9c2ca, Apache License 2.0. Read for the pass list and comparator; our implementation in src/ is separate.

## ONNX Optimizer and ONNX Model Hub
https://github.com/onnx/optimizer and https://github.com/onnx/models, Apache License 2.0.

## Build tools
Vite and TypeScript (MIT and Apache License 2.0), installed from npm as development dependencies of website/.

## Python packages
onnx 1.17.0 and onnxoptimizer 0.3.13 (Apache License 2.0), onnxruntime 1.20.1 (MIT), numpy 1.26.4 (BSD 3-Clause), pytest 8.3.4 (MIT), installed from PyPI through environment/uv.lock and not copied into this folder.

## Imagenette
Imagenette2-320 by fast.ai (https://github.com/fastai/imagenette), a subset of ImageNet. Used as inputs from the shared cache; no images are included here. Its license was not checked in this package.
