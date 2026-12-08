"""Differential test of onnxoptimizer's default fuse and eliminate passes on ONNX classifiers.

Reimplements the comparison described in DiTOX (arXiv 2505.01892, Section 5.4): run the
original and the optimized model on the same input and compare top-K label lists.
"""
import hashlib
import json
import os

import numpy as np
import onnx
import onnxoptimizer
import onnxruntime as ort
from PIL import Image

MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)
KS = (1, 5, 10)
ORT_LEVELS = {"all": ort.GraphOptimizationLevel.ORT_ENABLE_ALL, "none": ort.GraphOptimizationLevel.ORT_DISABLE_ALL}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def list_images(root):
    """Every JPEG under root, sorted by relative path so the order is the same on every machine."""
    out = []
    for d, _, files in os.walk(root):
        out += [os.path.relpath(os.path.join(d, f), root) for f in files if f.lower().endswith((".jpeg", ".jpg"))]
    return sorted(out)


def preprocess(path):
    img = Image.open(path).convert("RGB")
    w, h = img.size
    s = 256 / min(w, h)
    img = img.resize((max(224, round(w * s)), max(224, round(h * s))), Image.BILINEAR)
    w, h = img.size
    left, top = (w - 224) // 2, (h - 224) // 2
    arr = np.asarray(img.crop((left, top, left + 224, top + 224)), dtype=np.float32) / 255.0
    arr = (arr - MEAN) / STD
    return np.ascontiguousarray(arr.transpose(2, 0, 1)[None])


def optimize_default(model_path, out_path):
    """Default onnxoptimizer passes (fuse and eliminate), as `python -m onnxoptimizer in out` applies."""
    model = onnx.load(model_path)
    opt = onnxoptimizer.optimize(model)
    onnx.checker.check_model(opt)
    onnx.save(opt, out_path)
    return {"ir_in": model.ir_version, "ir_out": opt.ir_version,
            "nodes_in": len(model.graph.node), "nodes_out": len(opt.graph.node),
            "graph_inputs_in": len(model.graph.input), "graph_inputs_out": len(opt.graph.input)}


def session(model_path, level, threads=1):
    """threads=0 lets ONNX Runtime pick its default thread pool size."""
    so = ort.SessionOptions()
    so.graph_optimization_level = ORT_LEVELS[level]
    so.intra_op_num_threads = threads
    so.inter_op_num_threads = 1
    return ort.InferenceSession(model_path, sess_options=so, providers=["CPUExecutionProvider"])


def top10(sess, x):
    name = sess.get_inputs()[0].name
    out = np.asarray(sess.run(None, {name: x})[0]).reshape(-1)
    order = np.argsort(-out, kind="stable")[:10]
    return [int(i) for i in order], [float(out[i]) for i in order]


def differs(a, b, k):
    """An input counts as different when the top-k label lists are not identical (Kendall tau below 1 in DiTOX)."""
    return a[:k] != b[:k]


def kendall_tau(a, b, k):
    if k == 1:
        return 1.0 if a[0] == b[0] else 0.0
    # Label ids within a top-k list are distinct, so tau-b reduces to (concordant - discordant) / pairs,
    # matching scipy.stats.kendalltau as DiTOX calls it.
    x, y = a[:k], b[:k]
    s = 0
    for i in range(k):
        for j in range(i + 1, k):
            s += int(np.sign(x[i] - x[j]) * np.sign(y[i] - y[j]))
    return s / (k * (k - 1) / 2)


def disagreement(rows, ka, kb):
    """Per-K counts of inputs whose top-K lists differ between two recorded variants."""
    n = len(rows)
    res = {"n": n}
    for k in KS:
        d = sum(differs(r[ka], r[kb], k) for r in rows)
        t = sum(kendall_tau(r[ka], r[kb], k) < 1 for r in rows)
        res[f"top{k}"] = {"differ": d, "tau_below_1": t, "rate": d / n if n else None}
    return res


def wilson(x, n, z=1.96):
    if n == 0:
        return (None, None)
    p = x / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (float(max(0.0, c - h)), float(min(1.0, c + h)))


def write_jsonl_new(path, rows):
    with open(path, "x") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


def strip_initializer_inputs(model_path, out_path):
    """Drop initializers from the graph input list (the IR 4 form), so ONNX Runtime may fold and fuse them."""
    model = onnx.load(model_path)
    inits = {i.name for i in model.graph.initializer}
    keep = [i for i in model.graph.input if i.name not in inits]
    removed = len(model.graph.input) - len(keep)
    del model.graph.input[:]
    model.graph.input.extend(keep)
    if model.ir_version < 4:
        model.ir_version = 4
    onnx.checker.check_model(model)
    onnx.save(model, out_path)
    return removed
