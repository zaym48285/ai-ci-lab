import json
import sys

MAX_REGRESSION = 0.10  # fail if more than 10% slower


def read_p95(path):
    with open(path) as f:
        return json.load(f)["p95_ms"]


# 1. Read both measurements
baseline = read_p95("perf/baseline.json")
current = read_p95("perf/current.json")

# 2. Fail (exit code 1) if the current p95 is more than 10% worse
if current > baseline * (1 + MAX_REGRESSION):
    change = (current / baseline - 1) * 100
    print(f"Performance regression: p95 {current:.3f} ms vs baseline {baseline:.3f} ms "
          f"({change:+.1f}%, limit +{MAX_REGRESSION:.0%})")
    sys.exit(1)

# 3. Otherwise pass
print("Performance OK")
