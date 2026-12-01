"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import PKG, build_cases, load  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims_list = load("claims.json")["claims"]
    claims = {c["id"]: c for c in claims_list}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    expected = build_cases(load("results/runs/run-1/analysis.json"), load("results/runs/run-1/results.json")["rows"], claims_list)
    if data.get("cases") != expected:
        problems.append("cases differ from results/runs/run-1")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data.get("data_sha256"):
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
