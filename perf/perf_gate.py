import json
import os
import sys

# Allowed regression per metric (0.10 = 10% worse). Override with environment variables.
CHECKS = [
    # (json key, label, env var, default)
    ("p95_ms", "p95 latency", "P95_MAX_REGRESSION", 0.10),
    ("p99_ms", "p99 latency", "P99_MAX_REGRESSION", 0.20),
    ("peak_kb", "peak memory", "MEM_MAX_REGRESSION", 0.15),
]


def read(path):
    with open(path) as f:
        return json.load(f)


# 1. Read both measurements
baseline = read("perf/baseline.json")
current = read("perf/current.json")

# 2. Compare every metric against its own limit
failed = False
for key, label, env_var, default in CHECKS:
    limit = float(os.environ.get(env_var, default))
    change = current[key] / baseline[key] - 1
    ok = change <= limit
    print(f"{'OK  ' if ok else 'FAIL'} {label}: {current[key]:.3f} vs baseline "
          f"{baseline[key]:.3f} ({change:+.1%}, limit +{limit:.0%}, {env_var})")
    failed = failed or not ok

# 3. Non-zero exit code makes the pipeline step fail
if failed:
    print("Performance regression")
    sys.exit(1)
print("Performance OK")
