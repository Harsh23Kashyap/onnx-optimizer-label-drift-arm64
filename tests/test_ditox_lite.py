import os
import sys

import numpy as np
import onnx
from onnx import TensorProto, helper, numpy_helper

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import ditox_lite as D  # noqa: E402


def test_differs_and_tau():
    a = list(range(10))
    b = [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]
    assert not D.differs(a, b, 5)
    assert D.differs(a, b, 10)
    assert D.kendall_tau(a, a, 10) == 1.0
    assert D.kendall_tau(a, b, 10) < 1.0


def test_disagreement_counts():
    rows = [{"x": list(range(10)), "y": list(range(10))}, {"x": list(range(10)), "y": [1, 0] + list(range(2, 10))}]
    r = D.disagreement(rows, "x", "y")
    assert r["n"] == 2
    assert r["top1"]["differ"] == 1 and r["top10"]["differ"] == 1


def test_wilson():
    lo, hi = D.wilson(13, 100)
    assert 0.07 < lo < 0.08 and 0.20 < hi < 0.22


def _tiny_model(path):
    w = numpy_helper.from_array(np.eye(4, dtype=np.float32), "w")
    node = helper.make_node("MatMul", ["x", "w"], ["y"])
    ident = helper.make_node("Identity", ["y"], ["z"])
    g = helper.make_graph([node, ident], "g", [helper.make_tensor_value_info("x", TensorProto.FLOAT, [1, 4])],
                          [helper.make_tensor_value_info("z", TensorProto.FLOAT, [1, 4])], [w])
    m = helper.make_model(g, opset_imports=[helper.make_opsetid("", 13)])
    m.ir_version = 7
    onnx.save(m, path)


def test_optimize_and_run(tmp_path):
    src, dst = str(tmp_path / "m.onnx"), str(tmp_path / "o.onnx")
    _tiny_model(src)
    info = D.optimize_default(src, dst)
    assert info["nodes_out"] <= info["nodes_in"]
    x = np.array([[3, 1, 4, 2]], dtype=np.float32)
    for lvl in ("all", "none"):
        labels, _ = D.top10(D.session(dst, lvl), x)
        assert labels == [2, 0, 3, 1]


def test_extension_refuses_without_seal(tmp_path, monkeypatch):
    import run_extension as R
    from prt import integrity
    monkeypatch.setattr(integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    try:
        R.main()
    except SystemExit as exc:
        assert "seal check failed" in str(exc)
    else:
        raise AssertionError("runner started with a broken seal")


def test_open_new_refuses_overwrite(tmp_path):
    from prt import integrity
    p = tmp_path / "r.json"
    p.write_text("{}")
    try:
        integrity.open_new(str(p))
    except FileExistsError:
        return
    raise AssertionError("overwrote an existing result")


def test_verdict_rules():
    import run_extension as R

    def res(d, rerun, n=120):
        c = {"differ": d, "wilson95": D.wilson(d, n)}
        return {"opt_vs_orig_threads_default": {"top10": c}, "orig_rerun_threads_default": {"top10": {"differ": rerun}}}
    assert R.verdict(res(20, 0), 0.13).startswith("optimizer-caused")
    assert R.verdict(res(20, 18), 0.13).startswith("differences explained")
    assert R.verdict(res(0, 0), 0.13).startswith("reported rate excluded")
    assert R.verdict(res(0, 0), 0.01) == "inconclusive"


def test_cohort_disjoint_from_dev():
    import common as C
    import run_extension as R
    dev, _ = C.split(D.list_images(C.IMAGES))
    coh = R.cohort()
    assert len(coh) == R.COHORT_SIZE and not set(coh) & set(dev)
