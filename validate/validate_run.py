"""Independent validator for a sealed LAC MaxDist run.

Reads only raw outputs (results.json, gzip receipts, progress.jsonl, analysis.json) and the
rules in PROTOCOL.md. It does not import any module from src/ or scripts/.

Usage: python3 validate/validate_run.py [run-name] [--compare other-run]
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))

# From PROTOCOL.md and FEASIBILITY.md
TOTAL_PAGES = 4096
PCTS = (5, 10, 20, 30)
ARMS = (("gclock", None), ("lac", "code"), ("lac", "text"))
COHORT = [0, 50000]
BLOCK = 5000
N_BLOCKS = 10
T_975_DF9 = 2.262
MARGIN = 0.02
FIG7A = {5: 1.10, 10: 1.20, 20: 1.38, 30: 1.34}
FIG7A_TOL = 0.15
INPUT_SHA256 = {
    "amazon_goEdge.txt": "a67a803a68cc8155be66f74246b4fba91974922984616eac2c73051e4eeb3c37",
    "amazon_goNode.txt": "2608df0718575b21cb280a3dd99e0ccd1b630c08371a254d3065d05521f2601a",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_run(run):
    d = os.path.join(PKG, "results", "runs", run)
    with open(os.path.join(d, "results.json")) as f:
        results = json.load(f)
    receipts = {}
    for name in sorted(os.listdir(os.path.join(d, "receipts"))):
        with gzip.open(os.path.join(d, "receipts", name)) as f:
            receipts[name] = json.load(f)
    with open(os.path.join(d, "progress.jsonl")) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    analysis_path = os.path.join(d, "analysis.json")
    analysis = None
    if os.path.exists(analysis_path):
        with open(analysis_path) as f:
            analysis = json.load(f)
    return {"results": results, "receipts": receipts, "progress": progress, "analysis": analysis}


def key(row):
    return (row["policy"], row.get("rule") or "none", row["pct"])


def verdict(lo, hi):
    if lo > MARGIN:
        return "supported"
    if hi < -MARGIN:
        return "refuted"
    if lo > -MARGIN and hi < MARGIN:
        return "tie"
    return "inconclusive"


def recompute(rows):
    """Recompute D per cache size from per-block fault counts (PROTOCOL.md, Primary endpoint)."""
    by = {key(r): r for r in rows}
    out = {}
    for pct in PCTS:
        g, c, t = by[("gclock", "none", pct)], by[("lac", "code", pct)], by[("lac", "text", pct)]
        d = [gb / cb - gb / tb for gb, cb, tb in zip(g["per_block"], c["per_block"], t["per_block"])]
        n = len(d)
        mean = sum(d) / n
        sd = math.sqrt(sum((x - mean) ** 2 for x in d) / (n - 1))
        half = T_975_DF9 * sd / math.sqrt(n)
        out[str(pct)] = {
            "ratio_code": g["misses"] / c["misses"],
            "ratio_text": g["misses"] / t["misses"],
            "diff_mean": mean,
            "ci95": [mean - half, mean + half],
            "blocks": n,
            "blocks_positive": sum(x > 0 for x in d),
            "verdict": verdict(mean - half, mean + half),
            "mean_set_code": c["mean_set"],
            "mean_set_text": t["mean_set"],
        }
    return out


def validate(run_data):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    res, receipts, progress = run_data["results"], run_data["receipts"], run_data["progress"]
    rows = res["rows"]
    check("cohort is trace lines 0 to 49,999", res.get("cohort") == COHORT, str(res.get("cohort")))
    check("10% capacity is 410 pages (PROTOCOL.md)",
          all(r["capacity"] == 410 for r in res["rows"] if r["pct"] == 10))
    check("block size 5,000", res.get("block") == BLOCK, str(res.get("block")))

    expected = {(p, r or "none", pct) for pct in PCTS for p, r in ARMS}
    got = [key(r) for r in rows]
    check("membership: 12 configurations, each once", sorted(got) == sorted(expected) and len(got) == 12,
          f"{len(got)} rows, missing {sorted(expected - set(got))}, extra {sorted(set(got) - expected)}")
    expected_order = [(p, r or "none", pct) for pct in PCTS for p, r in ARMS]
    check("row order matches the sealed config order", got == expected_order)

    for r in rows:
        k = "-".join(map(str, key(r)))
        pb = r.get("per_block", [])
        check(f"{k}: 10 blocks", len(pb) == N_BLOCKS, str(len(pb)))
        check(f"{k}: per-block sum equals total misses", sum(pb) == r["misses"], f"{sum(pb)} vs {r['misses']}")
        check(f"{k}: counts are non-negative integers", all(isinstance(x, int) and x >= 0 for x in pb))
        # PROTOCOL.md fixes 410 pages at 10%; ceil(pct x 4096) is inferred from that and fits all four sizes
        check(f"{k}: capacity is ceil(pct x 4096)", r["capacity"] == math.ceil(TOTAL_PAGES * r["pct"] / 100),
              f"{r['capacity']}")
        if r["policy"] == "lac":
            check(f"{k}: mean_set in [0, 1]", 0 <= r["mean_set"] <= 1, f"{r['mean_set']}")
        rname = f"{r['policy']}-{r.get('rule') or 'none'}-{r['pct']}.json.gz"
        rec = receipts.get(rname)
        if rec is None:
            check(f"{k}: receipt present", False, rname)
            continue
        cmd_tail = rec["cmd"][-3:]
        check(f"{k}: receipt command arguments match row",
              cmd_tail == [r["policy"], r.get("rule") or "none", str(r["pct"])], str(cmd_tail))
        check(f"{k}: receipt return code 0", rec["returncode"] == 0 and not rec["timed_out"])
        last = json.loads(rec["stdout"].strip().splitlines()[-1])
        check(f"{k}: results row identical to receipt stdout", last == r)
        hashes = {os.path.basename(p): h for p, h in rec["input_sha256"].items()}
        ok = all(hashes.get(n) == h for n, h in INPUT_SHA256.items())
        check(f"{k}: input hashes match FEASIBILITY.md", ok)
    check("one receipt per configuration", len(receipts) == 12, str(len(receipts)))
    check("progress log: 12 entries, all return code 0",
          len(progress) == 12 and all(p["returncode"] == 0 for p in progress), str(len(progress)))

    trace_hashes = {h for rec in receipts.values() for p, h in rec["input_sha256"].items()
                    if p.endswith("WorkloadTraceAmazon500K")}
    check("one trace hash across all receipts", len(trace_hashes) == 1, str(sorted(trace_hashes)))

    recomputed = None
    try:
        recomputed = recompute(rows)
    except (KeyError, ZeroDivisionError) as e:
        check("recompute endpoint", False, repr(e))
    if recomputed is not None:
        if run_data["analysis"] is not None:
            for pct, rv in recomputed.items():
                av = run_data["analysis"].get(pct, {})
                for f in ("ratio_code", "ratio_text", "diff_mean", "mean_set_code", "mean_set_text"):
                    check(f"analysis {pct}% {f} matches recompute", abs(av.get(f, float("nan")) - rv[f]) < 1e-12,
                          f"{av.get(f)} vs {rv[f]}")
                check(f"analysis {pct}% ci95 matches recompute",
                      all(abs(a - b) < 1e-12 for a, b in zip(av.get("ci95", [9, 9]), rv["ci95"])))
                check(f"analysis {pct}% verdict matches recompute", av.get("verdict") == rv["verdict"],
                      f"{av.get('verdict')} vs {rv['verdict']}")
                check(f"analysis {pct}% blocks = 10", av.get("blocks") == N_BLOCKS)
        for pct, rv in recomputed.items():
            check(f"mechanism {pct}%: mean SET text < 0.05 and code > 0.2",
                  rv["mean_set_text"] < 0.05 and rv["mean_set_code"] > 0.2,
                  f"text {rv['mean_set_text']:.4f}, code {rv['mean_set_code']:.4f}")
            check(f"baseline {pct}%: ratio_code within 0.15 of Figure 7a",
                  abs(rv["ratio_code"] - FIG7A[int(pct)]) <= FIG7A_TOL, f"{rv['ratio_code']:.3f}")
    return checks, recomputed


def corruptions(run_data):
    """Each corruption must make at least one check fail."""
    def mutate(fn):
        d = copy.deepcopy(run_data)
        fn(d)
        return d

    def reorder(d):  # swap two blocks inside the GCLOCK 10% row
        pb = d["results"]["rows"][3]["per_block"]
        pb[0], pb[1] = pb[1], pb[0]

    def reorder_rows(d):  # swap two whole rows
        rows = d["results"]["rows"]
        rows[3], rows[4] = rows[4], rows[3]

    def score_change(d):  # one fault more in one block of LAC-code 10%
        r = d["results"]["rows"][4]
        r["per_block"][2] += 1
        r["misses"] += 1

    def membership(d):  # drop the LAC-text 10% row
        del d["results"]["rows"][5]

    def label_flip(d):  # code and text labels swapped at 10%
        rows = d["results"]["rows"]
        rows[4]["rule"], rows[5]["rule"] = "text", "code"

    def hash_change(d):
        rec = d["receipts"]["gclock-none-10.json.gz"]
        p = next(iter(rec["input_sha256"]))
        rec["input_sha256"][p] = "0" * 64

    clean = {c["name"] for c in validate(run_data)[0] if not c["ok"]}
    tests = []
    for name, fn in (("reorder two blocks within a row", reorder), ("reorder two rows", reorder_rows),
                     ("score change: one fault added", score_change),
                     ("membership change: drop one configuration", membership),
                     ("label flip: code and text rules swapped", label_flip),
                     ("input hash changed in a receipt", hash_change)):
        checks, _ = validate(mutate(fn))
        failed = [c["name"] for c in checks if not c["ok"] and c["name"] not in clean]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:5]})
    return tests


def main():
    run = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "run-1"
    data = load_run(run)
    checks, recomputed = validate(data)
    passed = all(c["ok"] for c in checks)
    tests = corruptions(data)
    d = os.path.join("results", "runs", run)
    inputs = {os.path.join(d, f): sha256(os.path.join(PKG, d, f))
              for f in ("results.json", "analysis.json", "progress.jsonl") if os.path.exists(os.path.join(PKG, d, f))}
    for name in sorted(data["receipts"]):
        p = os.path.join(d, "receipts", name)
        inputs[p] = sha256(os.path.join(PKG, p))
    out = {
        "validator": "validate/validate_run.py",
        "run": run,
        "inputs": inputs,
        "passed": passed and all(t["rejected"] for t in tests),
        "n_checks": len(checks),
        "n_failed": sum(not c["ok"] for c in checks),
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {"primary_endpoint": recomputed["10"]["diff_mean"] if recomputed else None,
                       "primary_ci95": recomputed["10"]["ci95"] if recomputed else None,
                       "primary_verdict": recomputed["10"]["verdict"] if recomputed else None,
                       "by_size": recomputed},
    }
    path = os.path.join(PKG, "results", f"{run}-validation.json")
    if os.path.exists(path):
        sys.exit(f"refusing to overwrite {path}")
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
    print(f"{run}: {len(checks) - out['n_failed']} of {len(checks)} checks ok; "
          f"{sum(t['rejected'] for t in tests)} of {len(tests)} corruptions rejected; passed={out['passed']}")
    if recomputed:
        print(f"D at 10% = {recomputed['10']['diff_mean']:.6f}, ci95 {recomputed['10']['ci95']}")


if __name__ == "__main__":
    main()
