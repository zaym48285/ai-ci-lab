import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

BASE_FEATURES = ["files_changed", "lines_changed", "deps_updated"]
FEATURES = BASE_FEATURES + ["test_duration_trend", "author_recent_commits"]
df = pd.read_csv("ml/build_history.csv")

# 1. 75/25 split, stratified so both parts have the same share of failures
train, test = train_test_split(df, test_size=0.25, stratify=df["failed"], random_state=42)


def make_models():
    # 2. The two models to compare (fresh, unfitted copies)
    return {
        "logreg": LogisticRegression(max_iter=5000),
        "forest": RandomForestClassifier(random_state=42),
    }


# 3. Fit, predict and report the metrics: first with the 3 old features, then with all 5
results = []   # (feature set, model name, metrics dict, fitted model)
for label, features in [("before", BASE_FEATURES), ("after", FEATURES)]:
    for name, model in make_models().items():
        model.fit(train[features], train["failed"])
        pred = model.predict(test[features])
        tn, fp, fn, tp = confusion_matrix(test["failed"], pred).ravel()
        m = {
            "precision": precision_score(test["failed"], pred, zero_division=0),
            "recall": recall_score(test["failed"], pred),
            "false_alarm": fp / (fp + tn),
            "f1": f1_score(test["failed"], pred),
        }
        results.append((label, name, m, model))
        print(f"{label:6s} {name:7s} precision={m['precision']:.2f} recall={m['recall']:.2f} "
              f"false_alarm_rate={m['false_alarm']:.2f} f1={m['f1']:.2f}")

# 4. Save the better model on the new features: highest F1, fewer false alarms on a tie
after = [r for r in results if r[0] == "after"]
best = max(after, key=lambda r: (round(r[2]["f1"], 2), -r[2]["false_alarm"]))
joblib.dump(best[3], "ml/model.joblib")
choice = (f"We save the **{best[1]}** model because it has the best F1 score "
          f"({best[2]['f1']:.2f}) with all five features, balancing precision and recall.")
print(f"Saved {best[1]} to ml/model.joblib")

# Write the comparison table to ml/metrics.md
lines = [
    "# Model metrics: before and after the new features",
    "",
    "Same data (ml/build_history.csv, seed 42) and same 75/25 stratified split.",
    "Before = 3 features (files, lines, deps); after = + test_duration_trend, "
    "author_recent_commits.",
    "Note: the \"before\" rows are retrained on this new history (same seed and split), so they "
    "differ from the Part 2 numbers (logreg 0.60/0.49/0.25, forest 0.56/0.48/0.28).",
    "",
    "| Features | Model | Precision | Recall | False alarm rate | F1 |",
    "|---|---|---|---|---|---|",
]
for label, name, m, _ in results:
    lines.append(f"| {label} | {name} | {m['precision']:.2f} | {m['recall']:.2f} "
                 f"| {m['false_alarm']:.2f} | {m['f1']:.2f} |")
lines += [
    "",
    "**Choice:** " + choice,
    "",
    "## How predict_risk.py computes the new features for a pull request",
    "",
    "- **author_recent_commits**: `git log --since=\"30 days ago\" --author=<email>` count,",
    "  where email is the author of the newest non-merge commit on the branch.",
    "  More recent commits = an author who knows the code, so the history gives it a",
    "  negative weight (lowers risk).",
    "- **test_duration_trend**: CI cannot time old builds here, so we use test-code growth",
    "  as a stand-in: net lines added under tests/ as a % of the test code on the base",
    "  branch, clipped to the training range -20..50. More tests = slower suite = riskier.",
]
with open("ml/metrics.md", "w") as f:
    f.write("\n".join(lines) + "\n")
print("Wrote ml/metrics.md")
