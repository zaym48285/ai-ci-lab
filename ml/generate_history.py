import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 600
df = pd.DataFrame({
    "files_changed": rng.integers(1, 40, n),
    "lines_changed": rng.integers(5, 1500, n),
    "deps_updated": rng.integers(0, 8, n),
})
# Task 2 features:
# test_duration_trend: % change of test-suite time vs recent builds (slower tests = riskier)
# author_recent_commits: author's commits in the last 30 days (busy, familiar authors fail less)
df["test_duration_trend"] = rng.normal(5, 12, n).clip(-20, 50).round(1)
df["author_recent_commits"] = rng.integers(0, 60, n)

# 1. Failure score: grows with the change size, test slowdown and few recent commits
score = (
    0.04 * df["files_changed"]
    + 0.0015 * df["lines_changed"]
    + 0.25 * df["deps_updated"]
    + 0.06 * df["test_duration_trend"]
    - 0.04 * df["author_recent_commits"]
    - 2.4
    + rng.normal(0, 0.3, n)
)

# 2. Sigmoid turns the score into a probability, then sample failed = 0 or 1
probability = 1 / (1 + np.exp(-score))
df["failed"] = (rng.random(n) < probability).astype(int)
df.to_csv("ml/build_history.csv", index=False)
print(f"Wrote ml/build_history.csv: {n} builds, {df['failed'].mean():.0%} failed")

# 3. Test re-runs: 5 tests x 20 runs. Stable tests never fail, flaky ones sometimes do.
fail_chance = {
    "test_parse_orders": 0.0,
    "test_order_total": 0.0,
    "test_bad_line_raises": 0.0,
    "test_checkout_flow": 0.30,
    "test_payment_timeout": 0.45,
}
rows = []
for test, chance in fail_chance.items():
    for run in range(1, 21):
        result = "fail" if rng.random() < chance else "pass"
        rows.append({"test": test, "run": run, "result": result})
pd.DataFrame(rows).to_csv("ml/test_runs.csv", index=False)
print(f"Wrote ml/test_runs.csv: {len(rows)} test runs")
