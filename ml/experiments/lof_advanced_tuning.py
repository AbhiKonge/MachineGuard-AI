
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
# 1. LOAD DATA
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
# 2. SAME DATA SPLIT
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

X_test_normal = scaler.transform(normal_test)
X_test_failure = scaler.transform(failure_test)

X_val = np.vstack([
    X_val_normal,
    X_val_failure
])

y_val = np.concatenate([
    np.zeros(len(X_val_normal)),
    np.ones(len(X_val_failure))
]).astype(int)

X_test = np.vstack([
    X_test_normal,
    X_test_failure
])

y_test = np.concatenate([
    np.zeros(len(X_test_normal)),
    np.ones(len(X_test_failure))
]).astype(int)

# =====================================================
# 4. ADVANCED LOF PARAMETERS
# =====================================================

neighbors_list = [
    5, 10, 15, 20, 25, 30,
    40, 50, 75, 100, 150
]

target_fpr_list = [
    5, 8, 10, 12, 15, 18, 20
]

metric_list = [
    "minkowski",
    "manhattan",
    "euclidean"
]

results = []

total_experiments = (
    len(neighbors_list)
    * len(target_fpr_list)
    * len(metric_list)
)

experiment_count = 0

print("\n========== ADVANCED LOF TUNING ==========")
print("Total experiments:", total_experiments)

# =====================================================
# 5. TRAIN AND EVALUATE CONFIGURATIONS
# =====================================================

for metric in metric_list:

    for neighbors in neighbors_list:

        experiment_count += 1

        print(
            f"\nExperiment {experiment_count}: "
            f"Neighbors={neighbors}, Metric={metric}"
        )

        lof = LocalOutlierFactor(
            n_neighbors=neighbors,
            novelty=True,
            metric=metric,
            leaf_size=30,
            contamination="auto",
            n_jobs=-1
        )

        lof.fit(X_train)

        normal_scores = -lof.score_samples(
            X_val_normal
        )

        validation_scores = -lof.score_samples(
            X_val
        )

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
                "metric": metric,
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
print(results_df.head(20).to_string(index=False))

os.makedirs("outputs/model_analysis", exist_ok=True)
os.makedirs("models", exist_ok=True)

results_df.to_csv(
    "outputs/model_analysis/lof_advanced_results.csv",
    index=False
)

# =====================================================
# 7. SELECT BEST CONFIGURATION
# Highest validation F1 across all experiments
# =====================================================

best_row = results_df.iloc[0]

best_neighbors = int(best_row["n_neighbors"])
best_metric = best_row["metric"]
best_threshold = float(best_row["Threshold"])

print("\n========== BEST LOF CONFIGURATION ==========")
print("Neighbors:", best_neighbors)
print("Metric:", best_metric)
print("Target FPR:", best_row["Target FPR"])
print("Threshold:", best_threshold)
print("Validation FPR:", round(best_row["Validation FPR"], 2), "%")
print("Precision:", round(best_row["Precision"], 4))
print("Recall:", round(best_row["Recall"], 4))
print("F1 Score:", round(best_row["F1 Score"], 4))

# =====================================================
# 8. TRAIN SELECTED MODEL
# =====================================================

best_model = LocalOutlierFactor(
    n_neighbors=best_neighbors,
    novelty=True,
    metric=best_metric,
    leaf_size=30,
    contamination="auto",
    n_jobs=-1
)

best_model.fit(X_train)

# =====================================================
# 9. FINAL TEST EVALUATION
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

cm = confusion_matrix(
    y_test,
    test_predictions
)

tn, fp, fn, tp = cm.ravel()

test_fpr = (
    fp / len(X_test_normal)
) * 100

print("\n========== FINAL TEST RESULTS ==========")
print("Precision:", round(precision, 4))
print("Recall:", round(recall, 4))
print("F1 Score:", round(f1, 4))

print("\nConfusion Matrix:")
print(cm)

print("\nFalse Alarms:", fp)
print("Failures Detected:", tp)
print("Failures Missed:", fn)
print("Actual Test FPR:", round(test_fpr, 2), "%")

# =====================================================
# 10. SAVE SELECTED MODEL
# =====================================================

model_bundle = {
    "algorithm": "Local Outlier Factor",
    "model": best_model,
    "scaler": scaler,
    "threshold": best_threshold,
    "features": features,
    "n_neighbors": best_neighbors,
    "metric": best_metric
}

with open(
    "models/best_anomaly_model.pkl",
    "wb"
) as file:
    pickle.dump(model_bundle, file)

final_result = pd.DataFrame([{
    "Algorithm": "LOF",
    "n_neighbors": best_neighbors,
    "metric": best_metric,
    "Target FPR": best_row["Target FPR"],
    "Threshold": best_threshold,
    "Precision": precision,
    "Recall": recall,
    "F1 Score": f1,
    "TN": tn,
    "FP": fp,
    "FN": fn,
    "TP": tp,
    "Test FPR": test_fpr
}])

final_result.to_csv(
    "outputs/model_analysis/lof_advanced_final_result.csv",
    index=False
)

print("\n========== SAVED FILES ==========")
print("outputs/model_analysis/lof_advanced_results.csv")
print("outputs/model_analysis/lof_advanced_final_result.csv")
print("models/best_anomaly_model.pkl")

print("\nAdvanced LOF Tuning Completed!")
