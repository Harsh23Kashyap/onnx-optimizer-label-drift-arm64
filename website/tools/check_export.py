"""Accept a downloaded case comparison only if it matches the bundled data exactly.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
Checks the data hash, the claim ids, the model, image and session, both top-10 lists, both score lists and the three
identical-order flags, recomputed from data.json. Exit 0 on accept, 1 on reject.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SESSIONS = {"opt_default": "opt_tN", "rerun_default": "orig_tN_rerun", "opt_single": "opt_t1"}


def fail(msg):
    print("REJECT", msg)
    sys.exit(1)


def main():
    exp = json.load(open(sys.argv[1]))
    data_path = sys.argv[2] if len(sys.argv) > 2 else next(
        p for p in (os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")) if os.path.exists(p))
    data = json.load(open(data_path))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        fail("bundled data does not match its own hash")
    if exp.get("data_sha256") != data["data_sha256"]:
        fail("export was made from different data")
    if exp.get("package_version") != data["package_version"]:
        fail("package version differs")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        fail("claim ids missing or unknown")
    model = data["models"].get(exp.get("model"))
    if model is None:
        fail("unknown model")
    field = SESSIONS.get(exp.get("session"))
    if field is None or exp["compared"]["field"] != field:
        fail("unknown session")
    case = next((c for c in model["cases"] if c["image"] == exp.get("image")), None)
    if case is None:
        fail("image not in the cohort")
    if exp["original_single_thread"] != {"top10": case["orig_t1"], "scores": case["orig_t1_scores"]}:
        fail("original list or scores differ")
    if exp["compared"]["top10"] != case[field] or exp["compared"]["scores"] != case[field + "_scores"]:
        fail("compared list or scores differ")
    left, right = case["orig_t1"], case[field]
    want = {"top1": left[:1] == right[:1], "top5": left[:5] == right[:5], "top10": left == right}
    if exp.get("identical") != want:
        fail("identical-order flags differ")
    print(f"ACCEPT {exp['model']} {exp['image']} {exp['session']}: top-10 identical={want['top10']}")


if __name__ == "__main__":
    main()
