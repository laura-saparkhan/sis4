# SIS 4 report: Load test of a local shop API

## 1. Target

`target.py`, a stdlib Python HTTP server on `127.0.0.1:8000`, modified from the
Week 12 practice server:

- **10 workers** (was 5). One semaphore stands in for a shared connection pool.
- `/items` and `/items/<id>` take **50 ms**. `/search` takes **200 ms** (deliberately slow).
- All endpoints share the same 10 workers.

## 2. Workload model

| Operation | Share | Service time |
|---|---|---|
| `GET /items` (browse) | 60 % | 50 ms |
| `GET /items/[id]` (product page) | 30 % | 50 ms |
| `GET /search?q=…` | 10 % | 200 ms |

Think time is uniform between 0.5 and 1.5 s (mean 1.0 s).
**Where the mix came from:** I assumed it. There are no analytics for this toy
system. Browsing usually dominates search on shop sites, so I gave search 10 %.
The measured mix matched the model (for example at 300 users: 59.9 / 30.5 / 9.6 %).

## 3. Performance requirement

> With **150 concurrent users** on the **mixed browse/view/search workload above**:
> p95 under **300 ms**, p99 under **500 ms**, error rate under **1 %**,
> sustained for **60 s**, on **a single Windows 11 laptop (i7-13620H, 16 GB),
> with Locust and the target on the same machine**, with **no stored data (stateless
> target, ~40-byte responses)**.

**Verdict: PASS at 150 users** (p95 220 ms, p99 270 ms, 0 % errors).
**It would FAIL at 200 users** (p95 500 ms, p99 610 ms).

## 4. Test conditions

From [`results/environment.txt`](results/environment.txt): Windows 11 (10.0.26300),
Intel i7-13620H (16 logical CPUs), 15.6 GB RAM, Python 3.13.12, Locust 2.47.0.
Five load levels: 50, 100, 150, 200 and 300 users. Each level had a 10 s ramp, then
statistics were reset, then there were **60 s of measured steady state**.
Each level was a separate run, with a 5 s pause between levels.
To reproduce, run `python run_all.py`.

## 5. Prediction (written before the run, see [`PREDICTION.md`](PREDICTION.md))

- Mean service time: 0.6·50 + 0.3·50 + 0.1·200 = **65 ms**
- Capacity: 10 / 0.065 = **154 req/s**
- Per user: 1 / (1.0 + 0.065) = **0.94 req/s**
- Knee: 154 × 1.065 ≈ **164 users**

## 6. Results

Throughput is what the server completed. Offered load is what the users would
have sent if nothing queued (N / 1.065 s). Percentiles are Locust's, computed
from one run each and never averaged. Locust rounds values above 100 ms to two
significant figures.

| Users | Offered load (req/s) | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Mean (ms) | Error rate |
|---|---|---|---|---|---|---|---|
| 50  | 47  | 46.8  | 53  | 200  | 210  | 69  | 0 % |
| 100 | 94  | 93.1  | 54  | 200  | 210  | 70  | 0 % |
| 150 | 141 | 136.7 | 71  | 220  | 270  | 93  | 0 % |
| 200 | 188 | **150.1** | 320 | 500 | 610 | 330 | 0 % |
| 300 | 282 | **152.6** | 950 | 1100 | 1800 | 958 | 0 % |

Per-endpoint numbers are in [`results/summary.md`](results/summary.md). Raw
CSVs are in `results/u*_stats.csv`.

### Reading the numbers

- **Below the knee (50–100 users)**, throughput tracks offered load almost exactly
  (46.8 vs 47, 93.1 vs 94), and p50 stays close to the 50 ms service time
  (53–54 ms).
- **The aggregated p95 of 200 ms at low load is not a problem with the fast
  endpoints.** Searches are 10 % of requests, which is more than 5 %, so the 95th
  percentile falls in the search requests. The fast endpoints alone have
  p95 = 56 ms at 50 users. A single aggregated percentile hides this, which is a
  reason to write requirements per operation.
- **The knee is between 150 and 200 users.** Going from 150 to 200 users (+33 %)
  added only 10 % throughput (136.7 → 150.1), while p50 rose 4.5× (71 → 320 ms).
  Going from 200 to 300 users (+50 %) added only 1.7 % throughput, while p50
  tripled. Throughput is flat at about 150–153 req/s.
- **Above the knee, the extra users just wait in the queue.** The measured mean
  response time is consistent with Little's Law, R = N/X − Z. (This is a
  consistency check, not an independent prediction, because it uses the
  measured throughput X.)
  At 200 users: 200/150.1 − 1.0 = 0.332 s, and the measured mean was 330 ms.
  At 300 users: 300/152.6 − 1.0 = 0.966 s, and the measured mean was 958 ms.
