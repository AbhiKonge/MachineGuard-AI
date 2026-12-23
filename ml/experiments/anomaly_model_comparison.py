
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
    / "anomaly_model_comparison.csv"
)

# Load dataset
df = pd.read_csv(DATA_PATH)

print("Dataset Loaded:", df.shape)

# Sensor features
features = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]"
]

# Use only normal records for training
normal_data = df[df["Machine failure"] == 0][features]

normal_train, normal_test = train_test_split(
    normal_data,
    test_size=0.20,
    random_state=42
)

# Prepare evaluation data
failure_data = df[df["Machine failure"] == 1][features]

X_test = pd.concat(
    [normal_test, failure_data],
    ignore_index=True
)

y_test = np.array(
    [0] * len(normal_test) + [1] * len(failure_data)
)

print("Normal Training Records:", len(normal_train))
print("Evaluation Records:", len(X_test))

# Parameters to compare
n_estimators_values = [100, 200, 300]

max_samples_values = [256, 512, 1024, "auto"]

max_features_values = [0.8, 1.0]

results = []

total_models = (
    len(n_estimators_values)
    * len(max_samples_values)
    * len(max_features_values)
)

model_count = 0

print("\nStarting Isolation Forest Comparison...")

# Train and evaluate every configuration
for n_estimators in n_estimators_values:

    for max_samples in max_samples_values:

        for max_features in max_features_values:

            model_count += 1

            print(
                f"\nTraining Model {model_count}/{total_models}"
            )

            model = IsolationForest(
                n_estimators=n_estimators,
                max_samples=max_samples,
                max_features=max_features,
                contamination="auto",
                random_state=42,
                n_jobs=-1
            )

            # Train using normal records only
            model.fit(normal_train)

            # Default anomaly prediction
            predictions = model.predict(X_test)

            # Convert +1 normal, -1 anomaly into 0 and 1
            y_pred = (predictions == -1).astype(int)

            # Calculate metrics
            precision = precision_score(
                y_test, y_pred, zero_division=0
            )

            recall = recall_score(
                y_test, y_pred, zero_division=0
            )

            f1 = f1_score(
                y_test, y_pred, zero_division=0
            )

            tn, fp, fn, tp = confusion_matrix(
                y_test, y_pred, labels=[0, 1]
            ).ravel()

            results.append({
                "n_estimators": n_estimators,
                "max_samples": max_samples,
                "max_features": max_features,
                "Precision": precision,
                "Recall": recall,
                "F1": f1,
                "False Alarms": fp,
                "Detected Failures": tp,
                "Missed Failures": fn,
                "True Negatives": tn
            })

# Convert results into DataFrame
results_df = pd.DataFrame(results)

# Sort by F1 score
results_df = results_df.sort_values(
    by="F1",
    ascending=False
)

# Save comparison results
OUTPUT_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

results_df.to_csv(
    OUTPUT_PATH,
    index=False
)

print("\n========== MODEL COMPARISON RESULTS ==========")

print(
    results_df[
        [
            "n_estimators",
            "max_samples",
            "max_features",
            "Precision",
            "Recall",
            "F1",
            "False Alarms",
            "Detected Failures"
        ]
    ].to_string(index=False)
)

print("\n========== BEST CONFIGURATION ==========")

print(results_df.iloc[0])

print("\nComparison Completed Successfully!")
print("Results saved to:", OUTPUT_PATH)
