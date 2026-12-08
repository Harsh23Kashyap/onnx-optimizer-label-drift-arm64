import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(ROOT, "toolkit"))

import ditox_lite as D  # noqa: E402

CACHE = os.path.join(ROOT, "cache")
IMAGES = os.path.join(CACHE, "datasets", "imagenette2-320", "imagenette2-320", "val")
MODELS = {
    "resnet50-caffe2-v1-9": os.path.join(CACHE, "models", "onnx-model-hub", "resnet50-caffe2-v1-9.onnx"),
    "shufflenet-9": os.path.join(CACHE, "models", "onnx-model-hub", "shufflenet-9.onnx"),
}
MODEL_SHA256 = {
    "resnet50-caffe2-v1-9": "822daa93e11ecd505f282eb16e02d7fa6d7a88a4db0c9f832320798e508ba0dd",
    "shufflenet-9": "3642c54024f09d35236f325df9822e772596c394cd90fd8e98ca1d2eba309e6f",
}
DEV_SLICE = 100


def split(paths):
    """Development slice: every 39th image from index 0 (100 images). Evaluation cohort: all other images."""
    dev = [p for i, p in enumerate(paths) if i % 39 == 0][:DEV_SLICE]
    dev_set = set(dev)
    return dev, [p for p in paths if p not in dev_set]


def run_model(name, image_ids, out_dir, variants, progress):
    """variants: (label, which_model, ort_level[, threads]). Returns rows with one top-10 list per variant."""
    model = MODELS[name]
    if D.sha256(model) != MODEL_SHA256[name]:
        raise SystemExit(f"model sha256 mismatch: {name}")
    opt_path = os.path.join(out_dir, f"{name}.opt.onnx")
    info = {"model": name}
    try:
        info.update(D.optimize_default(model, opt_path))
        info["optimizer_status"] = "ok"
    except Exception as exc:  # a crash is a DiTOX finding, kept, not hidden
        info.update(optimizer_status="crash", error=repr(exc)[:2000])
        return info, []
    paths = {"orig": model, "opt": opt_path}
    sessions = {v[0]: D.session(paths[v[1]], v[2], *v[3:]) for v in variants}
    rows = []
    t0 = time.time()
    for i, rel in enumerate(image_ids):
        x = D.preprocess(os.path.join(IMAGES, rel))
        row = {"image": rel}
        for lab, sess in sessions.items():
            row[lab], row[lab + "_scores"] = D.top10(sess, x)
        rows.append(row)
        if i % 25 == 0:
            with open(progress, "a") as f:
                f.write(json.dumps({"model": name, "done": i + 1, "of": len(image_ids), "s": round(time.time() - t0, 1)}) + "\n")
    info["seconds"] = round(time.time() - t0, 1)
    os.remove(opt_path)
    return info, rows