- **Above the knee, the fast endpoints become slow as well.** At 300 users,
  `/items` p50 = 940 ms for 50 ms of real work. It spends about 890 ms waiting
  for a worker.
- **Errors stayed at 0 %**, because the server queues requests without limit and
  never rejects any. A real system would start timing out at that point, which
  makes this a worse failure mode, not a better one.

## 7. Prediction vs measurement

| | Predicted | Measured | Gap |
|---|---|---|---|
| Capacity | 154 req/s | 152.6 req/s (300 users) | −0.8 % |
| Per-user rate (low load) | 0.94 req/s | 46.75 / 50 = 0.935 | −0.4 % |
| Knee | ~164 users | between 150 and 200 | consistent |
| Throughput at 150 users | ~140 | 136.7 | −2.3 % |
| p95 at 150 users | 250–300 ms | 220 ms | overestimated |
| p95 at 300 users | 1.5 s+ | 1.1 s | overestimated |

**Why the measured capacity is slightly below the theoretical one.** Each
request holds a worker for longer than its `time.sleep`. Inside the semaphore
it also writes the HTTP response. `time.sleep` overshoots slightly on Windows,
and thread scheduling adds delay for the threads of 300 open connections. Locust
also shares the same CPU. Together these effects cost about 0.5 ms per request:
the effective service time is 10 workers / 152.6 req/s = 65.5 ms instead of 65 ms.

**Why throughput at 150 users was lower than "users × 0.94".** I assumed a
response time of 65 ms, but at about 90 % utilisation queueing raised the mean to
93 ms. Little's Law with the measured R gives 150 / 1.093 = 137.2 req/s, close
to the measured 136.7. The prediction used a low-load response time in a region
that is no longer low load.

**Why I overestimated p95.** I expected p95 to spread far from p50
above the knee, as in an open system where arrivals are random. This test is a
closed system with a fixed number of users. Every request waits behind roughly
the same queue length, so most response times cluster together: at 300 users,
p50 was 950 ms and p95 was 1100 ms.

**But a real tail exists beyond p95.** At 300 users, p99 is 1800 ms (1.9× the
median), p99.9 is 2100 ms, and the slowest request took 3001 ms. At 200 users,
p99 is 610 ms, also about 1.9× the median. The history files show that this is
**not** a ramp-up effect. In `results/u300_stats_history.csv` the percentiles
are cumulative since the stats reset. p99 stays at 1800 ms while the request
count grows from about 1,000 to 9,222, so slow requests kept happening at a
steady rate. The 3001 ms maximum appeared about 25 s into the measured
period, when all users were already connected.

My hypothesis, which I have not yet verified: Python's `threading.Semaphore`
is not first-in-first-out. When a worker is released, a newly arrived
request can take it before a request that has been waiting longer, so some
unlucky requests lose the race several times in a row. To test it, I would
replace the semaphore with a FIFO queue of worker tokens and rerun the
300-user level. If the hypothesis is right, p99 should move much closer to
p95.

## 8. Conclusion

**The knee is between 150 and 200 users, at about 152 req/s.** The 150-user
requirement passes, with p95 at 220 ms against a 300 ms limit. The headroom is
small: throughput is already about 90 % of the measured maximum (136.7 / 152.6),
and p95 rose 10 % from 100 to 150 users.

If this were a real system, I would investigate next:

1. **The search endpoint.** It is 10 % of requests but uses 31 % of worker time
   (20 of 65 ms). Making it as fast as the others (an index or a cache) would
   raise capacity from 154 to 200 req/s, about 30 % more, without new hardware.
   Isolating it in its own pool would stop it slowing down browsing.
2. **What the 10 "workers" really are.** In a real system they might be a DB
   connection pool or a thread pool. Raising the number only helps if the
   resource behind them (DB CPU, disk) is not already saturated, so I would
   measure that resource first.
3. **Queue limits and timeouts.** The current server accepts unlimited queueing
   and shows 0 % errors while the median user waits about 1 s, and the slowest
   waits 3 s. I would add a request timeout or
   load shedding, so that overload produces fast errors instead of hiding as
   slow requests.
4. **The p99 tail.** Test the unfair-semaphore hypothesis from section 7 (FIFO
   worker queue, rerun at 300 users).
5. **Measurement quality.** I would run Locust on a separate machine, repeat each
   level 3 times to see run-to-run variation, and test levels between 150 and
   200 to locate the knee more precisely.
