# Paper selection

Checked: 2026-12-01. Speed-first shortlist of 2 candidates (Harsh, 1 Dec), both taken from the publication list on https://cs.uwaterloo.ca/~kdaudjee/. No preliminary review file exists for this professor in the tracker eligibility folder, so nothing was inherited. The professor did not name or offer a paper.

## Candidate 1: Sampling-based Predictive Database Buffer Management

- Venue and year: PVLDB 2025
- Authors: Mohammad Khalaji, Theo Vanderkooy, Runsheng Benson Guo, Khuzaima Daudjee (last author). All four list the Cheriton School of Computer Science, University of Waterloo, on the first page of the PDF.
- Open access: https://cs.uwaterloo.ca/~kdaudjee/Daudjee-BufferMan.pdf (paper text under CC BY-NC-ND 4.0, per the first-page notice)
- Code: https://github.com/serene-lamport/postgresql-test-scripts, commit 600c6a15ce5a68c71bc26f68854488a78b6c59de. No LICENSE file in the repository root (shallow clone, 2026-12-01).
- Data: TPC-H and benchbase workloads generated at run time.
- Feasibility gate:
  - authorship: pass
  - access: pass
  - artifact: fail for this laptop. The README requires building a modified PostgreSQL from source, Java 17 for benchbase, apt packages and Linux cgroups to cap memory.
  - data: pass (generated)
  - compute fit: fail. Primary results are query latency and hit rate on a PostgreSQL server under cgroup memory limits; that is a compile-from-source toolchain plus a wall-clock study.
  - scale: not assessed after the compute fail.
- Result: fails the gate. Substance not scored.

## Candidate 2: Locality-Aware Cache Replacement Policy for Graph Traversals (LAC)

- Venue and year: PVLDB 18(9), 2025, doi:10.14778/3746405.3746413
- Authors: Zeynep Korkmaz, M. Tamer Özsu, Khuzaima Daudjee (last author). All three list University of Waterloo, Waterloo, ON, Canada, on the first page of the PDF.
- Open access: https://cs.uwaterloo.ca/~kdaudjee/LAC.pdf (paper text under CC BY-NC-ND 4.0)
- Code: https://github.com/zeynepsaka/graphs-LAC, commit ab66d21a8d1cdc99d99936653867f707e9f19cd9. No LICENSE file anywhere in the tree (shallow clone, 2026-12-01). It is a 1,092-line C++ page-cache simulator (7 .cpp files, built with one `g++` line). Because there is no license it stays in private/ as a reference, and the reproduction reimplements the policy and the simulator in Python.
- Data: five released query traces in the repository (`workloads/WorkloadTrace*500K`, 6.4 to 7.4 MB each, 500,000 start and end vertex pairs per file). The Gorder-ordered graph files sit in a Google Drive folder linked from `LAC/datasets/README.md`, with no license stated. The raw graphs are public KONECT/SNAP graphs; the AMAZON graph (amazon0505, 0.4M vertices, 3.3M edges per Table 1) is the smallest.
- Feasibility gate:
  - authorship: pass
  - access: pass
  - artifact: pass with conditions. The reference code is unlicensed (private use only), and the reproduction is a Python reimplementation, so the pip-only rule holds for what runs in the package.
  - data: pass with a risk. The released traces are in the repository. The ordered graph is on Google Drive (fetchable with the pip package gdown); if that fetch fails, the fallback is the raw SNAP graph plus a BFS or degree ordering, which changes the layout the policy depends on and must be labeled as a deviation.
  - compute fit: pass. The metric is a page-fault count (the paper computes latency as faults times a fixed 150 microsecond IO cost, Section 4.6), so no wall-clock timing is needed. AMAZON with FR-ALL at 50,000 queries is estimated (not yet measured) at under a million page requests per run, which a Python simulator handles in minutes on a CPU.
  - scale: pass. The paper's AMAZON graph itself fits on this laptop, so no downscaling of the graph is needed; the effect (LAC fewer faults than GCLOCK) is reported at every cache size from 5% to 30% in Figure 7a.
- Substance scores:
  - scientific value: 21 of 30. A clear, checkable claim that layout-aware eviction beats GCLOCK on graph traversals.
  - centrality: 20 of 25. Figure 7 is the paper's main simulation result.
  - headroom: 14 of 20. Open questions are visible from the text: sensitivity to ordering quality (Table 4 shows ordering dominates), the MaxDist choice (paper text gives k minus s, code uses round(log10(k minus s minus 1))), and the FR-HOT and RW cases where the gap shrinks.
  - scale invariance: 13 of 15. Counts do not depend on the machine.
  - application and fit: 8 of 10. Storage and caching on modern hardware matches his stated research interest in storage and infrastructure, and the work is systems building.
  - total: 76 of 100.

## Chosen paper

Chosen paper: Locality-Aware Cache Replacement Policy for Graph Traversals (Korkmaz, Özsu, Daudjee, PVLDB 2025). It was the first of the 2 candidates to pass the feasibility gate. Primary experiment to reproduce: Figure 7a, LAC page-fault improvement over GCLOCK on AMAZON with FR-ALL, 50,000 queries, K = 4, cache sizes 5%, 10%, 20% and 30%. Candidate 1 failed on a PostgreSQL source build and a wall-clock study, so no further candidates were examined.
