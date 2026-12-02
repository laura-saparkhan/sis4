"""
run_all.py - run the whole SIS 4 load test reproducibly.

    python run_all.py              # all levels: 50 100 150 200 300 users
    python run_all.py 50 200       # only the levels you list

For each load level it:
  * runs Locust headless with spawn rate = users / 10 (ramp takes ~10 s),
  * resets statistics once ramp-up finishes (--reset-stats), so the numbers
    describe the steady state only,
  * measures for STEADY_SECONDS after the ramp,
  * writes results/u<users>_stats.csv, _stats_history.csv, _failures.csv.
It starts target.py itself (localhost only) and stops it at the end, records
the machine in results/environment.txt, then calls summarize.py.
"""
import platform
import socket
import subprocess
import sys
import time
from pathlib import Path

LEVELS = [50, 100, 150, 200, 300]
RAMP_SECONDS = 10
STEADY_SECONDS = 60
HOST = "http://127.0.0.1:8000"
HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"


def wait_for_port(port, timeout=10):
    end = time.time() + timeout
    while time.time() < end:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                return
        except OSError:
            time.sleep(0.2)
    raise RuntimeError(f"target did not start on port {port}")


def record_environment(levels):
    import locust
    lines = [
        f"date:            {time.strftime('%Y-%m-%d %H:%M:%S %z')}",
        f"os:              {platform.platform()}",
        f"cpu:             {platform.processor()}",
        f"logical cpus:    {__import__('os').cpu_count()}",
        f"python:          {platform.python_version()}",
        f"locust:          {locust.__version__}",
        f"target:          target.py on {HOST} (same machine as Locust)",
        f"load levels:     {levels} users",
        f"ramp:            {RAMP_SECONDS} s (spawn rate = users / {RAMP_SECONDS})",
        f"steady duration: {STEADY_SECONDS} s per level, stats reset after ramp",
        "data volume:     none - the target is stateless, responses ~40 bytes",
    ]
    if sys.platform == "win32":
        try:
            ram = subprocess.run(
                ["powershell", "-NoProfile", "-Command",
                 "[math]::Round((Get-CimInstance Win32_ComputerSystem)"
                 ".TotalPhysicalMemory/1GB,1)"],
                capture_output=True, text=True, timeout=30).stdout.strip()
            cpu = subprocess.run(
                ["powershell", "-NoProfile", "-Command",
                 "(Get-CimInstance Win32_Processor).Name"],
                capture_output=True, text=True, timeout=30).stdout.strip()
            lines.insert(2, f"cpu model:       {cpu}")
            lines.insert(3, f"ram:             {ram} GB")
        except Exception:
            pass
    (RESULTS / "environment.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def main():
    levels = [int(a) for a in sys.argv[1:]] or LEVELS
    RESULTS.mkdir(exist_ok=True)
    record_environment(levels)

    server = subprocess.Popen([sys.executable, str(HERE / "target.py")])
    try:
        wait_for_port(8000)
        for users in levels:
            spawn = max(1, users // RAMP_SECONDS)
            print(f"\n=== {users} users, spawn rate {spawn}/s ===", flush=True)
            subprocess.run([
                sys.executable, "-m", "locust",
                "-f", str(HERE / "locustfile.py"),
                "--host", HOST,
                "--headless",
                "--users", str(users),
                "--spawn-rate", str(spawn),
                "--run-time", f"{RAMP_SECONDS + STEADY_SECONDS}s",
                "--reset-stats",
                "--only-summary",
                "--csv", str(RESULTS / f"u{users:03d}"),
            ], check=False)
            time.sleep(5)   # let the server's queue drain between levels
    finally:
        server.terminate()
        server.wait()

    subprocess.run([sys.executable, str(HERE / "summarize.py")], check=False)


if __name__ == "__main__":
    main()
