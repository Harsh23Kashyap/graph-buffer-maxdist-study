"""Compare a clean rerun against the sealed run by the PROTOCOL.md rule: every fault count must match exactly.

Usage: python3 validate/compare_rerun.py run-1 run-2
"""
import gzip
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rows(run):
    with open(os.path.join(PKG, "results", "runs", run, "results.json")) as f:
        d = json.load(f)
    return d, {(r["policy"], r.get("rule") or "none", r["pct"]): r for r in d["rows"]}


def receipt_stdout(run):
    d = os.path.join(PKG, "results", "runs", run, "receipts")
    out = {}
    for name in sorted(os.listdir(d)):
        with gzip.open(os.path.join(d, name)) as f:
            rec = json.load(f)
        out[name] = (rec["returncode"], json.loads(rec["stdout"].strip().splitlines()[-1]))
    return out


def main(a, b):
    da, ra = rows(a)
    db, rb = rows(b)
    diffs = []
    for f in ("cohort", "block"):
        if da[f] != db[f]:
            diffs.append({"field": f, a: da[f], b: db[f]})
    if set(ra) != set(rb):
        diffs.append({"field": "configurations", a: sorted(map(str, ra)), b: sorted(map(str, rb))})
    fields = ("capacity", "misses", "per_block", "maxdist", "mean_set")
    for k in sorted(set(ra) & set(rb), key=str):
        for f in fields:
            if ra[k].get(f) != rb[k].get(f):
                diffs.append({"field": f"{'-'.join(map(str, k))}.{f}", a: ra[k].get(f), b: rb[k].get(f)})
    sa, sb = receipt_stdout(a), receipt_stdout(b)
    if sa != sb:
        diffs.append({"field": "receipt return codes and stdout rows", "names": sorted(set(sa) ^ set(sb))
                      or [n for n in sa if sa[n] != sb.get(n)]})
    return {
        "n_configurations": len(set(ra) & set(rb)),
        "compared": ["results.json#/cohort", "results.json#/block"]
                    + [f"results.json#/rows[*]/{f}" for f in fields]
                    + ["receipts/*.json.gz#/returncode", "receipts/*.json.gz#/stdout (last line)"],
        "differences": diffs,
        "matched": not diffs,
    }


if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1], sys.argv[2]), indent=1))
