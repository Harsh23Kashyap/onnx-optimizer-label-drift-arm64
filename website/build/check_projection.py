"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    sys.path.insert(0, os.path.dirname(__file__))
    from project_data import MODELS, COMPARISONS, LEVELS, CASE_FIELDS
    run = os.path.join(PKG, "results", "extension-run-1")
    summary = json.load(open(os.path.join(run, "summary.json")))
    for model in MODELS:
        got = data["models"][model]
        s = summary["models"][model]
        if got["verdict"] != s["verdict"]:
            problems.append(f"{model}: verdict differs")
        for k in COMPARISONS:
            if got["comparisons"][k]["n"] != s[k]["n"]:
                problems.append(f"{model} {k}: n differs")
            for lvl in LEVELS:
                if got["comparisons"][k][lvl] != s[k][lvl]["differ"]:
                    problems.append(f"{model} {k} {lvl}: count differs")
        rows = [json.loads(line) for line in open(os.path.join(run, f"{model}.rows.jsonl"))]
        if len(rows) != len(got["cases"]):
            problems.append(f"{model}: case count differs")
        for r, g in zip(rows, got["cases"]):
            for k in CASE_FIELDS:
                if r[k] != g[k]:
                    problems.append(f"{model} {r['image']}: {k} differs")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
