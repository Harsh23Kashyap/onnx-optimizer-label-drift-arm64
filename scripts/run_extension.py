"""Sealed extension run on the evaluation cohort. Refuses to start if the seal is broken or results exist."""
import json
import os
import random
import sys

from common import D, IMAGES, MODELS, PKG, run_model, split
from prt import integrity

COHORT_SIZE = 120
COHORT_SEED = 254
OUT = os.path.join(PKG, "results", sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "extension-run-1")


def cohort():
    _, rest = split(D.list_images(IMAGES))
    rng = random.Random(COHORT_SEED)
    rest = sorted(rest)
    rng.shuffle(rest)
    return rest[:COHORT_SIZE]


COMPARISONS = (
    ("opt_vs_orig_threads_default", "orig_tN", "opt_tN"),
    ("orig_rerun_threads_default", "orig_tN", "orig_tN_rerun"),
    ("opt_vs_orig_threads_1", "orig_t1", "opt_t1"),
)
PAPER_TOP10 = {"resnet50-caffe2-v1-9": 0.13, "shufflenet-9": 0.01}


def verdict(res, reported):
    d = res["opt_vs_orig_threads_default"]["top10"]
    rerun = res["orig_rerun_threads_default"]["top10"]["differ"]
    if d["differ"] >= 5 and rerun <= d["differ"] / 4:
        return "optimizer-caused differences under default threads"
    if d["differ"] >= 5 and rerun > d["differ"] / 4:
        return "differences explained by run-to-run variation, not the optimizer"
    if d["wilson95"][1] < reported / 4:
        return "reported rate excluded on this platform (upper bound below a quarter of it)"
    return "inconclusive"


def main():
    broken = integrity.check_seal(PKG)
    if broken:
        sys.exit(f"seal check failed: {broken}")
    os.makedirs(OUT, exist_ok=False)
    ids = cohort()
    variants = [("orig_t1", "orig", "all", 1), ("opt_t1", "opt", "all", 1), ("orig_tN", "orig", "all", 0),
                ("opt_tN", "opt", "all", 0), ("orig_tN_rerun", "orig", "all", 0)]
    summary = {"slice": "evaluation", "n_images": len(ids), "seed": COHORT_SEED, "models": {}}
    for name in MODELS:
        info, rows = run_model(name, ids, OUT, variants, os.path.join(OUT, "progress.jsonl"))
        D.write_jsonl_new(os.path.join(OUT, f"{name}.rows.jsonl"), rows)
        if rows:
            for key, a, b in COMPARISONS:
                info[key] = D.disagreement(rows, a, b)
                for k in D.KS:
                    c = info[key][f"top{k}"]
                    c["wilson95"] = D.wilson(c["differ"], len(rows))
            info["verdict"] = verdict(info, PAPER_TOP10[name])
        summary["models"][name] = info
    with integrity.open_new(os.path.join(OUT, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
