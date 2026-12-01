# Substance

## What an expert learns

LAC's 1.213 fault ratio over GCLOCK at 10% cache on AMAZON reproduces only with the released code's logarithmic MaxDist; the k minus s definition written in Section 3.4 drops it to 1.015, because the scaled distance SET then averages about 0.001.

## Strongest objection

Section 3.4 may be shorthand that the authors never meant to be implemented literally, so this measures a reading of the text rather than a flaw in LAC. The answer is limited: the result shows only that the written definition and the released code give different policies with different gains, checked on 1 graph, 1 query type and a Python port that was not compared against the C++ binary.

## Auditor verdict

Accept. All 12 claims in claims.json resolve to values in results/runs/run-1 or results/rerun.json, the rerun matched 12 of 12 configurations, and the independent validator passed 152 of 152 checks. The strongest objection is stated, not answered, and the site and email both say so.
