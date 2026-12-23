
import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import IsolationForest
from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "raw" / "ai4i2020.csv"

OUTPUT_PATH = (
    BASE_DIR / "outputs" / "model_analysis"
    / "false_alarm_control_results.csv"
)

# ---------------------------------------
# STEP 1: LOAD DATA
# ---------------------------------------

df = pd.read_csv(DATA_PATH)

features = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]"
]

normal_data = df[df["Machine failure"] == 0][features]
failure_data = df[df["Machine failure"] == 1][features]

print("Dataset Loaded:", df.shape)

# ---------------------------------------
# STEP 2: SPLIT NORMAL RECORDS
# ---------------------------------------

normal_train, normal_remaining = train_test_split(
    normal_data,
    test_size=0.30,
    random_state=42
)

normal_validation, normal_test = train_test_split(
    normal_remaining,
    test_size=0.50,
    random_state=42
)

# ---------------------------------------
# STEP 3: SPLIT FAILURE RECORDS
# ---------------------------------------

failure_validation, failure_test = train_test_split(
    failure_data,
    test_size=0.50,
    random_state=42
)

print("\n========== DATA SPLIT ==========")
print("Normal Training:", len(normal_train))
print("Normal Validation:", len(normal_validation))
print("Normal Testing:", len(normal_test))
print("Failure Validation:", len(failure_validation))
print("Failure Testing:", len(failure_test))

# ---------------------------------------
# STEP 4: TRAIN ISOLATION FOREST
# ---------------------------------------

print("\nTraining Isolation Forest...")

model = IsolationForest(
    n_estimators=200,
    max_samples=512,
    max_features=1.0,
    contamination="auto",
    random_state=42,
    n_jobs=-1
)

model.fit(normal_train)

print("Training Completed!")

# ---------------------------------------
# STEP 5: VALIDATION SCORES
# ---------------------------------------

normal_validation_scores = model.decision_function(
    normal_validation
)

failure_validation_scores = model.decision_function(
    failure_validation
)

# ---------------------------------------
# STEP 6: TEST SCORES
# ---------------------------------------

normal_test_scores = model.decision_function(
    normal_test
)

failure_test_scores = model.decision_function(
    failure_test
)

# ---------------------------------------
# STEP 7: FALSE ALARM TARGETS
# ---------------------------------------

targets = [5, 10, 15, 20]

results = []

print("\n========== FALSE ALARM CONTROL ==========")

print(
    f"{'Target FPR':<12}"
    f"{'Threshold':<12}"
    f"{'Actual FPR':<12}"
    f"{'Precision':<12}"
    f"{'Recall':<12}"
    f"{'F1':<12}"
    f"{'False Alarms':<15}"
    f"{'Detected':<12}"
)

for target in targets:

    # Select threshold using normal validation scores only
    threshold = np.percentile(
        normal_validation_scores,
        target
    )

    # Evaluate on normal and failure test records
    normal_predictions = (
        normal_test_scores < threshold
    ).astype(int)

    failure_predictions = (
        failure_test_scores < threshold
    ).astype(int)

    # Combine test predictions
    y_test = np.array(
        [0] * len(normal_test)
        + [1] * len(failure_test)
    )

    y_pred = np.concatenate(
        [normal_predictions, failure_predictions]
    )

    tn, fp, fn, tp = confusion_matrix(
        y_test,
        y_pred,
        labels=[0, 1]
    ).ravel()

    precision = precision_score(
        y_test, y_pred, zero_division=0
    )

    recall = recall_score(
        y_test, y_pred, zero_division=0
    )

    f1 = f1_score(
        y_test, y_pred, zero_division=0
    )

    actual_fpr = fp / len(normal_test)

    print(
        f"{target}%"
        f"{'':<7}"
        f"{threshold:<12.5f}"
        f"{actual_fpr * 100:<12.2f}"
        f"{precision:<12.3f}"
        f"{recall:<12.3f}"
        f"{f1:<12.3f}"
        f"{fp:<15}"
        f"{tp:<12}"
    )

    results.append({
        "Target FPR %": target,
        "Threshold": threshold,
        "Actual FPR %": actual_fpr * 100,
        "Precision": precision,
        "Recall": recall,
        "F1": f1,
        "False Alarms": fp,
        "Detected Failures": tp,
        "Missed Failures": fn,
        "True Negatives": tn
    })

# ---------------------------------------
# STEP 8: SAVE RESULTS
# ---------------------------------------

results_df = pd.DataFrame(results)

OUTPUT_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

results_df.to_csv(
    OUTPUT_PATH,
    index=False
)

print("\nAnalysis Completed Successfully!")
print("Results saved to:", OUTPUT_PATH)
