## Aggregated (all endpoints)

| Users | Offered load* (req/s) | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Mean (ms) | Requests | Error rate |
|---|---|---|---|---|---|---|---|---|
| 50 | 47 | 46.8 | 53 | 200 | 210 | 69 | 2776 | 0.00 % |
| 100 | 94 | 93.1 | 54 | 200 | 210 | 70 | 5643 | 0.00 % |
| 150 | 141 | 136.7 | 71 | 220 | 270 | 93 | 8118 | 0.00 % |
| 200 | 188 | 150.1 | 320 | 500 | 610 | 330 | 8927 | 0.00 % |
| 300 | 282 | 152.6 | 950 | 1100 | 1800 | 958 | 9222 | 0.00 % |

*Offered load = users / (think time + service time at zero load) = N / 1.065 s. That is what the users would send if the server never queued. Throughput is what the server actually completed. Percentiles are Locust's (rounded to 2 significant digits above 100 ms), steady state only (stats reset after ramp-up).

## Per endpoint

| Users | Endpoint | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Requests | Errors |
|---|---|---|---|---|---|---|---|
| 50 | GET /items | 27.6 | 53 | 56 | 59 | 1641 | 0 |
| 50 | GET /items/[id] | 14.4 | 53 | 56 | 60 | 857 | 0 |
| 50 | GET /search | 4.7 | 200 | 210 | 210 | 278 | 0 |
| 100 | GET /items | 56.9 | 54 | 63 | 78 | 3447 | 0 |
| 100 | GET /items/[id] | 27.4 | 54 | 65 | 79 | 1659 | 0 |
| 100 | GET /search | 8.9 | 200 | 220 | 240 | 537 | 0 |
| 150 | GET /items | 82.6 | 67 | 150 | 180 | 4902 | 0 |
| 150 | GET /items/[id] | 40.0 | 65 | 140 | 170 | 2374 | 0 |
| 150 | GET /search | 14.2 | 220 | 290 | 330 | 842 | 0 |
| 200 | GET /items | 90.6 | 310 | 440 | 520 | 5390 | 0 |
| 200 | GET /items/[id] | 44.2 | 310 | 450 | 560 | 2628 | 0 |
| 200 | GET /search | 15.3 | 470 | 600 | 670 | 909 | 0 |
| 300 | GET /items | 91.4 | 940 | 1100 | 1800 | 5522 | 0 |
| 300 | GET /items/[id] | 46.5 | 940 | 1100 | 1700 | 2811 | 0 |
| 300 | GET /search | 14.7 | 1100 | 1200 | 1900 | 889 | 0 |
