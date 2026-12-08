"""Independent validator for the sealed extension run.

Written from PROTOCOL.md, the raw outputs (summary.json and the two rows.jsonl files) and the
DiTOX metric definition (an input counts as different when its top-K label lists are not
identical, Kendall tau below 1). It imports nothing from src/ or scripts/; the cohort rule,
counts, Wilson intervals and verdict are recomputed here from scratch.

Usage: python3 validate/validate_extension.py <run-dir-name> <record-name>
"""
import copy
import hashlib
import json
import math
import os
import random
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
IMAGES = os.path.join(ROOT, "cache", "datasets", "imagenette2-320", "imagenette2-320", "val")
MODEL_DIR = os.path.join(ROOT, "cache", "models", "onnx-model-hub")
MODELS = ("resnet50-caffe2-v1-9", "shufflenet-9")
REPORTED_TOP10 = {"resnet50-caffe2-v1-9": 0.13, "shufflenet-9": 0.01}  # paper Table 3
PAIRS = {
    "opt_vs_orig_threads_default": ("orig_tN", "opt_tN"),
    "orig_rerun_threads_default": ("orig_tN", "orig_tN_rerun"),
    "opt_vs_orig_threads_1": ("orig_t1", "opt_t1"),
}
VARIANTS = ("orig_t1", "opt_t1", "orig_tN", "opt_tN", "orig_tN_rerun")
SCORE_TOL = 1e-4  # largest plausible float drift between variants; observed about 3e-6


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def cohort_rule():
    """PROTOCOL.md Evaluation cohort: drop every 39th sorted image from index 0 (100), shuffle rest with seed 254, take 120."""
    paths = []
    for d, _, files in os.walk(IMAGES):
        paths += [os.path.relpath(os.path.join(d, f), IMAGES) for f in files if f.lower().endswith((".jpeg", ".jpg"))]
    paths.sort()
    dev = [p for i, p in enumerate(paths) if i % 39 == 0][:100]
    dev_set = set(dev)
    rest = sorted(p for p in paths if p not in dev_set)
    random.Random(254).shuffle(rest)
    return len(paths), dev_set, rest[:120]


def wilson(x, n, z=1.96):
    p = x / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, c - h), min(1.0, c + h)


def tau(a, b):
    """Kendall tau between two rank lists of distinct labels; 1.0 only when identical in order."""
    k = len(a)
    if k == 1:
        return 1.0 if a == b else 0.0
    s = 0
    for i in range(k):
        for j in range(i + 1, k):
            s += (1 if a[i] > a[j] else -1) * (1 if b[i] > b[j] else -1)
    return s / (k * (k - 1) / 2)


def verdict(diff10, upper10, rerun10, reported):
    if diff10 >= 5 and rerun10 <= diff10 / 4:
        return "optimizer-caused differences under default threads"
    if diff10 >= 5:
        return "differences explained by run-to-run variation, not the optimizer"
    if upper10 < reported / 4:
        return "reported rate excluded on this platform (upper bound below a quarter of it)"
    return "inconclusive"


def validate(summary, rows_by_model, cohort, dev_set, n_all):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    recomputed = {}
    check("image count matches the cached set (3925)", n_all == 3925, f"{n_all} images")
    check("cohort disjoint from development slice", not (set(cohort) & dev_set), f"{len(set(cohort) & dev_set)} shared")
    check("summary n_images and seed", summary.get("n_images") == 120 and summary.get("seed") == 254,
          f"n={summary.get('n_images')} seed={summary.get('seed')}")
    for m in MODELS:
        rows = rows_by_model[m]
        info = summary["models"].get(m, {})
        imgs = [r["image"] for r in rows]
        check(f"{m}: rows follow the cohort rule in order", imgs == cohort, f"{sum(a != b for a, b in zip(imgs, cohort))} positions differ, {len(imgs)} rows")
        check(f"{m}: no row from the development slice", not (set(imgs) & dev_set), f"{len(set(imgs) & dev_set)} dev images")
        check(f"{m}: no duplicate images", len(set(imgs)) == len(imgs))
        shape_ok, order_ok, max_drift = True, True, 0.0
        for r in rows:
            for v in VARIANTS:
                lab, sc = r[v], r[v + "_scores"]
                if len(lab) != 10 or len(set(lab)) != 10 or not all(0 <= x < 1000 for x in lab) or len(sc) != 10:
                    shape_ok = False
                if any(sc[i] < sc[i + 1] for i in range(9)) or not all(0.0 <= s <= 1.0 for s in sc) or sum(sc) > 1.0 + 1e-5:
                    order_ok = False
            base = dict(zip(r["orig_t1"], r["orig_t1_scores"]))
            for v in VARIANTS[1:]:
                for lab, s in zip(r[v], r[v + "_scores"]):
                    if lab in base:
                        max_drift = max(max_drift, abs(s - base[lab]))
        check(f"{m}: ten distinct labels in 0..999 per variant", shape_ok)
        check(f"{m}: scores are probabilities in descending order", order_ok)
        check(f"{m}: shared-label score drift against orig_t1 at most {SCORE_TOL}", max_drift <= SCORE_TOL, f"max {max_drift:.3g}")
        recomputed[m] = {"max_score_drift_vs_orig_t1": max_drift}
        for key, (a, b) in PAIRS.items():
            rec = recomputed[m].setdefault(key, {})
            for k in (1, 5, 10):
                d = sum(r[a][:k] != r[b][:k] for r in rows)
                t = sum(tau(r[a][:k], r[b][:k]) < 1 for r in rows)
                lo, hi = wilson(d, len(rows))
                rec[f"top{k}"] = {"differ": d, "tau_below_1": t, "wilson95": [lo, hi]}
                got = info.get(key, {}).get(f"top{k}", {})
                ok = (got.get("differ") == d and got.get("tau_below_1") == t and got.get("rate") is not None
                      and abs(got["rate"] - d / len(rows)) < 1e-12
                      and all(abs(x - y) < 1e-9 for x, y in zip(got.get("wilson95", [9, 9]), (lo, hi))))
                check(f"{m}: {key} top{k} count, tau and Wilson match", ok, f"recomputed {d} differ, {t} tau<1; summary {got.get('differ')}, {got.get('tau_below_1')}")
                check(f"{m}: {key} top{k} identity tau<1 equals differ", t == d)
        p = recomputed[m]["opt_vs_orig_threads_default"]["top10"]
        v = verdict(p["differ"], p["wilson95"][1], recomputed[m]["orig_rerun_threads_default"]["top10"]["differ"], REPORTED_TOP10[m])
        recomputed[m]["verdict"] = v
        check(f"{m}: verdict matches the coded decision rule", info.get("verdict") == v, v)
        check(f"{m}: optimizer ok and graph counts recorded",
              info.get("optimizer_status") == "ok" and all(k in info for k in ("ir_in", "ir_out", "nodes_in", "nodes_out", "graph_inputs_in", "graph_inputs_out")),
              f"IR {info.get('ir_in')} to {info.get('ir_out')}, inputs {info.get('graph_inputs_in')} to {info.get('graph_inputs_out')}")
    primary = recomputed["resnet50-caffe2-v1-9"]["opt_vs_orig_threads_default"]["top10"]
    recomputed["primary_endpoint"] = primary["differ"]
    recomputed["primary_wilson95"] = primary["wilson95"]
    return all(c["ok"] for c in checks), checks, recomputed


