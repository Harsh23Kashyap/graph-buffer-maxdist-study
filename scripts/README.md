# scripts

- `common.py`: paths to the shared cache (dataset and trace) and their sha256 values.
- `run_dev_baseline.py`: development-slice baseline (trace lines 400,000 to 409,999), run before the seal.
- `run_eval.py <run>`: sealed evaluation; checks the seal, refuses to overwrite and writes one gzip receipt per simulation.
- `eval_worker.py`: one simulation per process, called by `run_eval.py`.
- `analyze.py <results.json>`: block differences, 95% interval and verdict per PROTOCOL.md.
