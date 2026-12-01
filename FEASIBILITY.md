# Feasibility

Checked 2026-12-01 on this laptop (Apple silicon, macOS 25.6).

## Tools

- uv 0.11.31 (Homebrew), CPython 3.13.14 picked by uv.
- Python packages pinned in `environment/pyproject.toml` and locked in `environment/uv.lock`: numpy 2.3.5, pytest 8.4.2, gdown 5.2.0 (used only to fetch the dataset).
- No compiler, no Docker, no GPU. The authors' prebuilt binary `LAC/Lac` was not run.

## Install commands used

```
cd environment
uv lock
uv sync
```

## Inputs

| Input | Source | Revision | sha256 |
|---|---|---|---|
| `amazon_goEdge.txt` (3,387,388 lines) | Google Drive folder linked from `LAC/datasets/README.md` of https://github.com/zeynepsaka/graphs-LAC, file id 1RlYseFgENuDSd8flWbTsTUeTdKQ1uP2t | file dated 2024-09-25 | a67a803a68cc8155be66f74246b4fba91974922984616eac2c73051e4eeb3c37 |
| `amazon_goNode.txt` (403,394 lines) | same folder, file id 117tm4tVfKXRK9HAvHChKMF4HR6I3EGQL | file dated 2024-09-25 | 2608df0718575b21cb280a3dd99e0ccd1b630c08371a254d3065d05521f2601a |
| `WorkloadTraceAmazon500K` | https://github.com/zeynepsaka/graphs-LAC | ab66d21a8d1cdc99d99936653867f707e9f19cd9 | recorded in each run receipt |

The graph files are 47 MB together and live in the shared cache (`cache/datasets/lac-gorder/`), not in the package. No license is stated for them or for the code, so neither is copied into public files.

## Preflight

- `pytest tests` passed 9 of 9 (bisect distance equals a linear scan on 900 random states, warm-cache miss counting, eviction choice, MaxDist rules, analysis verdicts, seal and overwrite refusal).
- Development baseline: 10 simulations on 10,000 queries, each 0.1 to 11.6 seconds after a one-time graph load. The Section 3.4 MaxDist variant is the slowest because the clock hand often completes a full turn before evicting.
- Estimated sealed run: 12 simulations on 50,000 queries, about 5 times the development cost, under 10 minutes in total (estimate, not measured).
