# Findings: LAC's gain over GCLOCK depends on how MaxDist is defined

Paper: Korkmaz, Özsu, Daudjee, "LAC", PVLDB 18(9), 2025 (https://cs.uwaterloo.ca/~kdaudjee/LAC.pdf). Setting: Figure 7a, AMAZON graph in Gorder layout, FR-ALL queries, K = 4, 4,096 pages on disk, the first 50,000 queries of the released trace in 10 blocks of 5,000. Evidence label: actual local execution, confirmed by a clean rerun with identical fault counts in 12 of 12 configurations.

## Primary result

At 10% cache (410 pages), the fault ratio GCLOCK over LAC is 1.213 when MaxDist follows the released code (round(log10(k minus s minus 1))) and 1.015 when it follows the Section 3.4 text (k minus s). The difference D is 0.199, 95% interval 0.195 to 0.203, against a preregistered margin of 0.02. D was positive in 10 of 10 blocks. Verdict under the sealed protocol: supported.

Fault counts at 10% over 50,000 queries: GCLOCK 121,921, LAC with the code rule 100,479, LAC with the Section 3.4 rule 120,172.

## Control

GCLOCK with K = 4 on the same layout, trace and cache size. Our GCLOCK over LAC-code ratios are 1.119, 1.213, 1.399 and 1.352 at 5, 10, 20 and 30% cache, against about 1.10, 1.20, 1.38 and 1.34 read by eye from Figure 7a. All 4 of 4 are inside the 0.15 tolerance fixed before the run, so our simulator reproduces the published result with the code rule.

## Other cache sizes

D at 5, 20 and 30% cache is 0.109, 0.384 and 0.354. Each 95% interval lies above 0.02 and D was positive in 10 of 10 blocks at every size. Under the Section 3.4 rule the ratio is 1.010, 1.015, 1.015 and 0.997 at 5, 10, 20 and 30%. At 30%, LAC with that rule has 63,703 faults against 63,521 for GCLOCK.

## Mechanism

With MaxDist = k minus s, the scaled distance SET = DCF / MaxDist is near 0 for almost every page, so LAC loses its distance signal and behaves close to GCLOCK. Mean SET at hand passes was 0.0024, 0.0013, 0.0008 and 0.0007 under the Section 3.4 rule (all below the predicted 0.05) and 0.423, 0.366, 0.334 and 0.422 under the code rule (all above the predicted 0.2), at 5, 10, 20 and 30% cache.

## How to read this

This is a difference in setup, not an error in the paper's figure. The figure reproduces with the definition in the released code. The definition written in Section 3.4, taken literally, gives a gain of 1.0% to 1.5% at 3 of 4 sizes and none at 30%. A reader who implements LAC from the text alone would likely not see the reported gain. The text may intend a scaled or logarithmic form that we read too literally.

## What failed

Nothing in the sealed run failed: 12 of 12 simulations exited 0. The validator passed 152 of 152 checks on run-1 and rejected 6 of 6 planted corruptions. No amendment was needed.

## Limits

- This is a Python reimplementation checked against the paper's figure, not against the authors' C++ binary, which is x86_64 and was not run.
- One graph (AMAZON), one query type (FR-ALL), one IO model (page faults only, no policy time).
- The 10 blocks share cache state across their boundaries, so the interval treats them as approximately independent.
- Figure 7a values were read by eye from a bar chart, with about 0.02 reading error.
- The cache size in pages for 5, 20 and 30% (205, 820, 1,229) follows ceil(pct x 4,096), a rule inferred from the code because PROTOCOL.md fixes only the 410 pages at 10%.
- Before the clean rerun, existing __pycache__ folders were not deleted, so timestamp-checked bytecode may have been read.
- We did not search for prior reports of this discrepancy.

## Unrun

- Cross-check against the C++ simulator on an x86_64 Linux machine: `cd LAC && ./build.sh && ./Lac datasets/amazon_goNode.txt datasets/amazon_goEdge.txt workloads/WorkloadTraceAmazon500K 50000 10 1 2 3 14 6`
- Other graphs, other query types and the Neo4j results.
