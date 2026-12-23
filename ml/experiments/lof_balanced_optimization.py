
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
    f1_score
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
# 2. DATA SPLIT
# Keep exactly the same split as previous experiments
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
# Fit only on normal training data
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
# 4. EXPERIMENT CONFIGURATIONS
# =====================================================

neighbors_list = [
    10, 15, 20, 25, 30, 35,
    40, 45, 50, 60, 75, 100
]

# Different distance calculations
distance_configs = [
    {
        "name": "manhattan",
        "metric": "manhattan",
        "p": 2
    },
    {
        "name": "euclidean",
        "metric": "euclidean",
        "p": 2
    },
    {
        "name": "minkowski_p1.5",
        "metric": "minkowski",
        "p": 1.5
    },
    {
        "name": "minkowski_p3",
        "metric": "minkowski",
        "p": 3
    }
]

target_fpr_list = [5, 8, 10, 12, 15]

total_models = (
    len(neighbors_list) * len(distance_configs)
)

total_evaluations = (
    total_models * len(target_fpr_list)
)

results = []

print("\n========== BALANCED LOF OPTIMIZATION ==========")
print("Total models:", total_models)
print("Total threshold evaluations:", total_evaluations)

# =====================================================
# 5. TRAIN LOF MODELS
# =====================================================

model_number = 0

for distance in distance_configs:

    for neighbors in neighbors_list:

        model_number += 1

        print(
            f"\nModel {model_number}/{total_models}"
        )

        print("Neighbors:", neighbors)
        print("Distance:", distance["name"])

        lof = LocalOutlierFactor(
            n_neighbors=neighbors,
            metric=distance["metric"],
            p=distance["p"],
            novelty=True,
            contamination="auto",
            n_jobs=-1
        )

        lof.fit(X_train)

        # Higher score means more anomalous
        normal_scores = -lof.score_samples(
            X_val_normal
        )

        validation_scores = -lof.score_samples(
            X_val
        )

        # Evaluate different thresholds
        for target_fpr in target_fpr_list:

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
                "distance": distance["name"],
                "metric": distance["metric"],
                "p": distance["p"],
                "Target FPR": target_fpr,
                "Threshold": threshold,
                "Validation FPR": actual_fpr,
                "Precision": precision,
                "Recall": recall,
                "F1 Score": f1
            })

# =====================================================
# 6. VALIDATION COMPARISON
# =====================================================

results_df = pd.DataFrame(results)

# Balanced selection:
# 1. Highest F1
# 2. Higher recall if F1 is tied
# 3. Lower validation FPR if both are tied

results_df = results_df.sort_values(
    by=[
        "F1 Score",
        "Recall",
        "Validation FPR"
    ],
    ascending=[
        False,
        False,
        True
    ]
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
    "outputs/model_analysis/lof_balanced_results.csv",
    index=False
)

# =====================================================
# 7. SELECT BEST CONFIGURATION
# =====================================================

best_row = results_df.iloc[0]

best_neighbors = int(
    best_row["n_neighbors"]
)

best_distance = best_row["distance"]

best_metric = best_row["metric"]

best_p = float(
    best_row["p"]
)

best_threshold = float(
    best_row["Threshold"]
)

print("\n========== BEST BALANCED LOF CONFIGURATION ==========")

print("Neighbors:", best_neighbors)
print("Distance:", best_distance)
print("Metric:", best_metric)
print("p:", best_p)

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
# 8. SAVE SELECTED MODEL CONFIGURATION
# No test evaluation in this experiment
# =====================================================

selected_config = {
    "algorithm": "Local Outlier Factor",
    "n_neighbors": best_neighbors,
    "distance": best_distance,
    "metric": best_metric,
    "p": best_p,
    "threshold": best_threshold,
    "target_fpr": float(best_row["Target FPR"]),
    "features": features
}

with open(
    "models/lof_balanced_candidate_config.pkl",
    "wb"
) as file:

    pickle.dump(selected_config, file)

# Save best validation result
best_result = pd.DataFrame([best_row])

best_result.to_csv(
    "outputs/model_analysis/lof_balanced_best_validation.csv",
    index=False
)

# =====================================================
# 9. SAVE EXPERIMENT SUMMARY
# =====================================================

summary = results_df.groupby(
    "distance"
).agg(
    Best_Validation_F1=("F1 Score", "max"),
    Best_Validation_Recall=("Recall", "max"),
    Best_Validation_Precision=("Precision", "max")
).reset_index()

summary.to_csv(
    "outputs/model_analysis/lof_distance_summary.csv",
    index=False
)

print("\n========== DISTANCE COMPARISON ==========")
print(summary.to_string(index=False))

print("\n========== SAVED FILES ==========")

print(
    "outputs/model_analysis/lof_balanced_results.csv"
)

print(
    "outputs/model_analysis/lof_balanced_best_validation.csv"
)

print(
    "outputs/model_analysis/lof_distance_summary.csv"
)

print(
    "models/lof_balanced_candidate_config.pkl"
)

print("\nBalanced LOF Optimization Completed!")
