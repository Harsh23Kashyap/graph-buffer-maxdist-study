"""Development-slice baseline: GCLOCK and LAC (code MaxDist) on trace lines 400,000 to 409,999. Pre-seal only."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
from prt import integrity
import lacsim

out_dir = os.path.join(common.PKG, "results", "dev-baseline")
out_path = os.path.join(out_dir, "dev-baseline.json")
os.makedirs(out_dir, exist_ok=True)
if os.path.exists(out_path):
    sys.exit(f"refusing to overwrite {out_path}")
for p, h in common.INPUT_SHA256.items():
    if integrity.sha256_file(p) != h:
        sys.exit(f"input hash mismatch: {p}")
layout = lacsim.Layout(common.EDGE, common.NODE)
starts = lacsim.read_starts(common.TRACE, 400_000, 10_000)
rows = []
for pct in common.CACHE_PCTS:
    for pol, rule in (("gclock", None), ("lac", "code")) + ((("lac", "text"),) if pct <= 10 else ()):
        t = time.time()
        r = lacsim.run(layout, starts, pol, pct, block=1000, maxdist_rule=rule or "code")
        r["rule"] = rule
        r["seconds"] = round(time.time() - t, 1)
        rows.append(r)
        integrity.append_progress(os.path.join(out_dir, "progress.jsonl"), {k: r[k] for k in ("policy", "rule", "pct", "misses", "seconds")})
with integrity.open_new(out_path) as f:
    json.dump({"slice": [400_000, 410_000], "total_pages": layout.total_pages, "rows": rows}, f, indent=1)
