# LAC's gain over GCLOCK and the MaxDist definition

[Open the interactive study](https://harsh23kashyap.github.io/graph-buffer-maxdist-study/)

An independent study of "LAC" by Korkmaz, Özsu and Daudjee (PVLDB 18(9), 2025, https://cs.uwaterloo.ca/~kdaudjee/LAC.pdf), a buffer replacement policy for graph workloads that weights GCLOCK's counters by how far each cached page sits on disk from its nearest cached neighbour.

## Question

Section 3.4 of the paper defines MaxDist as k minus s. The released simulator uses round(log10(k minus s minus 1)). Does the Figure 7a gain over GCLOCK depend on which one is used?

## Finding

At 10% cache (410 of 4,096 pages), on the first 50,000 queries of the released AMAZON FR-ALL trace in 10 blocks of 5,000, the fault ratio GCLOCK over LAC is 1.213 with the code's rule and 1.015 with the Section 3.4 rule. The difference is 0.199 (95% interval 0.195 to 0.203) against a preregistered margin of 0.02, positive in 10 of 10 blocks.

Control: GCLOCK with K = 4 on the same layout, trace and cache size. With the code rule our ratios are 1.119, 1.213, 1.399 and 1.352 at 5, 10, 20 and 30% cache, against about 1.10, 1.20, 1.38 and 1.34 read by eye from Figure 7a. All 4 of 4 sit inside the 0.15 tolerance fixed before the run.

Main limit: this is a Python reimplementation checked against the paper's figure, not against the authors' C++ binary, on one graph (AMAZON), one query type (FR-ALL) and page faults only. This is a difference in setup between the text and the code, not an error in the figure.

## Reproduced, extended, applied

- Reproduced: Figure 7a's GCLOCK over LAC ratios at 4 cache sizes with the released code's MaxDist rule (`results/runs/run-1/analysis.json`).
- Extended and measured: the same runs with the Section 3.4 rule, plus mean scaled distance (SET) at hand passes as the mechanism check (0.0024, 0.0013, 0.0008 and 0.0007 under the Section 3.4 rule; 0.423, 0.366, 0.334 and 0.422 under the code rule).
- Application (`website/`): a cache-size bench with an evidence sheet, a SET dial with both rules, a compare picker and a JSON export with provenance.

## Install and run

Python setup, data download and the sealed run are in `environment/README.md`. From this folder, with the toolkit at `../../toolkit`:

```
cd environment && uv sync --frozen && .venv/bin/python -m pytest -q ../tests
PYTHONPATH=../../toolkit python3 -B -m prt check-seal .
python3 -B validate/compare_rerun.py run-1 run-2
cd website && npm ci && npm run build && npm run check && npm run preview
```

The validator (`validate/validate_run.py <run>`) refuses to overwrite its output, so run it only on a new run directory.

## Evidence labels

- Run-1 results: actual local execution.
- Run-2: clean rerun, identical fault counts in 12 of 12 configurations.
- Validator: separately implemented local validation, 152 of 152 checks and 6 of 6 planted corruptions rejected.
- Site: locally QA checked, 39 of 39 checks.
- C++ cross-check, other graphs and query types, Neo4j results: unrun.

## Other limits

- The 10 blocks share cache state, so the interval treats them as approximately independent.
- Figure 7a values were read by eye, with about 0.02 reading error.
- Cache sizes at 5, 20 and 30% (205, 820, 1,229 pages) follow ceil(pct x 4,096), inferred from the code.

## Licenses and credits

Our code is MIT (`LICENSE`). The paper is CC BY-NC-ND 4.0 and is not copied here. The reference simulator (https://github.com/zeynepsaka/graphs-LAC, commit ab66d21) and the ordered datasets state no license, so neither is redistributed. See `DATA_AND_LICENSES.md` and `THIRD_PARTY_NOTICES.md`.

Built by Harsh Kashyap.

An independent study of LAC (PVLDB 2025); not affiliated with or endorsed by its authors.
