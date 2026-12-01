"""Sealed evaluation run: GCLOCK, LAC (code MaxDist) and LAC (Section 3.4 MaxDist) at 5, 10, 20, 30% cache."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
from prt import integrity

CONFIGS = [(pol, rule, pct) for pct in common.CACHE_PCTS for pol, rule in (("gclock", "none"), ("lac", "code"), ("lac", "text"))]


def main(run_name):
    problems = integrity.check_seal(common.PKG)
    if problems:
        sys.exit("seal check failed: " + "; ".join(problems))
    out_dir = os.path.join(common.PKG, "results", "runs", run_name)
    if os.path.exists(out_dir):
        sys.exit(f"refusing to overwrite {out_dir}")
    os.makedirs(os.path.join(out_dir, "receipts"))
    for p, h in common.INPUT_SHA256.items():
        if integrity.sha256_file(p) != h:
            sys.exit(f"input hash mismatch: {p}")
    worker = os.path.join(common.PKG, "scripts", "eval_worker.py")
    rows = []
    for pol, rule, pct in CONFIGS:
        rec = integrity.run_with_receipt([sys.executable, worker, pol, rule, str(pct)],
                                         os.path.join(out_dir, "receipts", f"{pol}-{rule}-{pct}.json.gz"),
                                         timeout=3600, inputs=list(common.INPUT_SHA256) + [common.TRACE])
        status = {"policy": pol, "rule": rule, "pct": pct, "returncode": rec["returncode"], "seconds": rec["seconds"]}
        integrity.append_progress(os.path.join(out_dir, "progress.jsonl"), status)
        if rec["returncode"] != 0:
            continue
        rows.append(json.loads(rec["stdout"].strip().splitlines()[-1]))
    with integrity.open_new(os.path.join(out_dir, "results.json")) as f:
        json.dump({"cohort": [0, 50_000], "block": 5_000, "rows": rows}, f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "run-1")
