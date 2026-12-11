import pandas as pd

df = pd.read_csv("ml/test_runs.csv").sort_values(["test", "run"])

# 1. 1 for a failed run, 0 for a pass
df["fail"] = (df["result"] == "fail").astype(int)


def count_flips(results):
    # A flip is a run whose result differs from the previous run (diff != 0)
    return int((results.diff().fillna(0) != 0).sum())


# 2. Flips per test
flips = df.groupby("test")["fail"].apply(count_flips)
runs = df.groupby("test")["fail"].size()

# 3. Flip rate, highest first
rate = (flips / (runs - 1)).sort_values(ascending=False)
print("Flip rate per test:")
for test, r in rate.items():
    print(f"  {test:22s} {r:.2f}")

# 4. Quarantine the flaky ones
flaky = [test for test, r in rate.items() if r >= 0.20]
with open("quarantine.txt", "w") as f:
    f.write("".join(t + "\n" for t in flaky))
print(f"Quarantined {len(flaky)} test(s) -> quarantine.txt")
