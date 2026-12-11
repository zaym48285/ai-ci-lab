import os
import subprocess
import sys

import joblib
import pandas as pd

FEATURES = ["files_changed", "lines_changed", "deps_updated"]


def diff_features(base):
    """Count files, lines and dependency changes between base and HEAD."""
    out = subprocess.run(
        ["git", "diff", "--numstat", f"{base}...HEAD"],
        capture_output=True, text=True, check=True,
    ).stdout
    feats = {"files_changed": 0, "lines_changed": 0, "deps_updated": 0}
    for line in out.splitlines():
        added, deleted, path = line.split("\t", 2)
        feats["files_changed"] += 1
        if added == "-":  # binary file: no line counts
            continue
        feats["lines_changed"] += int(added) + int(deleted)
        if path == "requirements.txt":
            feats["deps_updated"] += int(added)
    return feats


feats = diff_features(sys.argv[1] if len(sys.argv) > 1 else "origin/main")

# 1. Failure probability from the saved model
model = joblib.load("ml/model.joblib")
X = pd.DataFrame([feats], columns=FEATURES)
prob = model.predict_proba(X)[0][1]

# 2. Map it to a level (risk table in the manual)
if prob < 0.30:
    level = "LOW"
elif prob < 0.60:
    level = "MEDIUM"
else:
    level = "HIGH"

# 3. Top 2 reasons: coefficient * feature value, largest first
contrib = model.coef_[0] * X.iloc[0].values
reasons = sorted(zip(FEATURES, contrib), key=lambda r: r[1], reverse=True)[:2]

print(f"Build risk: {level} ({prob:.2f})")
for name, value in reasons:
    print(f"  - {name} = {feats[name]} (impact {value:+.2f})")

# 4. Report files for the pipeline
lines = [
    "## AI build risk report",
    "",
    f"**Build risk: {level} ({prob:.2f})**",
    "",
    "| Feature | Value |",
    "|---|---|",
]
lines += [f"| {name} | {feats[name]} |" for name in FEATURES]
lines += ["", "Top reasons:"]
lines += [f"- {name} = {feats[name]} (impact {value:+.2f})" for name, value in reasons]
with open("risk_comment.md", "w") as f:
    f.write("\n".join(lines) + "\n")
with open("risk_level.txt", "w") as f:
    f.write(level + "\n")

# 5. Tell GitHub Actions the level (step output "level")
if os.environ.get("GITHUB_OUTPUT"):
    with open(os.environ["GITHUB_OUTPUT"], "a") as f:
        f.write(f"level={level}\n")
