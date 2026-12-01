# Baseline fidelity

Written 2026-12-01 before any baseline run. Results are appended under Verdict after the run.

## Reported

- Source: Figure 7a, page 10 of https://cs.uwaterloo.ca/~kdaudjee/LAC.pdf (PVLDB 18(9), 2025). FR-ALL, AMAZON graph ordered by Gorder, 50,000 queries, K = 4, 4 KB pages (512 vertices or 1,024 edges per page).
- Quantity: improvement of LAC over GCLOCK in simulated latency, computed as page faults times 150 microseconds plus policy time (Section 4.6). The paper says policy time is negligible against IO, so the fault ratio GCLOCK over LAC is the comparable number.
- Values read by eye from the bar chart (no table gives them; reading error about 0.02): 1.10 at 5% cache, 1.20 at 10%, 1.38 at 20%, 1.34 at 30%.
- Ordering claim in the text: LAC beats GCLOCK in all FR-ALL cases.
- The authors release the simulator and traces but no output logs, so there is nothing to replay. This baseline is a fresh run.

## Ours

- Simulator: `src/lacsim.py`, a Python reimplementation of the released C++ simulator (commit ab66d21, unlicensed, read in private only). It ports the CSR page layout, the warm-cache miss counting, the GCLOCK hand, the LAC weighted counters with MaxDist = round(log10(N minus c minus 1)) as the code does, and float32 counters.
- Input: the authors' Gorder files `amazon_goEdge.txt` (sha256 a67a803a...3c37, 3,387,388 edges) and `amazon_goNode.txt` (sha256 2608df07...601a, 403,394 vertices) from the Google Drive folder linked in the repository, plus the released trace `WorkloadTraceAmazon500K`.
- Development slice: trace lines 400,000 to 409,999 (10,000 queries). This is not the paper's cohort (the first 50,000 lines), so the ratios can differ from Figure 7a by query sampling as well as by any porting error.
- Policy time is not measured; we report fault ratios only.
- Known porting deviations: nearest cached page found by binary search over a sorted list rather than a linear scan (tested equal in `tests/test_lacsim.py`); Python rounding through float32 at each step, which should match an SSE float build but was not compared against the C++ binary, because the shipped binary is x86_64 and was not run.

## Tolerance

Fixed before running:

1. Ordering: LAC has fewer faults than GCLOCK at all 4 of 4 cache sizes (5, 10, 20, 30%). Fewer than 4 of 4 is a failed baseline.
2. Size: each ratio GCLOCK over LAC lies within 0.15 of the read-by-eye value (1.10, 1.20, 1.38, 1.34). The band is wide because the slice is 10,000 queries from a different part of the trace and the reference values carry about 0.02 reading error.
3. If 1 holds and 2 fails at one or more sizes, the baseline counts as "ordering reproduced, size not reproduced" and the extension may proceed only on the ordering claim.

## Verdict

Run 2026-12-01, `scripts/run_dev_baseline.py` under `prt heavy`, output `results/dev-baseline/dev-baseline.json`, progress log `results/dev-baseline/progress.jsonl`. Evidence label: actual local execution, development slice only (10,000 queries). Cache sizes in pages out of 4,096 pages on disk: 205, 410, 820, 1,229.

| Cache | GCLOCK faults | LAC faults | Ratio ours | Ratio read from Figure 7a | Gap |
|---|---|---|---|---|---|
| 5% | 28,677 | 25,582 | 1.121 | 1.10 | 0.021 |
| 10% | 24,249 | 20,008 | 1.212 | 1.20 | 0.012 |
| 20% | 17,209 | 12,317 | 1.397 | 1.38 | 0.017 |
| 30% | 11,975 | 8,928 | 1.341 | 1.34 | 0.001 |

Ordering: LAC has fewer faults at 4 of 4 sizes. Size: all 4 gaps are within the 0.15 tolerance and within 0.03 of the read-by-eye values. Verdict: within tolerance. The ordering and the size of the Figure 7a result reproduce on this slice. This is not yet a check on the paper's own 50,000-query cohort; that run is part of the sealed protocol.
