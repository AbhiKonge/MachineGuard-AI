
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import IsolationForest
from sklearn.metrics import precision_score, recall_score, f1_score
import os

import joblib
import json

# ---------------------------------------
# 1. LOAD DATA
# ---------------------------------------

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

# ---------------------------------------
# 2. CREATE FIXED DATA SPLITS
# ---------------------------------------

normal_train, normal_temp = train_test_split(
    normal, test_size=0.30, random_state=42
)

normal_val, normal_test = train_test_split(
    normal_temp, test_size=0.50, random_state=42
)

failure_val, failure_test = train_test_split(
    failure, test_size=0.50, random_state=42
)

X_val = pd.concat([normal_val, failure_val])
y_val = np.concatenate([
    np.zeros(len(normal_val)),
    np.ones(len(failure_val))
])

X_test = pd.concat([normal_test, failure_test])
y_test = np.concatenate([
    np.zeros(len(normal_test)),
    np.ones(len(failure_test))
])

print("========== DATA SPLIT ==========")
print("Normal Training:", len(normal_train))
print("Normal Validation:", len(normal_val))
print("Normal Testing:", len(normal_test))
print("Failure Validation:", len(failure_val))
print("Failure Testing:", len(failure_test))

# ---------------------------------------
# 3. COMPARE CONFIGURATIONS
# ---------------------------------------

configurations = []

for trees in [100, 200, 300]:
    for samples in [256, 512, 1024]:
        for features_count in [0.8, 1.0]:

            configurations.append({
                "n_estimators": trees,
                "max_samples": samples,
                "max_features": features_count
            })

results = []
models = []

for config in configurations:

    model = IsolationForest(
        n_estimators=config["n_estimators"],
        max_samples=config["max_samples"],
        max_features=config["max_features"],
        contamination="auto",
        random_state=42,
        n_jobs=-1
    )

    model.fit(normal_train)

    # Lower score means more anomalous
    val_scores = model.decision_function(X_val)

    normal_val_scores = model.decision_function(normal_val)

    # Calibrate threshold using normal validation records only
    threshold = np.percentile(normal_val_scores, 15)

    val_predictions = (val_scores < threshold).astype(int)

    precision = precision_score(
        y_val, val_predictions, zero_division=0
    )

    recall = recall_score(
        y_val, val_predictions, zero_division=0
    )

    f1 = f1_score(
        y_val, val_predictions, zero_division=0
    )

    results.append({
        **config,
        "Threshold": threshold,
        "Validation Precision": precision,
        "Validation Recall": recall,
        "Validation F1": f1
    })

    models.append(model)

# ---------------------------------------
# 4. SELECT BEST MODEL USING VALIDATION
# ---------------------------------------

results_df = pd.DataFrame(results)

best_index = results_df["Validation F1"].idxmax()

best_model = models[best_index]
best_config = results_df.iloc[best_index]
best_threshold = best_config["Threshold"]

print("\n========== VALIDATION COMPARISON ==========")
print(
    results_df.sort_values(
        "Validation F1", ascending=False
    ).to_string(index=False)
)

print("\n========== SELECTED CONFIGURATION ==========")
print(best_config.to_string())

# ---------------------------------------
# 5. FINAL TEST EVALUATION
# ---------------------------------------

test_scores = best_model.decision_function(X_test)
test_predictions = (test_scores < best_threshold).astype(int)

precision = precision_score(
    y_test, test_predictions, zero_division=0
)

recall = recall_score(
    y_test, test_predictions, zero_division=0
)

f1 = f1_score(
    y_test, test_predictions, zero_division=0
)

normal_test_predictions = test_predictions[:len(normal_test)]
false_alarms = int(normal_test_predictions.sum())

actual_fpr = (
    false_alarms / len(normal_test)
) * 100

detected = int(
    test_predictions[len(normal_test):].sum()
)

print("\n========== FINAL TEST RESULTS ==========")
print("Precision:", round(precision, 4))
print("Recall:", round(recall, 4))
print("F1 Score:", round(f1, 4))
print("False Alarms:", false_alarms)
print("Failures Detected:", detected)
print("Actual Test FPR:", round(actual_fpr, 2), "%")

# ---------------------------------------
# 6. SAVE RESULTS
# ---------------------------------------

os.makedirs("outputs/model_analysis", exist_ok=True)

results_df.to_csv(
    "outputs/model_analysis/anomaly_fair_comparison.csv",
    index=False
)

final_result = pd.DataFrame([{
    "Best Configuration": str({
        "n_estimators": int(best_config["n_estimators"]),
        "max_samples": int(best_config["max_samples"]),
        "max_features": float(best_config["max_features"])
    }),
    "Threshold": best_threshold,
    "Precision": precision,
    "Recall": recall,
    "F1 Score": f1,
    "False Alarms": false_alarms,
    "Failures Detected": detected,
    "Actual FPR": actual_fpr
}])

final_result.to_csv(
    "outputs/model_analysis/anomaly_fair_final_result.csv",
    index=False
)

print("\nFair comparison completed successfully!")


# ---------------------------------------
# 7. SAVE SELECTED MODEL AND THRESHOLD
# ---------------------------------------

os.makedirs("models", exist_ok=True)

# Save trained Isolation Forest
joblib.dump(
    best_model,
    "models/machine_anomaly_model.pkl"
)

# Save threshold and configuration
model_metadata = {
    "algorithm": "Isolation Forest",
    "n_estimators": int(best_config["n_estimators"]),
    "max_samples": int(best_config["max_samples"]),
    "max_features": float(best_config["max_features"]),
    "threshold": float(best_threshold),
    "target_validation_fpr": 15,
    "features": features
}

with open("models/anomaly_model_config.json", "w") as file:
    json.dump(model_metadata, file, indent=4)

print("\nModel saved successfully!")
print("Model: models/machine_anomaly_model.pkl")
print("Configuration: models/anomaly_model_config.json")