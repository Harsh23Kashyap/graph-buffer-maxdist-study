import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import analyze
import run_eval


def _rows(g, c, t, pct=10):
    return [
        {"policy": "gclock", "rule": None, "pct": pct, "misses": sum(g), "per_block": g},
        {"policy": "lac", "rule": "code", "pct": pct, "misses": sum(c), "per_block": c, "mean_set": 0.4},
        {"policy": "lac", "rule": "text", "pct": pct, "misses": sum(t), "per_block": t, "mean_set": 0.001},
    ]


def test_supported_when_text_ratio_lower():
    g = [1200 + i for i in range(10)]
    c = [1000 + (i % 3) for i in range(10)]
    t = [1190 + i for i in range(10)]
    assert analyze.analyze({"rows": _rows(g, c, t)})[10]["verdict"] == "supported"


def test_tie_when_equal():
    g = [1200 + i for i in range(10)]
    c = [1000 + (i % 2) for i in range(10)]
    assert analyze.analyze({"rows": _rows(g, c, list(c))})[10]["verdict"] == "tie"


def test_runner_refuses_without_valid_seal(tmp_path, monkeypatch):
    monkeypatch.setattr(run_eval.integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    try:
        run_eval.main("never")
    except SystemExit as e:
        assert "seal check failed" in str(e)
    else:
        raise AssertionError("runner ran without a valid seal")


def test_runner_refuses_to_overwrite(monkeypatch, tmp_path):
    monkeypatch.setattr(run_eval.integrity, "check_seal", lambda pkg: [])
    monkeypatch.setattr(run_eval.common, "PKG", str(tmp_path))
    os.makedirs(tmp_path / "results" / "runs" / "run-x")
    try:
        run_eval.main("run-x")
    except SystemExit as e:
        assert "refusing to overwrite" in str(e)
    else:
        raise AssertionError("runner overwrote an existing run")
