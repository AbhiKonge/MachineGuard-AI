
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
    confusion_matrix
)

# =====================================================
# 1. LOAD DATASET
# =====================================================

df = pd.read_csv("data/raw/ai4i2020.csv")

print("Dataset Loaded:", df.shape)

features = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]"
]

X = df[features]
y = df["Machine failure"]

normal_data = X[y == 0]
failure_data = X[y == 1]

# =====================================================
# 2. DATA SPLITTING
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
# 3. FEATURE SCALING
# =====================================================

scaler = StandardScaler()

X_train = scaler.fit_transform(normal_train)

X_val_normal = scaler.transform(normal_val)
X_val_failure = scaler.transform(failure_val)

X_val = np.vstack([
    X_val_normal,
    X_val_failure
])

y_val = np.concatenate([
    np.zeros(len(X_val_normal)),
    np.ones(len(X_val_failure))
]).astype(int)

# =====================================================
# 4. PARAMETER SEARCH SPACE
# =====================================================

neighbors_list = [20, 25, 30, 35, 40, 45, 50]

leaf_sizes = [15, 30, 45, 60]

target_fpr_list = [10, 12, 15]

results = []

total_experiments = (
    len(neighbors_list) * len(leaf_sizes)
)

experiment_number = 0

print("\n========== LOF PARAMETER OPTIMIZATION ==========")
print("Total LOF models:", total_experiments)
print("Total threshold evaluations:", total_experiments * len(target_fpr_list))

# =====================================================
# 5. TRAIN AND VALIDATE LOF MODELS
# =====================================================

for neighbors in neighbors_list:

    for leaf_size in leaf_sizes:

        experiment_number += 1

        print(
            f"\nExperiment {experiment_number}/{total_experiments}"
        )

        print("Neighbors:", neighbors)
        print("Leaf Size:", leaf_size)

        lof = LocalOutlierFactor(
            n_neighbors=neighbors,
            leaf_size=leaf_size,
            metric="manhattan",
            novelty=True,
            contamination="auto",
            n_jobs=-1
        )

        lof.fit(X_train)

        # Anomaly score: higher = more anomalous
        normal_scores = -lof.score_samples(
            X_val_normal
        )

        validation_scores = -lof.score_samples(
            X_val
        )

        for target_fpr in target_fpr_list:

            # Calibrate threshold using normal validation only
            threshold = np.percentile(
                normal_scores,
                100 - target_fpr
            )

            predictions = (
                validation_scores > threshold
            ).astype(int)

            precision = precision_score(
                y_val,
                predictions,
                zero_division=0
            )

            recall = recall_score(
                y_val,
                predictions,
                zero_division=0
            )

            f1 = f1_score(
                y_val,
                predictions,
                zero_division=0
            )

            actual_fpr = np.mean(
                predictions[:len(X_val_normal)]
            ) * 100

            results.append({
                "n_neighbors": neighbors,
                "leaf_size": leaf_size,
                "metric": "manhattan",
                "Target FPR": target_fpr,
                "Threshold": threshold,
                "Validation FPR": actual_fpr,
                "Precision": precision,
                "Recall": recall,
                "F1 Score": f1
            })

# =====================================================
# 6. VALIDATION RESULTS
# =====================================================

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="F1 Score",
    ascending=False
).reset_index(drop=True)

print("\n========== TOP 20 VALIDATION RESULTS ==========")

print(
    results_df.head(20).to_string(index=False)
)

os.makedirs(
    "outputs/model_analysis",
    exist_ok=True
)

os.makedirs("models", exist_ok=True)

results_df.to_csv(
    "outputs/model_analysis/lof_parameter_results.csv",
    index=False
)

# =====================================================
# 7. SELECT BEST CONFIGURATION
# =====================================================

best_row = results_df.iloc[0]

best_neighbors = int(
    best_row["n_neighbors"]
)

best_leaf_size = int(
    best_row["leaf_size"]
)

best_threshold = float(
    best_row["Threshold"]
)

print("\n========== BEST LOF CONFIGURATION ==========")

print("Neighbors:", best_neighbors)
print("Leaf Size:", best_leaf_size)
print("Metric: Manhattan")
print("Target FPR:", best_row["Target FPR"])
print("Threshold:", best_threshold)

print(
    "Validation FPR:",
    round(best_row["Validation FPR"], 2),
    "%"
)

print(
    "Precision:",
    round(best_row["Precision"], 4)
)

print(
    "Recall:",
    round(best_row["Recall"], 4)
)

print(
    "F1 Score:",
    round(best_row["F1 Score"], 4)
)

# =====================================================
# 8. SAVE SELECTED CONFIGURATION
# =====================================================

# Do not evaluate repeatedly on the old test set.
# This experiment is for validation-based optimization.

selected_config = {
    "algorithm": "Local Outlier Factor",
    "metric": "manhattan",
    "n_neighbors": best_neighbors,
    "leaf_size": best_leaf_size,
    "threshold": best_threshold,
    "target_fpr": float(best_row["Target FPR"]),
    "features": features
}

with open(
    "models/lof_selected_config.pkl",
    "wb"
) as file:

    pickle.dump(selected_config, file)

# Save selected validation result
selected_result = pd.DataFrame([best_row])

selected_result.to_csv(
    "outputs/model_analysis/lof_parameter_best_validation.csv",
    index=False
)

print("\n========== SAVED FILES ==========")

print(
    "outputs/model_analysis/lof_parameter_results.csv"
)

print(
    "outputs/model_analysis/lof_parameter_best_validation.csv"
)

print("models/lof_selected_config.pkl")

print("\nLOF Parameter Optimization Completed!")
