# Protocol: does LAC's gain over GCLOCK depend on the MaxDist definition?

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `prt seal`. The evaluation cohort has not been simulated under any policy (see `results/exposure-ledger.md`). Development-slice results exist and are listed in BASELINE_FIDELITY.md.

## Question

On the Figure 7a setting of the LAC paper (AMAZON, Gorder layout, FR-ALL, K = 4), does the fault ratio GCLOCK over LAC change when MaxDist follows the paper's Section 3.4 definition (k minus s) instead of the released code's rule (round(log10(k minus s minus 1)))?

## Hypothesis

Under the Section 3.4 rule, SET = DCF / MaxDist is close to 0 for nearly all pages, so LAC loses its distance signal and its fault ratio over GCLOCK falls toward 1.0. Predicted: ratio under the code rule minus ratio under the Section 3.4 rule is greater than 0.02 at 10% cache.

## Data

- Graph: the authors' Gorder files `amazon_goEdge.txt` and `amazon_goNode.txt` (sha256 in FEASIBILITY.md), 4,096 pages on disk (3,308 edge pages of 1,024 edges, 788 vertex pages of 512 vertices).
- Queries: start vertices from `WorkloadTraceAmazon500K` (graphs-LAC commit ab66d21).

## Evaluation cohort

Rule fixed now: trace lines 0 to 49,999, the paper's own 50,000-query cohort, split into 10 contiguous blocks of 5,000 queries. The development slice (lines 400,000 to 409,999) was used before the seal and is not part of the cohort. Size: the development check gives a block-difference SD of 0.0101 at 1,000-query blocks, so 10,000 queries (10 blocks of 1,000) already give a 95% interval half-width of about 0.007, under half the 0.02 margin. That is the smallest cohort clearing the floor. The paper's 50,000 is used instead because it allows a direct check against Figure 7a and adds about 4 minutes of CPU.

## Methods

`src/lacsim.py` simulates the CSR page layout, the FR-ALL access sequence and both policies as in the released simulator; `scripts/run_eval.py` runs GCLOCK, LAC with the code rule and LAC with the Section 3.4 rule at 5, 10, 20 and 30% cache (12 simulations, deterministic, no random seed is used), each in its own subprocess with a gzip receipt. Faults are counted only after the cache is full, as in the released code.

## Control

GCLOCK with K = 4 on the same layout, trace and cache size, the policy the paper compares against. LAC with the code rule is the reference arm for the hypothesis; the Section 3.4 arm differs only in MaxDist.

## Primary endpoint

D = (GCLOCK faults / LAC-code faults) minus (GCLOCK faults / LAC-text faults) at 10% cache (410 pages), computed per block and averaged over the 10 blocks. Numerical target: D greater than 0.02 with the 95% interval above 0.02.

## Analysis plan

- Independent unit: a block of 5,000 consecutive queries. Blocks share cache state across boundaries, so they are not fully independent; we treat them as approximately independent and say so in the findings.
- Clustering: none beyond blocks.
- Minimum detectable effect: from the development slice, at 80% power and alpha 0.05, about 0.004 at 10 blocks of 5,000.
- Discordant-pair floor: not applicable (paired continuous outcome); we report the count of blocks out of 10 where D is positive.
- Equivalence margin for a tie: 0.02, the reading error of Figure 7a.
- Method: mean of the 10 per-block D values with a t interval (df 9, t = 2.262), in `scripts/analyze.py`.
- Verdicts: supported if the interval lies above 0.02; refuted if it lies below minus 0.02; tie if it lies inside (minus 0.02, 0.02); inconclusive otherwise.
- Seeds: none needed; the simulation has no randomness.

## Secondary measures

- D and its interval at 5, 20 and 30% cache, with the same verdict rule.
- Fault ratio GCLOCK over LAC-code at 4 sizes against the Figure 7a values (1.10, 1.20, 1.38, 1.34), tolerance 0.15 as in BASELINE_FIDELITY.md.
- Mechanism check: mean SET applied at hand passes. Predicted below 0.05 under the Section 3.4 rule and above 0.2 under the code rule at every size. If the Section 3.4 mean is 0.05 or more, the stated mechanism is not the cause of any difference.

## Costs

Estimated under 10 minutes of single-core CPU for 12 simulations (development runs took 0.1 to 11.6 seconds per 10,000 queries). Disk: under 5 MB of results and receipts. Cap: 2 hours of CPU; past that the run is stopped and reported as incomplete.

## Rerun tolerance

The simulation is deterministic. A clean rerun must reproduce every fault count exactly; any difference is a defect to explain before results are reported.

## Failure handling

A failed simulation keeps its receipt and is recorded in `progress.jsonl`; the endpoint is reported as missing for that size, not imputed. Fixes go in `AMENDMENT-<n>.md` with a new run directory; the first run is never overwritten. If the code-rule ratio misses the Figure 7a tolerance on the evaluation cohort, the primary endpoint is still reported but labelled as resting on an unverified baseline.

## Validation scope

This validates a Python reimplementation against the paper's reported figure, not against the authors' binary (the shipped binary is x86_64 and was not run). It covers one graph (AMAZON), one query type (FR-ALL) and one IO model (faults only, no policy time).

## Unrun

- The sealed evaluation itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_eval.py run-1`
- Cross-check against the C++ simulator on an x86_64 Linux machine: `cd LAC && ./build.sh && ./Lac datasets/amazon_goNode.txt datasets/amazon_goEdge.txt workloads/WorkloadTraceAmazon500K 50000 10 1 2 3 14 6`
- Other graphs, other query types and the Neo4j results.
