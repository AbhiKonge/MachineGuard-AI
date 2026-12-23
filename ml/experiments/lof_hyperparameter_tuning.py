
import os
import pickle
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import LocalOutlierFactor
from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

# =====================================================
# 1. LOAD DATASET
# =====================================================

DATA_PATH = "data/raw/ai4i2020.csv"

df = pd.read_csv(DATA_PATH)

print("Dataset Loaded:", df.shape)

# Five sensor features
features = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]"
]

X = df[features]
y = df["Machine failure"]

# =====================================================
# 2. SEPARATE NORMAL AND FAILURE RECORDS
# =====================================================

normal_data = X[y == 0].copy()
failure_data = X[y == 1].copy()

# =====================================================
# 3. DATA SPLIT
# Same split strategy as previous experiments
# =====================================================

normal_train, normal_temp = train_test_split(
    normal_data,
    test_size=0.30,
    random_state=42
)

normal_val, normal_test = train_test_split(
    normal_temp,
    test_size=0.50,
    random_state=42
)

failure_val, failure_test = train_test_split(
    failure_data,
    test_size=0.50,
    random_state=42
)

print("\n========== DATA SPLIT ==========")
print("Normal Training:", len(normal_train))
print("Normal Validation:", len(normal_val))
print("Normal Testing:", len(normal_test))
print("Failure Validation:", len(failure_val))
print("Failure Testing:", len(failure_test))

# =====================================================
# 4. FEATURE SCALING
# Fit scaler ONLY on normal training data
# =====================================================

scaler = StandardScaler()

X_train = scaler.fit_transform(normal_train)
X_val_normal = scaler.transform(normal_val)
X_val_failure = scaler.transform(failure_val)

X_test_normal = scaler.transform(normal_test)
X_test_failure = scaler.transform(failure_test)

# Combine validation and test records
X_val = np.vstack([X_val_normal, X_val_failure])

y_val = np.concatenate([
    np.zeros(len(X_val_normal)),
    np.ones(len(X_val_failure))
]).astype(int)

X_test = np.vstack([X_test_normal, X_test_failure])

y_test = np.concatenate([
    np.zeros(len(X_test_normal)),
    np.ones(len(X_test_failure))
]).astype(int)

# =====================================================
# 5. LOF HYPERPARAMETER TUNING
# =====================================================

neighbors_list = [10, 20, 30, 40, 50, 75]

target_fpr_list = [10, 15, 20, 25]

results = []

print("\n========== LOF HYPERPARAMETER TUNING ==========")

for neighbors in neighbors_list:

    print(f"\nTraining LOF: n_neighbors = {neighbors}")

    lof = LocalOutlierFactor(
        n_neighbors=neighbors,
        novelty=True,
        contamination="auto",
        n_jobs=-1
    )

    lof.fit(X_train)

    # Higher score = more anomalous
    val_normal_scores = -lof.score_samples(X_val_normal)
    val_scores = -lof.score_samples(X_val)

    # Test all target FPR values
    for target_fpr in target_fpr_list:

        # Threshold calculated using NORMAL validation data only
        threshold = np.percentile(
            val_normal_scores,
            100 - target_fpr
        )

        val_predictions = (
            val_scores > threshold
        ).astype(int)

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

        validation_fpr = np.mean(
            val_predictions[:len(X_val_normal)]
        ) * 100

        results.append({
            "n_neighbors": neighbors,
            "Target FPR": target_fpr,
            "Threshold": threshold,
            "Validation FPR": validation_fpr,
            "Precision": precision,
            "Recall": recall,
            "F1 Score": f1
        })

# =====================================================
# 6. VALIDATION COMPARISON
# =====================================================

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="F1 Score",
    ascending=False
)

print("\n========== VALIDATION RESULTS ==========")
print(results_df.to_string(index=False))

# Save comparison
os.makedirs("outputs/model_analysis", exist_ok=True)
os.makedirs("models", exist_ok=True)

results_df.to_csv(
    "outputs/model_analysis/lof_hyperparameter_results.csv",
    index=False
)

# =====================================================
# 7. SELECT BEST CONFIGURATION
# Select highest validation F1 across ALL combinations
# =====================================================

best_row = results_df.loc[
    results_df["F1 Score"].idxmax()
]

best_neighbors = int(best_row["n_neighbors"])
best_threshold = float(best_row["Threshold"])

print("\n========== BEST LOF CONFIGURATION ==========")
print("Best n_neighbors:", best_neighbors)
print("Target FPR:", best_row["Target FPR"])
print("Threshold:", best_threshold)
print("Validation FPR:", round(best_row["Validation FPR"], 2), "%")
print("Validation Precision:", round(best_row["Precision"], 4))
print("Validation Recall:", round(best_row["Recall"], 4))
print("Validation F1:", round(best_row["F1 Score"], 4))

# =====================================================
# 8. TRAIN SELECTED LOF MODEL
# =====================================================

best_model = LocalOutlierFactor(
    n_neighbors=best_neighbors,
    novelty=True,
    contamination="auto",
    n_jobs=-1
)

best_model.fit(X_train)

# =====================================================
# 9. FINAL TEST EVALUATION
# Test data is used only for final evaluation
# =====================================================

test_scores = -best_model.score_samples(X_test)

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

cm = confusion_matrix(y_test, test_predictions)

tn, fp, fn, tp = cm.ravel()

test_fpr = (fp / len(X_test_normal)) * 100

print("\n========== FINAL TEST RESULTS ==========")
print("Precision:", round(precision, 4))
print("Recall:", round(recall, 4))
print("F1 Score:", round(f1, 4))

print("\nConfusion Matrix:")
print(cm)

print("\nClassification Report:")
print(classification_report(
    y_test,
    test_predictions,
    target_names=["Normal", "Failure"],
    zero_division=0
))

print("False Alarms:", fp)
print("Failures Detected:", tp)
print("Failures Missed:", fn)
print("Actual Test FPR:", round(test_fpr, 2), "%")

# =====================================================
# 10. SAVE FINAL MODEL
# =====================================================

model_bundle = {
    "algorithm": "Local Outlier Factor",
    "model": best_model,
    "scaler": scaler,
    "threshold": best_threshold,
    "features": features,
    "n_neighbors": best_neighbors
}

with open("models/best_anomaly_model.pkl", "wb") as file:
    pickle.dump(model_bundle, file)

# Save final metrics
final_result = pd.DataFrame([{
    "Algorithm": "Local Outlier Factor",
    "n_neighbors": best_neighbors,
    "Target FPR": best_row["Target FPR"],
    "Threshold": best_threshold,
    "Precision": precision,
    "Recall": recall,
    "F1 Score": f1,
    "True Negative": tn,
    "False Positive": fp,
    "False Negative": fn,
    "True Positive": tp,
    "Test FPR": test_fpr
}])

final_result.to_csv(
    "outputs/model_analysis/lof_tuning_final_result.csv",
    index=False
)

print("\n========== SAVED FILES ==========")
print("outputs/model_analysis/lof_hyperparameter_results.csv")
print("outputs/model_analysis/lof_tuning_final_result.csv")
print("models/best_anomaly_model.pkl")

print("\nLOF Hyperparameter Tuning Completed!")
