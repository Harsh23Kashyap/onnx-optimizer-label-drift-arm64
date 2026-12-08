"""Discriminating-power check on the development slice: does unlocking ORT folding change top-K lists?"""
import json
import os

from common import D, IMAGES, MODELS, PKG, split

out_dir = os.path.join(PKG, "results", "power-check-dev")
os.makedirs(out_dir, exist_ok=False)
dev, _ = split(D.list_images(IMAGES))
summary = {"slice": "development", "n_images": len(dev), "models": {}}
for name, path in MODELS.items():
    stripped = os.path.join(out_dir, f"{name}.stripped.onnx")
    removed = D.strip_initializer_inputs(path, stripped)
    s_orig, s_strip = D.session(path, "all"), D.session(stripped, "all")
    rows = []
    for rel in dev:
        x = D.preprocess(os.path.join(IMAGES, rel))
        a, sa = D.top10(s_orig, x)
        b, sb = D.top10(s_strip, x)
        rows.append({"image": rel, "orig_all": a, "strip_all": b, "orig_all_scores": sa, "strip_all_scores": sb})
    D.write_jsonl_new(os.path.join(out_dir, f"{name}.rows.jsonl"), rows)
    res = D.disagreement(rows, "orig_all", "strip_all")
    res["initializers_removed_from_inputs"] = removed
    res["max_abs_top10_score_diff"] = max(max(abs(p - q) for p, q in zip(r["orig_all_scores"], r["strip_all_scores"])) for r in rows)
    summary["models"][name] = res
    os.remove(stripped)
with open(os.path.join(out_dir, "summary.json"), "x") as f:
    json.dump(summary, f, indent=1)
print(json.dumps(summary, indent=1))
