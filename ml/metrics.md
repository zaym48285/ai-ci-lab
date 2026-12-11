# Model metrics: before and after the new features

Same data (ml/build_history.csv, seed 42) and same 75/25 stratified split.
Before = 3 features (files, lines, deps); after = + test_duration_trend, author_recent_commits.
Note: the "before" rows are retrained on this new history (same seed and split), so they differ from the Part 2 numbers (logreg 0.60/0.49/0.25, forest 0.56/0.48/0.28).

| Features | Model | Precision | Recall | False alarm rate | F1 |
|---|---|---|---|---|---|
| before | logreg | 0.53 | 0.58 | 0.38 | 0.55 |
| before | forest | 0.43 | 0.47 | 0.45 | 0.45 |
| after | logreg | 0.62 | 0.67 | 0.30 | 0.65 |
| after | forest | 0.57 | 0.64 | 0.36 | 0.60 |

**Choice:** We save the **logreg** model because it has the best F1 score (0.65) with all five features, balancing precision and recall.

## How predict_risk.py computes the new features for a pull request

- **author_recent_commits**: `git log --since="30 days ago" --author=<email>` count,
  where email is the author of the newest non-merge commit on the branch.
  More recent commits = an author who knows the code, so the history gives it a
  negative weight (lowers risk).
- **test_duration_trend**: CI cannot time old builds here, so we use test-code growth
  as a stand-in: net lines added under tests/ as a % of the test code on the base
  branch, clipped to the training range -20..50. More tests = slower suite = riskier.
