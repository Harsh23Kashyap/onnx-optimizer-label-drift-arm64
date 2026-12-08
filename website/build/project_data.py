"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


MODELS = ("resnet50-caffe2-v1-9", "shufflenet-9")
COMPARISONS = ("opt_vs_orig_threads_default", "orig_rerun_threads_default", "opt_vs_orig_threads_1")
LEVELS = ("top1", "top5", "top10")
CASE_FIELDS = ("image", "orig_t1", "orig_t1_scores", "opt_tN", "opt_tN_scores", "opt_t1", "opt_t1_scores", "orig_tN_rerun", "orig_tN_rerun_scores")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    run = os.path.join(PKG, "results", "extension-run-1")
    summary = json.load(open(os.path.join(run, "summary.json")))
    data["models"] = {}
    for model in MODELS:
        s = summary["models"][model]
        rows = [json.loads(line) for line in open(os.path.join(run, f"{model}.rows.jsonl"))]
        data["models"][model] = {
            "comparisons": {k: {lvl: s[k][lvl]["differ"] for lvl in LEVELS} | {"n": s[k]["n"]} for k in COMPARISONS},
            "verdict": s["verdict"],
            "cases": [{k: r[k] for k in CASE_FIELDS} for r in rows],
        }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
