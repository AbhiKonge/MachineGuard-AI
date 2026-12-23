
import os
import joblib
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import LocalOutlierFactor
from sklearn.metrics import (
    confusion_matrix,
    classification_report,
    precision_score,
    recall_score,
    f1_score
)

# --------------------------------------------------
# 1. LOAD DATA
# --------------------------------------------------

df = pd.read_csv("data/raw/ai4i2020.csv")

features = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]"
]

normal = df[df["Machine failure"] == 0][features]
failure = df[df["Machine failure"] == 1][features]

print("========== FRESH HOLDOUT DATA SPLIT ==========")

# --------------------------------------------------
# 2. SPLIT NORMAL DATA: 70% TRAIN, 15% VAL, 15% TEST
# --------------------------------------------------

normal_train, normal_temp = train_test_split(
    normal,
    test_size=0.30,
    random_state=2026
)

normal_val, normal_test = train_test_split(
    normal_temp,
    test_size=0.50,
    random_state=2026
)

# Split failure-labelled records equally between
# validation and final test. Never train LOF on them.

failure_val, failure_test = train_test_split(
    failure,
    test_size=0.50,
    random_state=2026
)

print("Normal training:", len(normal_train))
print("Normal validation:", len(normal_val))
print("Normal testing:", len(normal_test))
print("Failure validation:", len(failure_val))
print("Failure testing:", len(failure_test))

# --------------------------------------------------
# 3. SCALE USING NORMAL TRAINING DATA ONLY
# --------------------------------------------------

scaler = StandardScaler()

X_train = scaler.fit_transform(normal_train)
X_normal_val = scaler.transform(normal_val)
X_failure_val = scaler.transform(failure_val)

X_normal_test = scaler.transform(normal_test)
X_failure_test = scaler.transform(failure_test)

# --------------------------------------------------
# 4. TRAIN THE SELECTED BALANCED LOF MODEL
# --------------------------------------------------

print("\nTraining balanced LOF model...")

lof = LocalOutlierFactor(
    n_neighbors=25,
    metric="minkowski",
    p=1.5,
    novelty=True,
    n_jobs=-1
)

lof.fit(X_train)

print("Training completed!")

# --------------------------------------------------
# 5. CALIBRATE THRESHOLD ON NORMAL VALIDATION DATA
# --------------------------------------------------

normal_val_scores = -lof.score_samples(X_normal_val)

threshold = np.percentile(normal_val_scores, 92)

validation_predictions = (
    normal_val_scores >= threshold
).astype(int)

validation_fpr = np.mean(validation_predictions == 1)

print("\n========== VALIDATION THRESHOLD ==========")
print("Threshold:", threshold)
print("Validation FPR:", round(validation_fpr * 100, 2), "%")

# --------------------------------------------------
# 6. EVALUATE ON FRESH HOLDOUT TEST DATA
# --------------------------------------------------

X_test = np.vstack([
    X_normal_test,
    X_failure_test
])

y_test = np.concatenate([
    np.zeros(len(X_normal_test), dtype=int),
    np.ones(len(X_failure_test), dtype=int)
])

test_scores = -lof.score_samples(X_test)

y_pred = (test_scores >= threshold).astype(int)

cm = confusion_matrix(y_test, y_pred, labels=[0, 1])

tn, fp, fn, tp = cm.ravel()

precision = precision_score(y_test, y_pred, zero_division=0)
recall = recall_score(y_test, y_pred, zero_division=0)
f1 = f1_score(y_test, y_pred, zero_division=0)
fpr = fp / (fp + tn)

print("\n========== FRESH HOLDOUT RESULTS ==========")
print("Confusion Matrix:")
print(cm)

print("\nClassification Report:")
print(classification_report(
    y_test,
    y_pred,
    target_names=["Normal", "Failure-labelled"],
    zero_division=0
))

print("Precision:", round(precision, 4))
print("Recall:", round(recall, 4))
print("F1 Score:", round(f1, 4))
print("Test False Positive Rate:", round(fpr * 100, 2), "%")

print("\n========== DETECTION DETAILS ==========")
print("Failure-labelled records detected:", tp)
print("Failure-labelled records missed:", fn)
print("Normal records falsely flagged:", fp)
print("Normal records correctly identified:", tn)

# --------------------------------------------------
# 7. SAVE RESULTS WITHOUT OVERWRITING OLD MODELS
# --------------------------------------------------

os.makedirs("outputs/model_analysis", exist_ok=True)
os.makedirs("models", exist_ok=True)

results = pd.DataFrame([{
    "n_neighbors": 25,
    "metric": "minkowski",
    "p": 1.5,
    "target_validation_fpr": 8,
    "threshold": threshold,
    "validation_fpr": validation_fpr,
    "precision": precision,
    "recall": recall,
    "f1_score": f1,
    "test_fpr": fpr,
    "true_positive": tp,
    "false_negative": fn,
    "false_positive": fp,
    "true_negative": tn
}])

results.to_csv(
    "outputs/model_analysis/lof_fresh_holdout_result.csv",
    index=False
)

joblib.dump(
    {
        "model": lof,
        "scaler": scaler,
        "threshold": threshold,
        "features": features,
        "n_neighbors": 25,
        "metric": "minkowski",
        "p": 1.5
    },
    "models/lof_balanced_fresh_holdout.pkl"
)

print("\nSaved:")
print("outputs/model_analysis/lof_fresh_holdout_result.csv")
print("models/lof_balanced_fresh_holdout.pkl")
