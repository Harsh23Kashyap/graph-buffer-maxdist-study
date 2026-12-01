"""Check an exported case file against the site's data.json: hash, version, claim ids and every value."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def main(path):
    data_path = next(p for p in CANDIDATES if os.path.exists(p))
    data = json.load(open(data_path))
    exp = json.load(open(path))
    problems = []
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match data.json")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    ids = exp.get("claim_ids") or []
    if not ids or any(i not in known for i in ids):
        problems.append(f"claim ids not all known: {ids}")
    cases = {c["size"]: c for c in data["cases"]}
    for key in ("case", "compare_with"):
        c = exp.get(key) or {}
        if cases.get(c.get("size")) != c:
            problems.append(f"{key} does not equal the {c.get('size')}% case in data.json")
    if (exp.get("case") or {}).get("size") == (exp.get("compare_with") or {}).get("size"):
        problems.append("case and compare_with are the same size")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
