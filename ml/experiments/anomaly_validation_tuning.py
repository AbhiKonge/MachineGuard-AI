
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import IsolationForest
from sklearn.metrics import (
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score
)

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "raw" / "ai4i2020.csv"

MODEL_PATH = (
    BASE_DIR / "models" / "machine_anomaly_validation.pkl"
)

OUTPUT_PATH = (
    BASE_DIR / "outputs" / "model_analysis"
    / "anomaly_validation_results.csv"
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
# STEP 2: SPLIT NORMAL DATA
# ---------------------------------------

# 70% training, 30% remaining
normal_train, normal_remaining = train_test_split(
    normal_data,
    test_size=0.30,
    random_state=42
)

# Split remaining normal data equally
normal_validation, normal_test = train_test_split(
    normal_remaining,
    test_size=0.50,
    random_state=42
)

# ---------------------------------------
# STEP 3: SPLIT FAILURE DATA
# ---------------------------------------

# Failure records are evaluation examples only.
# Isolation Forest will NOT train on them.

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
# STEP 5: PREPARE VALIDATION DATA
# ---------------------------------------

X_validation = pd.concat(
    [normal_validation, failure_validation],
    ignore_index=True
)

y_validation = np.array(
    [0] * len(normal_validation)
    + [1] * len(failure_validation)
)

validation_scores = model.decision_function(
    X_validation
)

# ---------------------------------------
# STEP 6: SELECT THRESHOLD ON VALIDATION
# ---------------------------------------

thresholds = np.linspace(
    validation_scores.min(),
    validation_scores.max(),
    300
)

best_threshold = None
best_f1 = -1

for threshold in thresholds:

    predictions = (
        validation_scores < threshold
    ).astype(int)

    f1 = f1_score(
        y_validation,
        predictions,
        zero_division=0
    )

    if f1 > best_f1:
        best_f1 = f1
        best_threshold = threshold

print("\n========== VALIDATION RESULTS ==========")

validation_predictions = (
    validation_scores < best_threshold
).astype(int)

print("Selected Threshold:", round(best_threshold, 5))

print("Validation Precision:",
      round(precision_score(
          y_validation,
          validation_predictions,
          zero_division=0
      ), 4))

print("Validation Recall:",
      round(recall_score(
          y_validation,
          validation_predictions,
          zero_division=0
      ), 4))

print("Validation F1:",
      round(f1_score(
          y_validation,
          validation_predictions,
          zero_division=0
      ), 4))

# ---------------------------------------
# STEP 7: EVALUATE ON TEST DATA
# ---------------------------------------

X_test = pd.concat(
    [normal_test, failure_test],
    ignore_index=True
)

y_test = np.array(
    [0] * len(normal_test)
    + [1] * len(failure_test)
)

test_scores = model.decision_function(X_test)

test_predictions = (
    test_scores < best_threshold
).astype(int)

tn, fp, fn, tp = confusion_matrix(
    y_test,
    test_predictions,
    labels=[0, 1]
).ravel()

precision = precision_score(
    y_test,
    test_predictions,
    zero_division=0
)

recall = recall_score(
    y_test,
    test_predictions,
    zero_division=0
)

f1 = f1_score(
    y_test,
    test_predictions,
    zero_division=0
)

normal_false_alarm_rate = fp / len(normal_test)

print("\n========== FINAL TEST RESULTS ==========")

print("Selected Threshold:", round(best_threshold, 5))
print("True Positives:", tp)
print("False Negatives:", fn)
print("False Positives:", fp)
print("True Negatives:", tn)

print("Precision:", round(precision, 4))
print("Recall:", round(recall, 4))
print("F1 Score:", round(f1, 4))

print(
    "Normal False Alarm Rate:",
    round(normal_false_alarm_rate * 100, 2),
    "%"
)

# ---------------------------------------
# STEP 8: SAVE MODEL AND RESULTS
# ---------------------------------------

joblib.dump(model, MODEL_PATH)

results_df = X_test.copy()

results_df["Actual Status"] = y_test
results_df["Anomaly Score"] = test_scores
results_df["Selected Threshold"] = best_threshold
results_df["Anomaly Prediction"] = test_predictions

OUTPUT_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

results_df.to_csv(
    OUTPUT_PATH,
    index=False
)

print("\nValidation tuning completed!")
print("Model saved to:", MODEL_PATH)
print("Test results saved to:", OUTPUT_PATH)
