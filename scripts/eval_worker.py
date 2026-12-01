"""One simulation on the evaluation cohort; prints one JSON line. Called by run_eval.py through a receipt."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
import lacsim

FIRST, COUNT, BLOCK = 0, 50_000, 5_000

if __name__ == "__main__":
    policy, rule, pct = sys.argv[1], sys.argv[2], int(sys.argv[3])
    layout = lacsim.Layout(common.EDGE, common.NODE)
    starts = lacsim.read_starts(common.TRACE, FIRST, COUNT)
    r = lacsim.run(layout, starts, policy, pct, block=BLOCK, maxdist_rule=rule if policy == "lac" else "code")
    r["rule"] = rule if policy == "lac" else None
    print(json.dumps(r))
