# Prediction (written BEFORE any load test was run)

Written: 2026-12-01, before the first execution of `run_all.py`.
The file's git history / modification time is the evidence that this came first.

## Inputs (from `target.py` and `locustfile.py`)

| Parameter | Value |
|---|---|
| Workers (pool size) | 10 |
| Service time `/items`, `/items/[id]` | 0.05 s |
| Service time `/search` | 0.20 s |
| Mix | 60 % list, 30 % view, 10 % search |
| Think time | uniform 0.5–1.5 s, mean 1.0 s |

## 1. Server capacity

Mean service time per request, weighted by the mix:

    S = 0.6 × 0.05 + 0.3 × 0.05 + 0.1 × 0.20 = 0.030 + 0.015 + 0.020 = 0.065 s

Capacity = workers / mean service time:

    X_max = 10 / 0.065 ≈ 154 req/s

(If every request were a fast one it would be 200 req/s. The 10 % of searches
take 31 % of the server's time: 0.020 / 0.065.)

## 2. Requests per second from one virtual user

One cycle = think time + response time at low load ≈ 1.0 + 0.065 = 1.065 s

    per user ≈ 1 / 1.065 ≈ 0.94 req/s

## 3. Users at the knee (Little's Law, L = λ × W)

    N* = X_max / per-user rate = 154 × 1.065 ≈ 164 users

## Expected shape at each load level

| Users | Predicted throughput | Predicted p50 | Predicted p95 | Why |
|---|---|---|---|---|
| 50  | ~47 req/s  | ~50 ms | ~200 ms | well below the knee. p95 reaches the /search time because searches are 10 % of requests, more than 5 % |
| 100 | ~94 req/s  | ~50–60 ms | ~200–220 ms | ~61 % utilisation, a little queueing |
| 150 | ~140 req/s | ~70–100 ms | ~250–300 ms | ~91 % utilisation, queueing becomes visible |
| 200 | ~154 req/s (flat) | several hundred ms | ~0.5 s+ | past the knee, throughput capped |
| 300 | ~154 req/s (flat) | ~1 s+ | ~1.5 s+ | far past the knee. Extra users only wait in the queue |

Above the knee, response time should follow R ≈ N / X_max − Z
(e.g. 300 users: 300/154 − 1.0 ≈ 0.95 s mean).

## Expected sources of error (guesses, to check afterwards)

- Measured capacity a bit **below** 154 req/s: HTTP parsing, thread switching,
  `time.sleep` overshoot on Windows, and Locust running on the same CPU.
- Error rate expected to be 0 %. Requests queue instead of failing, because
  there is no timeout in the server and Locust's default timeout is long.
