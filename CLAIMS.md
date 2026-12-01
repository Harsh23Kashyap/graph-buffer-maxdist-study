# Claims

Every sentence and number that may appear on the site or in the email. Evidence pointers are JSON pointers into files in this package.

## C1

At 10% cache, the fault ratio GCLOCK over LAC is 1.213 with the released code's MaxDist rule and 1.015 with the rule written in Section 3.4.

- Label: actual local execution
- Evidence: `results/runs/run-1/analysis.json#/10/ratio_code`, `results/runs/run-1/analysis.json#/10/ratio_text`

## C2

The difference is 0.199 (95% interval 0.195 to 0.203) against a preregistered margin of 0.02, positive in 10 of 10 blocks of 5,000 queries.

- Label: actual local execution
- Evidence: `results/runs/run-1/analysis.json#/10/diff_mean`, `results/runs/run-1/analysis.json#/10/ci95`, `results/run-1-validation.json`

## C3

With the code rule our GCLOCK over LAC ratios are 1.119, 1.213, 1.399 and 1.352 at 5, 10, 20 and 30% cache, against about 1.10, 1.20, 1.38 and 1.34 read from Figure 7a.

- Label: actual local execution
- Evidence: `results/runs/run-1/analysis.json#/5/ratio_code`, `results/runs/run-1/analysis.json#/10/ratio_code`, `results/runs/run-1/analysis.json#/20/ratio_code`, `results/runs/run-1/analysis.json#/30/ratio_code`, `BASELINE_FIDELITY.md`

## C4

With the Section 3.4 rule the ratio is 1.010, 1.015, 1.015 and 0.997 at 5, 10, 20 and 30% cache.

- Label: actual local execution
- Evidence: `results/runs/run-1/analysis.json#/5/ratio_text`, `results/runs/run-1/analysis.json#/10/ratio_text`, `results/runs/run-1/analysis.json#/20/ratio_text`, `results/runs/run-1/analysis.json#/30/ratio_text`

## C5

D at 5, 20 and 30% cache is 0.109, 0.384 and 0.354, each interval above 0.02.

- Label: actual local execution
- Evidence: `results/runs/run-1/analysis.json#/5/diff_mean`, `results/runs/run-1/analysis.json#/20/diff_mean`, `results/runs/run-1/analysis.json#/30/diff_mean`

## C6

Mean SET at hand passes is 0.0024, 0.0013, 0.0008 and 0.0007 under the Section 3.4 rule and 0.423, 0.366, 0.334 and 0.422 under the code rule.

- Label: actual local execution
- Evidence: `results/runs/run-1/analysis.json#/5/mean_set_text`, `results/runs/run-1/analysis.json#/10/mean_set_text`, `results/runs/run-1/analysis.json#/20/mean_set_text`, `results/runs/run-1/analysis.json#/30/mean_set_text`, `results/runs/run-1/analysis.json#/5/mean_set_code`, `results/runs/run-1/analysis.json#/30/mean_set_code`

## C7

Fault counts at 10% cache over 50,000 queries: GCLOCK 121,921, LAC with the code rule 100,479, LAC with the Section 3.4 rule 120,172.

- Label: actual local execution
- Evidence: `results/runs/run-1/results.json#/rows/3/misses`, `results/runs/run-1/results.json#/rows/4/misses`, `results/runs/run-1/results.json#/rows/5/misses`

## C8

At 30% cache, LAC with the Section 3.4 rule has 63,703 faults against 63,521 for GCLOCK.

- Label: actual local execution
- Evidence: `results/runs/run-1/results.json#/rows/11/misses`, `results/runs/run-1/results.json#/rows/9/misses`

## C9

A clean rerun reproduced every fault count exactly in 12 of 12 configurations.

- Label: clean rerun
- Evidence: `results/rerun.json#/matched`, `results/rerun.json#/configurations_compared`

## C10

An independent validator passed 152 of 152 checks on the run and rejected 6 of 6 planted corruptions.

- Label: separately implemented local validation
- Evidence: `results/run-1-validation.json`

## C11

This is a Python reimplementation checked against the paper's figure, not against the authors' C++ binary, on one graph (AMAZON), one query type (FR-ALL) and page faults only.

- Label: actual local execution
- Evidence: `PROTOCOL.md`, `FEASIBILITY.md`

## C12

Cross-checking against the C++ simulator, other graphs, other query types and the Neo4j results are unrun.

- Label: unrun
- Evidence: `PROTOCOL.md`

