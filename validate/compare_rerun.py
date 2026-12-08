"""Compare the clean rerun with the sealed run under PROTOCOL.md "Rerun tolerance".

Single-thread comparisons: identical counts. Default-thread comparisons: counts within 2 images
per comparison and the same verdict. Optimizer graph counts must match exactly.
Writes results/rerun.json (refuses to overwrite).
"""
import json
import os

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A, B = "extension-run-1", "extension-rerun-1"
EXACT_KEYS = ("opt_vs_orig_threads_1",)
TOL_KEYS = ("opt_vs_orig_threads_default", "orig_rerun_threads_default")
GRAPH = ("optimizer_status", "ir_in", "ir_out", "nodes_in", "nodes_out", "graph_inputs_in", "graph_inputs_out")
COMMAND = ("cd ../../toolkit && python3 -m prt heavy -- python3 -c "
           "<run_with_receipt wrapper> running: env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=/tmp/study254-nopyc "
           "PYTHONNOUSERSITE=1 ./environment/.venv/bin/python -B "
           "./scripts/run_extension.py extension-rerun-1")


def load(run):
    with open(os.path.join(PKG, "results", run, "summary.json")) as f:
        return json.load(f)


def main():
    a, b = load(A), load(B)
    compared, diffs, identical_rows = [], [], {}
    for m in a["models"]:
        ia, ib = a["models"][m], b["models"][m]
        for g in GRAPH:
            path = f"models.{m}.{g}"
            compared.append(path)
            if ia.get(g) != ib.get(g):
                diffs.append({"field": path, "sealed": ia.get(g), "rerun": ib.get(g)})
        for key in EXACT_KEYS + TOL_KEYS:
            for k in (1, 5, 10):
                for fld in ("differ", "tau_below_1"):
                    path = f"models.{m}.{key}.top{k}.{fld}"
                    compared.append(path)
                    x, y = ia[key][f"top{k}"][fld], ib[key][f"top{k}"][fld]
                    lim = 0 if key in EXACT_KEYS else 2
                    if abs(x - y) > lim:
                        diffs.append({"field": path, "sealed": x, "rerun": y, "allowed": lim})
        compared.append(f"models.{m}.verdict")
        if ia.get("verdict") != ib.get("verdict"):
            diffs.append({"field": f"models.{m}.verdict", "sealed": ia.get("verdict"), "rerun": ib.get("verdict")})
        with open(os.path.join(PKG, "results", A, f"{m}.rows.jsonl")) as f:
            ra = f.read()
        with open(os.path.join(PKG, "results", B, f"{m}.rows.jsonl")) as f:
            rb = f.read()
        identical_rows[m] = ra == rb
    compared.append("n_images")
    if a["n_images"] != b["n_images"]:
        diffs.append({"field": "n_images", "sealed": a["n_images"], "rerun": b["n_images"]})
    rec = {
        "label": "clean rerun",
        "environment": "same locked uv environment (environment/.venv from uv.lock, no rebuild); python -B, PYTHONDONTWRITEBYTECODE=1, "
                       "PYTHONPYCACHEPREFIX to an empty temp dir, PYTHONNOUSERSITE=1; new output directory results/extension-rerun-1",
        "commands": [COMMAND],
        "receipt": "results/receipts/extension-rerun-1.json.gz",
        "compared": compared,
        "excluded_fields": ["models.*.seconds", "progress.jsonl timings"],
        "tolerances": {"single-thread counts": "exact", "default-thread counts": "within 2 images per comparison",
                       "verdict": "unchanged", "graph counts": "exact"},
        "matched": not diffs,
        "differences": diffs,
        "informational": {"rows_jsonl_byte_identical": identical_rows,
                          "rerun_validation": "results/extension-rerun-validation.json"},
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "fields": len(compared), "differences": diffs, "rows_identical": identical_rows}, indent=1))


if __name__ == "__main__":
    main()
