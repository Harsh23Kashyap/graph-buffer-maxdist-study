# Gap

## Demonstrated

The paper (Korkmaz, Özsu, Daudjee, PVLDB 18(9), 2025) shows in simulation that LAC, a GCLOCK variant whose counters grow less and decay faster for pages far from other cached pages on disk, causes fewer page faults than GCLOCK on five graphs. The reproduced result is Figure 7a: FR-ALL on the Gorder-ordered AMAZON graph, 50,000 queries from a released trace, K = 4, 4 KB pages, cache sizes 5 to 30% of the pages on disk, improvement about 1.10, 1.20, 1.38 and 1.34 (read by eye). Assumptions: read-only graph, CSR layout, a locality-preserving vertex order (Gorder), and latency taken as faults times a fixed IO cost.

## Reproducible here

Yes, in full for this figure. The released trace and the authors' Gorder files for AMAZON were fetched (sha256 recorded in FEASIBILITY.md). The simulator is reimplemented in Python because the C++ code has no license. Fault counts do not depend on the machine.

## Weakness

The paper's normalising constant MaxDist is defined in Section 3.4 as k minus s (pages on disk minus cache pages, about 3,000 to 3,900 for AMAZON), but Section 5.1.2 and the released code use round(log10(k minus s minus 1)), which is 3 or 4 for AMAZON. With MaxDist near 4, any page whose nearest cached neighbour is 4 or more pages away gets SET = 1, the largest decay, so the policy acts close to a binary near or far rule. The paper does not report results under its own Section 3.4 definition, so it is not shown which constant the gain depends on.

## Prior work

The paper itself discusses the gap between the theoretical and practical maximum distance (Section 5.1.2, 438 against 180,000 on SOC-LJ at 10%) and gives the log10 rule as the setting used, but reports no comparison of the two. No later work was searched (quick depth). The closest related paper met in the reading is GRASP (Faldu et al., HPCA 2020), discussed in Section 5.3.2, which uses degree-based placement rather than disk distance.

## Outcomes

- Useful: the fault ratio GCLOCK over LAC under the Section 3.4 MaxDist differs from the ratio under the code's MaxDist by more than the equivalence margin in PROTOCOL.md, in either direction. That tells a reader which definition the reported gain needs.
- Tie: the two ratios are within the equivalence margin at every tested cache size; the definition does not matter for this figure.
- Failure: the baseline does not reproduce the ordering, or the Section 3.4 variant cannot be run within the cost cap.
