"""Baseline on the development slice only: original vs default-optimized, both under ORT ENABLE_ALL."""
import json
import os
import sys

from common import D, IMAGES, MODELS, PKG, run_model, split

out_dir = os.path.join(PKG, "results", sys.argv[1] if len(sys.argv) > 1 else "baseline-dev")
os.makedirs(out_dir, exist_ok=False)
dev, _ = split(D.list_images(IMAGES))
variants = [("orig_all", "orig", "all"), ("opt_all", "opt", "all"), ("orig_none", "orig", "none"), ("opt_none", "opt", "none")]
summary = {"slice": "development", "n_images": len(dev), "models": {}}
for name in MODELS:
    info, rows = run_model(name, dev, out_dir, variants, os.path.join(out_dir, "progress.jsonl"))
    D.write_jsonl_new(os.path.join(out_dir, f"{name}.rows.jsonl"), rows)
    if rows:
        info["opt_vs_orig_ort_all"] = D.disagreement(rows, "orig_all", "opt_all")
        info["opt_vs_orig_ort_none"] = D.disagreement(rows, "orig_none", "opt_none")
        info["orig_all_vs_orig_none"] = D.disagreement(rows, "orig_all", "orig_none")
    summary["models"][name] = info
with open(os.path.join(out_dir, "summary.json"), "x") as f:
    json.dump(summary, f, indent=1)
print(json.dumps(summary, indent=1))
