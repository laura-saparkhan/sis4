"""
summarize.py - build the results table directly from Locust's CSV files.

    python summarize.py

Reads results/u*_stats.csv and writes results/summary.md.
Each number comes from one Locust run. Percentiles are NOT averaged
across runs or endpoints. The "Aggregated" row is Locust's own percentile
over all requests in that run.
"""
import csv
from pathlib import Path

RESULTS = Path(__file__).resolve().parent / "results"
THINK = 1.0            # mean think time, seconds
S_MEAN = 0.065         # mean service time from PREDICTION.md, seconds


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def fmt_ms(v):
    return f"{float(v):.0f}" if v not in ("", "N/A") else "n/a"


def main():
    files = sorted(RESULTS.glob("u*_stats.csv"))
    if not files:
        raise SystemExit("no results/u*_stats.csv - run run_all.py first")

    out = ["## Aggregated (all endpoints)", "",
           "| Users | Offered load* (req/s) | Throughput (req/s) | p50 (ms) "
           "| p95 (ms) | p99 (ms) | Mean (ms) | Requests | Error rate |",
           "|---|---|---|---|---|---|---|---|---|"]
    per_ep = ["## Per endpoint", "",
              "| Users | Endpoint | Throughput (req/s) | p50 (ms) | p95 (ms) "
              "| p99 (ms) | Requests | Errors |",
              "|---|---|---|---|---|---|---|---|"]

    for f in files:
        users = int(f.name[1:4])
        offered = users / (THINK + S_MEAN)
        for r in rows(f):
            n = int(r["Request Count"])
            fails = int(r["Failure Count"])
            err = 100.0 * fails / n if n else 0.0
            if r["Name"] == "Aggregated":
                out.append(
                    f"| {users} | {offered:.0f} | {float(r['Requests/s']):.1f} "
                    f"| {fmt_ms(r['50%'])} | {fmt_ms(r['95%'])} "
                    f"| {fmt_ms(r['99%'])} "
                    f"| {float(r['Average Response Time']):.0f} "
                    f"| {n} | {err:.2f} % |")
            else:
                per_ep.append(
                    f"| {users} | {r['Name']} | {float(r['Requests/s']):.1f} "
                    f"| {fmt_ms(r['50%'])} | {fmt_ms(r['95%'])} "
                    f"| {fmt_ms(r['99%'])} | {n} | {fails} |")

    note = ["", "*Offered load = users / (think time + service time at zero "
            "load) = N / 1.065 s. That is what the users would send if the "
            "server never queued. Throughput is what the server actually "
            "completed. Percentiles are Locust's (rounded to 2 significant "
            "digits above 100 ms), steady state only (stats reset after ramp-up).", ""]
    text = "\n".join(out + note + per_ep) + "\n"
    (RESULTS / "summary.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
