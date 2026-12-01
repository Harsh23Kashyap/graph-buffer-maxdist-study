"""Primary endpoint and secondary measures from a sealed run's results.json (PROTOCOL.md, Analysis plan)."""
import json
import math
import statistics as st
import sys

T975_DF9 = 2.262
MARGIN = 0.02


def analyze(results):
    R = {(r["policy"], r.get("rule"), r["pct"]): r for r in results["rows"]}
    out = {}
    for pct in sorted({r["pct"] for r in results["rows"]}):
        g, c, t = R.get(("gclock", None, pct)), R.get(("lac", "code", pct)), R.get(("lac", "text", pct))
        if not (g and c and t):
            out[pct] = {"status": "missing run"}
            continue
        diffs = [gb / cb - gb / tb for gb, cb, tb in zip(g["per_block"], c["per_block"], t["per_block"])]
        m = st.mean(diffs)
        half = T975_DF9 * st.stdev(diffs) / math.sqrt(len(diffs))
        lo, hi = m - half, m + half
        if lo > MARGIN:
            verdict = "supported"
        elif hi < -MARGIN:
            verdict = "refuted"
        elif lo > -MARGIN and hi < MARGIN:
            verdict = "tie"
        else:
            verdict = "inconclusive"
        out[pct] = {
            "ratio_code": g["misses"] / c["misses"], "ratio_text": g["misses"] / t["misses"],
            "diff_mean": m, "ci95": [lo, hi], "blocks": len(diffs), "verdict": verdict,
            "mean_set_code": c["mean_set"], "mean_set_text": t["mean_set"],
        }
    return out


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        print(json.dumps(analyze(json.load(f)), indent=1))
