import gc
import json
import sys
import time
import tracemalloc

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

# 2. Sort and pick the 95th and 99th percentiles
times.sort()
p95 = times[int(0.95 * RUNS) - 1]
p99 = times[int(0.99 * RUNS) - 1]

# 3. Peak memory of one call, in a separate untimed pass
#    (tracemalloc slows Python down, so it must not run during the timing above)
gc.collect()
tracemalloc.start()
parse_orders(SAMPLE)
_, peak_bytes = tracemalloc.get_traced_memory()
tracemalloc.stop()
peak_kb = peak_bytes / 1024

# 4. Write the results as JSON to the file named on the command line
with open(sys.argv[1], "w") as f:
    json.dump({"p95_ms": p95, "p99_ms": p99, "peak_kb": peak_kb}, f)
print(f"p95 = {p95:.3f} ms, p99 = {p99:.3f} ms, peak = {peak_kb:.1f} KB -> {sys.argv[1]}")
