
import pandas as pd
import joblib

from pathlib import Path

from sklearn.model_selection import train_test_split

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    average_precision_score,
    confusion_matrix
)

# ---------------------------------------
# 1. PROJECT PATHS
# ---------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "level1_data.csv"

MODEL_PATH = BASE_DIR / "models" / "machine_failure_model.pkl"

OUTPUT_DIR = BASE_DIR / "outputs" / "model_analysis"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------
# 2. LOAD DATA AND MODEL
# ---------------------------------------

df = pd.read_csv(DATA_PATH)

X = df.drop("Machine failure", axis=1)

y = df["Machine failure"]

model = joblib.load(MODEL_PATH)

print("Dataset and Model Loaded Successfully!")

# ---------------------------------------
# 3. RECREATE TEST SPLIT
# ---------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# ---------------------------------------
# 4. GET FAILURE PROBABILITIES
# ---------------------------------------

y_prob = model.predict_proba(X_test)[:, 1]

print("\nFailure Probabilities Generated!")

print("Test Records:", len(y_test))

print("Actual Failures:", sum(y_test))

# ---------------------------------------
# 5. DEFINE THRESHOLDS
# ---------------------------------------

thresholds = [0.50, 0.40, 0.30, 0.20, 0.10]

results = []

# ---------------------------------------
# 6. TEST EACH THRESHOLD
# ---------------------------------------

for threshold in thresholds:

    # Convert probabilities into predictions
    y_pred = (y_prob >= threshold).astype(int)

    # Calculate evaluation metrics
    accuracy = accuracy_score(y_test, y_pred)

    precision = precision_score(
        y_test,
        y_pred,
        zero_division=0
    )

    recall = recall_score(
        y_test,
        y_pred,
        zero_division=0
    )

    f1 = f1_score(
        y_test,
        y_pred,
        zero_division=0
    )

    # Confusion matrix
    tn, fp, fn, tp = confusion_matrix(
        y_test,
        y_pred,
        labels=[0, 1]
    ).ravel()

    results.append({
        "Threshold": threshold,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1 Score": f1,
        "True Positives": tp,
        "False Negatives": fn,
        "False Positives": fp,
        "True Negatives": tn
    })

# ---------------------------------------
# 7. DISPLAY RESULTS
# ---------------------------------------

results_df = pd.DataFrame(results)

print("\n========== THRESHOLD COMPARISON ==========")

print(results_df.round(4).to_string(index=False))

# ---------------------------------------
# 8. SAVE RESULTS
# ---------------------------------------

output_path = OUTPUT_DIR / "threshold_comparison.csv"

results_df.to_csv(output_path, index=False)

print("\nThreshold Analysis Saved Successfully!")

print("Results Location:", output_path)

# ---------------------------------------
# 9. PR-AUC
# ---------------------------------------

pr_auc = average_precision_score(y_test, y_prob)

print("\nPR-AUC across all thresholds:", round(pr_auc, 4))
