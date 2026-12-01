# validate

Written apart from the producer; imports nothing from `src/` or `scripts/`.

- `validate_run.py <run>`: recomputes the endpoint from raw outputs and constants in PROTOCOL.md, plants 6 corruptions and writes `results/<run>-validation.json` (refuses to overwrite).
- `compare_rerun.py <run-a> <run-b>`: compares fault counts, per-block counts, capacity, MaxDist and mean SET between two runs and prints JSON.
