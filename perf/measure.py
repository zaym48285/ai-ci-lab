import gc
import json
import sys
import time

from app.orders import parse_orders

SAMPLE = [f"{i},item{i},{i % 5 + 1},{i * 0.5 + 1}" for i in range(5000)]
RUNS = 200

# Warm-up: a few untimed calls so caches are hot, then clean up garbage first.
# This only cuts noise; the 200 timed runs below are unchanged.
for _ in range(10):
    parse_orders(SAMPLE)
gc.collect()

# 1. Time parse_orders(SAMPLE) 200 times, in milliseconds
times = []
for _ in range(RUNS):
    start = time.perf_counter()
    parse_orders(SAMPLE)
    times.append((time.perf_counter() - start) * 1000)

# 2. Sort and pick the 95th percentile
times.sort()
p95 = times[int(0.95 * RUNS) - 1]

# 3. Write {"p95_ms": ...} to the file named on the command line
with open(sys.argv[1], "w") as f:
    json.dump({"p95_ms": p95}, f)
print(f"p95 = {p95:.3f} ms -> {sys.argv[1]}")
