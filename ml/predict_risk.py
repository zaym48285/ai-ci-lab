import os
import subprocess
import sys
from pathlib import Path

import joblib
import pandas as pd

FEATURES = ["files_changed", "lines_changed", "deps_updated",
            "test_duration_trend", "author_recent_commits"]


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def diff_features(base):
    """Count files, lines and dependency changes between base and HEAD,
    plus the net lines added under tests/ (used for test_duration_trend)."""
    feats = {"files_changed": 0, "lines_changed": 0, "deps_updated": 0}
    test_net = 0
    for line in git("diff", "--numstat", f"{base}...HEAD").splitlines():
        added, deleted, path = line.split("\t", 2)
        feats["files_changed"] += 1
        if added == "-":  # binary file: no line counts
            continue
        feats["lines_changed"] += int(added) + int(deleted)
        if path == "requirements.txt":
            feats["deps_updated"] += int(added)
        if path.startswith("tests/"):
            test_net += int(added) - int(deleted)

    # test_duration_trend: we cannot time old builds here, so we use the growth of
    # test code as a stand-in: net test lines added as a % of the test code on base.
    head_lines = sum(len(p.read_text(encoding="utf-8").splitlines())
                     for p in Path("tests").glob("*.py"))
    base_lines = max(head_lines - test_net, 1)
    trend = 100 * test_net / base_lines
    feats["test_duration_trend"] = round(min(max(trend, -20), 50), 1)  # training range

    # author_recent_commits: commits in the last 30 days by the author of the
    # newest non-merge commit on this branch (falls back to HEAD's author).
    email = (git("log", "-1", "--no-merges", "--format=%ae", f"{base}..HEAD").strip()
             or git("log", "-1", "--format=%ae", "HEAD").strip())
    recent = git("log", "--no-merges", "--since=30 days ago", f"--author={email}",
                 "--format=%h", "HEAD")
    feats["author_recent_commits"] = len(recent.split())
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

# 3. Top 2 reasons, largest first
if hasattr(model, "coef_"):
    # Logistic regression: coefficient * feature value
    contrib = model.coef_[0] * X.iloc[0].values
else:
    # Random forest: importance * value relative to a typical build in the history
    typical = pd.read_csv("ml/build_history.csv")[FEATURES].mean().replace(0, 1)
    contrib = model.feature_importances_ * (X.iloc[0] / typical).values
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
