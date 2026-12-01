# Exposure ledger

What was looked at before the seal, so later readers can judge how much the protocol was shaped by data.

| When | Data | Configurations seen | Used for |
|---|---|---|---|
| 2026-12-01 | Trace lines 400,000 to 409,999 (development slice, 10,000 queries) | GCLOCK and LAC with code MaxDist at 5, 10, 20, 30%; LAC with Section 3.4 MaxDist at 5 and 10% | Baseline fidelity; discriminating-power check |
| never | Trace lines 0 to 49,999 (evaluation cohort) | none | Sealed run only |

Note: the hypothesis direction in IDEAS.md was reasoned from the paper's Section 5.1.2 distance figures, but IDEAS.md was saved in the same step that first displayed the 5% development row for the Section 3.4 variant (ratio 1.008). The development rows for that variant were therefore visible when the hypothesis was written. The evaluation cohort has not been simulated under any policy.
