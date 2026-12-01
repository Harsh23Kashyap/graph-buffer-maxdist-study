# Ideas

## Candidates

1. MaxDist definition: run LAC with MaxDist = k minus s (paper Section 3.4) against MaxDist = round(log10(k minus s minus 1)) (released code), same trace and layout. Cheap; tests a stated inconsistency.
2. Ordering ablation: replace the Gorder vertex order with a seeded random permutation and measure how much of the gain remains. The paper's Table 4 already reports that ordering dominates, so less new.
3. Distance-blind control: LAC with SET fixed at 0.5 for every page, to separate the effect of weighted counters from the effect of disk distance.
4. Trace position: Figure 7a uses the first 50,000 queries of a 500,000-query trace; measure the ratio on later 50,000-query windows to see how much of the reported number is sampling.

## Novelty check

Not searched (quick depth). Closest paper already met in the reading: the LAC paper itself, Section 5.1.2, which states the practical maximum distance and the log10 setting but gives no result under the Section 3.4 definition. GRASP (Faldu et al., HPCA 2020) is the nearest other policy discussed and does not use disk distance.

## Chosen hypothesis

Candidate 1. Mechanism: under the Section 3.4 MaxDist (about 3,000 or more pages), SET = DCF / MaxDist is close to 0 for nearly every cached page, because most DCF values are small (the paper reports 95% of pages under 15 on SOC-LJ). Hits then add close to 1 and hand passes subtract close to 0, so the hand often completes a full turn and then decrements every page by 1. This removes the distance signal, so the prediction is that the fault ratio GCLOCK over LAC falls toward 1.0 under the Section 3.4 definition while it stays near the Figure 7a values under the code's definition.

Outcomes that can be told apart: (a) the Section 3.4 ratio is lower than the code ratio by more than the margin (hypothesis supported); (b) the two ratios are within the margin (tie: the definition does not matter); (c) the Section 3.4 ratio is higher by more than the margin (hypothesis refuted). Mechanism check: the mean SET applied at hand passes, which should be below 0.05 under the Section 3.4 rule and well above that under the code rule.
