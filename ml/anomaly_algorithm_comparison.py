
import os
import json
import joblib
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from sklearn.svm import OneClassSVM
from sklearn.covariance import EllipticEnvelope

from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score
)

# ==========================================
# 1. LOAD DATASET
# ==========================================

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

print("Dataset Loaded:", df.shape)

# ==========================================
# 2. CREATE SAME DATA SPLIT
# ==========================================

normal_train, normal_temp = train_test_split(
    normal,
    test_size=0.30,
    random_state=42
)

normal_val, normal_test = train_test_split(
    normal_temp,
    test_size=0.50,
    random_state=42
)

failure_val, failure_test = train_test_split(
    failure,
    test_size=0.50,
    random_state=42
)

X_val = pd.concat(
    [normal_val, failure_val]
).reset_index(drop=True)

y_val = np.concatenate([
    np.zeros(len(normal_val)),
    np.ones(len(failure_val))
])

X_test = pd.concat(
    [normal_test, failure_test]
).reset_index(drop=True)

y_test = np.concatenate([
    np.zeros(len(normal_test)),
    np.ones(len(failure_test))
])

print("\n========== DATA SPLIT ==========")
print("Normal Training:", len(normal_train))
print("Normal Validation:", len(normal_val))
print("Normal Testing:", len(normal_test))
print("Failure Validation:", len(failure_val))
print("Failure Testing:", len(failure_test))

# ==========================================
# 3. FEATURE SCALING
# ==========================================

scaler = StandardScaler()

X_train_scaled = scaler.fit_transform(normal_train)
X_val_scaled = scaler.transform(X_val)
X_normal_val_scaled = scaler.transform(normal_val)
X_test_scaled = scaler.transform(X_test)

# ==========================================
# 4. DEFINE FOUR ALGORITHMS
# ==========================================

models = {
    "Isolation Forest": IsolationForest(
        n_estimators=200,
        max_samples=512,
        max_features=1.0,
        contamination="auto",
        random_state=42,
        n_jobs=-1
    ),

    "Local Outlier Factor": LocalOutlierFactor(
        n_neighbors=20,
        novelty=True,
        contamination="auto",
        n_jobs=-1
    ),

    "One-Class SVM": OneClassSVM(
        kernel="rbf",
        gamma="scale",
        nu=0.10
    ),

    "Elliptic Envelope": EllipticEnvelope(
        contamination=0.10,
        random_state=42
    )
}

# ==========================================
# 5. TRAIN AND VALIDATE MODELS
# ==========================================

results = []
trained_models = {}

for name, model in models.items():

    print(f"\nTraining {name}...")

    try:
        model.fit(X_train_scaled)

        # Convert scores so higher = more anomalous
        if name == "Local Outlier Factor":
            val_scores = -model.score_samples(X_val_scaled)
            normal_val_scores = -model.score_samples(
                X_normal_val_scaled
            )

        elif name == "Isolation Forest":
            val_scores = -model.decision_function(X_val_scaled)
            normal_val_scores = -model.decision_function(
                X_normal_val_scaled
            )

        else:
            val_scores = -model.decision_function(X_val_scaled)
            normal_val_scores = -model.decision_function(
                X_normal_val_scaled
            )

        # Calibrate threshold using normal validation records
        threshold = np.percentile(normal_val_scores, 85)

        val_predictions = (val_scores > threshold).astype(int)

        precision = precision_score(
            y_val,
            val_predictions,
            zero_division=0
        )

        recall = recall_score(
            y_val,
            val_predictions,
            zero_division=0
        )

        f1 = f1_score(
            y_val,
            val_predictions,
            zero_division=0
        )

        validation_normal_predictions = (
            normal_val_scores > threshold
        ).astype(int)

        validation_fpr = (
            validation_normal_predictions.mean() * 100
        )

        results.append({
            "Algorithm": name,
            "Threshold": threshold,
            "Validation FPR": validation_fpr,
            "Validation Precision": precision,
            "Validation Recall": recall,
            "Validation F1": f1
        })

        trained_models[name] = model

        print("Training completed!")
        print("Validation F1:", round(f1, 4))

    except Exception as error:
        print(f"{name} failed: {error}")

# ==========================================
# 6. SELECT BEST MODEL USING VALIDATION
# ==========================================

if not results:
    raise RuntimeError("All anomaly detection models failed.")

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    "Validation F1",
    ascending=False
).reset_index(drop=True)

print("\n========== VALIDATION COMPARISON ==========")
print(results_df.to_string(index=False))

best_result = results_df.iloc[0]

best_name = best_result["Algorithm"]
best_model = trained_models[best_name]
best_threshold = float(best_result["Threshold"])

print("\n========== SELECTED MODEL ==========")
print("Algorithm:", best_name)
print("Threshold:", best_threshold)
print(
    "Validation F1:",
    round(best_result["Validation F1"], 4)
)

# ==========================================
# 7. FINAL TEST EVALUATION
# ==========================================

if best_name == "Local Outlier Factor":
    test_scores = -best_model.score_samples(X_test_scaled)
else:
    test_scores = -best_model.decision_function(X_test_scaled)

test_predictions = (
    test_scores > best_threshold
).astype(int)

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

normal_test_predictions = test_predictions[:len(normal_test)]

false_alarms = int(normal_test_predictions.sum())

actual_fpr = (
    false_alarms / len(normal_test)
) * 100

detected = int(
    test_predictions[len(normal_test):].sum()
)

missed = len(failure_test) - detected

print("\n========== FINAL TEST RESULTS ==========")
print("Selected Algorithm:", best_name)
print("Precision:", round(precision, 4))
print("Recall:", round(recall, 4))
print("F1 Score:", round(f1, 4))
print("False Alarms:", false_alarms)
print("Failures Detected:", detected)
print("Failures Missed:", missed)
print("Actual Test FPR:", round(actual_fpr, 2), "%")

# ==========================================
# 8. SAVE COMPARISON RESULTS
# ==========================================

os.makedirs("outputs/model_analysis", exist_ok=True)
os.makedirs("models", exist_ok=True)

results_df.to_csv(
    "outputs/model_analysis/anomaly_algorithm_comparison.csv",
    index=False
)

# Save final selected model, scaler and threshold
model_bundle = {
    "algorithm": best_name,
    "model": best_model,
    "scaler": scaler,
    "threshold": best_threshold,
    "features": features
}

joblib.dump(
    model_bundle,
    "models/best_anomaly_model.pkl"
)

final_result = pd.DataFrame([{
    "Algorithm": best_name,
    "Precision": precision,
    "Recall": recall,
    "F1 Score": f1,
    "False Alarms": false_alarms,
    "Failures Detected": detected,
    "Failures Missed": missed,
    "Actual FPR": actual_fpr
}])

final_result.to_csv(
    "outputs/model_analysis/best_anomaly_model_result.csv",
    index=False
)

print("\n========== SAVED FILES ==========")
print("Comparison: outputs/model_analysis/anomaly_algorithm_comparison.csv")
print("Final Result: outputs/model_analysis/best_anomaly_model_result.csv")
print("Selected Model: models/best_anomaly_model.pkl")

print("\nAlgorithm comparison completed successfully!")
