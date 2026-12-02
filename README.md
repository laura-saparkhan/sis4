# SIS 4: Simple performance test

A load test of a small local HTTP server (`target.py`), built with Locust.
**Everything runs on `127.0.0.1` on my own machine. Nothing external is load-tested.**

| File | What it is |
|---|---|
| `target.py` | The system under test (modified Week 12 server) |
| `locustfile.py` | The workload model |
| `PREDICTION.md` | Capacity and knee prediction, **written before the first run** |
| `run_all.py` | Runs every load level headless and records the environment |
| `summarize.py` | Builds the results table from Locust's CSVs |
| `results/` | Raw CSVs, `environment.txt`, `summary.md` |
| `REPORT.md` | The write-up: requirement, results, prediction gap, conclusion |
| `AI_APPENDIX.md` | AI-use disclosure |

## Requirements

- Python 3.10+ (tested on 3.13)
- `pip install -r requirements.txt` (Locust 2.47.0)

## Run everything (one command, ~7 minutes)

```bash
python run_all.py
```

This starts `target.py`, runs 50, 100, 150, 200 and 300 users (10 s ramp, then
60 s measured steady state per level), stops the server, and writes
`results/summary.md`. Close other heavy programs first, because the load
generator shares the CPU with the target.

Run only some levels: `python run_all.py 50 200`

## Run by hand (interactive UI)

```bash
# terminal 1
python target.py
# terminal 2
locust -f locustfile.py --host http://127.0.0.1:8000
# open http://localhost:8089
```

## What I changed in the target

| | Practice `target.py` | Mine |
|---|---|---|
| Workers | 5 | **10** |
| `/items`, `/items/<id>` | 0.05 s | 0.05 s |
| `/search` | (n/a) | **0.20 s, deliberately slow** |
| Unknown paths | 200 | 404 (so mistakes show up as errors) |

All endpoints share one pool of 10 workers, so the slow search takes capacity
from the fast endpoints. A slow query on a shared DB pool behaves the same way.

## Test conditions

Recorded automatically in [`results/environment.txt`](results/environment.txt):
machine, OS, Python and Locust versions, load levels, ramp, and duration.
Data volume: none. The target is stateless and returns about 40-byte JSON.
