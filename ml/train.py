import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, precision_score, recall_score
from sklearn.model_selection import train_test_split

FEATURES = ["files_changed", "lines_changed", "deps_updated"]
df = pd.read_csv("ml/build_history.csv")

# 1. 75/25 split, stratified so both parts have the same share of failures
X_train, X_test, y_train, y_test = train_test_split(
    df[FEATURES], df["failed"], test_size=0.25, stratify=df["failed"], random_state=42
)

# 2. The two models to compare
models = {
    "logreg": LogisticRegression(max_iter=5000),
    "forest": RandomForestClassifier(random_state=42),
}
for name, model in models.items():
    # 3. Fit, predict and report the three metrics
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
    precision = precision_score(y_test, pred, zero_division=0)
    recall = recall_score(y_test, pred)
    false_alarm = fp / (fp + tn)
    print(f"{name:7s} precision={precision:.2f} recall={recall:.2f} "
          f"false_alarm_rate={false_alarm:.2f}")

# 4. Save the logistic regression model
joblib.dump(models["logreg"], "ml/model.joblib")
print("Saved logreg to ml/model.joblib")
