# Environment

Setup on a fresh machine with uv installed:

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

Data: download `amazon_goEdge.txt` and `amazon_goNode.txt` from the Google Drive folder linked in `LAC/datasets/README.md` of https://github.com/zeynepsaka/graphs-LAC (for example `.venv/bin/gdown 1RlYseFgENuDSd8flWbTsTUeTdKQ1uP2t -O amazon_goEdge.txt`), place them in `cache/datasets/lac-gorder/`, and check the sha256 values in FEASIBILITY.md. Clone the repository at commit ab66d21 into `cache/repos/graphs-LAC` for the query trace. `scripts/common.py` holds the paths.

Run the sealed evaluation (heavy jobs go through the toolkit lock):

```
cd toolkit && python3 -m prt heavy -- <package>/environment/.venv/bin/python <package>/scripts/run_eval.py run-1
<package>/environment/.venv/bin/python <package>/scripts/analyze.py <package>/results/runs/run-1/results.json
```
