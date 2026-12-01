"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
SIZES = ["5", "10", "20", "30"]
# Figure 7a values read by eye (BASELINE_FIDELITY.md), carried in claim C3.
FIGURE_7A = {"5": "1.10", "10": "1.20", "20": "1.38", "30": "1.34"}


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    return json.load(open(os.path.join(PKG, rel)))


def fmt_count(n):
    return f"{n:,}"


def build_cases(analysis, rows, claims):
    shown = {}
    for c in claims:
        for v in c["display_values"]:
            shown.setdefault(v, set()).add(c["id"])
    cases = []
    for s in SIZES:
        a = analysis[s]
        byrule = {r["rule"]: r for r in rows if str(r["pct"]) == s}
        case = {
            "size": s,
            "pages": byrule[None]["capacity"],
            "ratio_code": f"{a['ratio_code']:.3f}",
            "ratio_text": f"{a['ratio_text']:.3f}",
            "diff": f"{a['diff_mean']:.3f}",
            "set_code": f"{a['mean_set_code']:.3f}",
            "set_text": f"{a['mean_set_text']:.4f}",
            "set_code_num": round(a["mean_set_code"], 3),
            "set_text_num": round(a["mean_set_text"], 4),
            "figure_7a": FIGURE_7A[s],
            "verdict_blocks": "10 of 10",
            "faults": {},
        }
        if s == "10":
            case["ci95"] = [f"{a['ci95'][0]:.3f}", f"{a['ci95'][1]:.3f}"]
        for rule, key in ((None, "gclock"), ("code", "lac_code"), ("text", "lac_text")):
            v = fmt_count(byrule[rule]["misses"])
            if v in shown:
                case["faults"][key] = v
        for key in ("ratio_code", "ratio_text", "diff", "set_code", "set_text", "figure_7a"):
            assert case[key] in shown, f"{s}% {key} {case[key]} is not a claim display value"
        cases.append(case)
    return cases


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = load("claims.json")["claims"]
    analysis = load("results/runs/run-1/analysis.json")
    rows = load("results/runs/run-1/results.json")["rows"]
    data = {"schema": 1, "package_version": "1.0.0",
            "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
            "cases": build_cases(analysis, rows, claims)}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