def corruptions(summary, rows_by_model, dev_set):
    r = "resnet50-caffe2-v1-9"
    out = []
    rows = copy.deepcopy(rows_by_model)
    rows[r][0], rows[r][1] = rows[r][1], rows[r][0]
    out.append(("reorder: swap the first two ResNet50 rows", summary, rows))
    rows = copy.deepcopy(rows_by_model)
    rows[r][3]["opt_tN_scores"][0] += 0.01
    out.append(("score change: add 0.01 to one opt_tN top-1 score", summary, rows))
    rows = copy.deepcopy(rows_by_model)
    rows[r][5]["image"] = sorted(dev_set)[0]
    out.append(("membership change: replace one cohort image with a development image", summary, rows))
    rows = copy.deepcopy(rows_by_model)
    lab = rows[r][7]["opt_tN"]
    lab[8], lab[9] = lab[9], lab[8]
    out.append(("label flip: swap ranks 9 and 10 of one opt_tN list", summary, rows))
    s = copy.deepcopy(summary)
    s["models"][r]["opt_vs_orig_threads_default"]["top10"]["differ"] += 1
    out.append(("summary count change: primary differ plus one", s, rows_by_model))
    s = copy.deepcopy(summary)
    s["models"]["shufflenet-9"]["verdict"] = "reported rate excluded on this platform (upper bound below a quarter of it)"
    out.append(("verdict change: ShuffleNet verdict rewritten", s, rows_by_model))
    return out


def main():
    run = sys.argv[1] if len(sys.argv) > 1 else "extension-run-1"
    name = sys.argv[2] if len(sys.argv) > 2 else "extension"
    rdir = os.path.join(PKG, "results", run)
    files = [os.path.join(rdir, "summary.json")] + [os.path.join(rdir, f"{m}.rows.jsonl") for m in MODELS]
    with open(files[0]) as f:
        summary = json.load(f)
    rows_by_model = {}
    for m, p in zip(MODELS, files[1:]):
        with open(p) as f:
            rows_by_model[m] = [json.loads(line) for line in f if line.strip()]
    n_all, dev_set, cohort = cohort_rule()
    passed, checks, recomputed = validate(summary, rows_by_model, cohort, dev_set, n_all)
    model_hashes = {m: sha256(os.path.join(MODEL_DIR, f"{m}.onnx")) for m in MODELS}
    tests = []
    for label, s, rws in corruptions(summary, rows_by_model, dev_set):
        ok, _, _ = validate(s, rws, cohort, dev_set, n_all)
        tests.append({"name": label, "rejected": not ok})
    record = {
        "validator": "validate/validate_extension.py",
        "inputs": {os.path.relpath(p, PKG): sha256(p) for p in files},
        "model_sha256": model_hashes,
        "passed": passed,
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": recomputed,
    }
    out = os.path.join(PKG, "results", f"{name}-validation.json")
    with open(out, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": passed, "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "corruption_rejected": f"{sum(t['rejected'] for t in tests)} of {len(tests)}",
                      "primary_endpoint": recomputed["primary_endpoint"]}, indent=1))


if __name__ == "__main__":
    main()
