
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix, precision_score, recall_score, f1_score

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "raw" / "ai4i2020.csv"
MODEL_PATH = BASE_DIR / "models" / "machine_anomaly_model.pkl"
OUTPUT_PATH = BASE_DIR / "outputs" / "model_analysis" / "threshold_results.csv"

# Load dataset and model
df = pd.read_csv(DATA_PATH)
model = joblib.load(MODEL_PATH)

features = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]"
]

# Separate normal records
normal_data = df[df["Machine failure"] == 0][features]

normal_train, normal_test = train_test_split(
    normal_data,
    test_size=0.20,
    random_state=42
)

# Combine normal testing and failure records
failure_data = df[df["Machine failure"] == 1][features]

X_test = pd.concat(
    [normal_test, failure_data],
    ignore_index=True
)

y_test = np.array(
    [0] * len(normal_test) + [1] * len(failure_data)
)

# Calculate anomaly scores
scores = model.decision_function(X_test)

# Current default threshold
default_predictions = (scores < 0).astype(int)

print("\n========== DEFAULT MODEL ==========")

tn, fp, fn, tp = confusion_matrix(
    y_test, default_predictions, labels=[0, 1]
).ravel()

print(f"True Positives:  {tp}")
print(f"False Negatives: {fn}")
print(f"False Positives: {fp}")
print(f"True Negatives:  {tn}")

# Test different thresholds
thresholds = np.percentile(
    scores, [5, 10, 15, 20, 25, 30, 35, 40]
)

results = []

print("\n========== THRESHOLD ANALYSIS ==========")

print(
    f"{'Threshold':<12}"
    f"{'Precision':<12}"
    f"{'Recall':<12}"
    f"{'F1':<12}"
    f"{'False Alarms':<15}"
    f"{'Detected':<12}"
)

for threshold in thresholds:

    predictions = (scores < threshold).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y_test, predictions, labels=[0, 1]
    ).ravel()

    precision = precision_score(
        y_test, predictions, zero_division=0
    )

    recall = recall_score(
        y_test, predictions, zero_division=0
    )

    f1 = f1_score(
        y_test, predictions, zero_division=0
    )

    print(
        f"{threshold:<12.4f}"
        f"{precision:<12.3f}"
        f"{recall:<12.3f}"
        f"{f1:<12.3f}"
        f"{fp:<15}"
        f"{tp:<12}"
    )

    results.append({
        "Threshold": threshold,
        "Precision": precision,
        "Recall": recall,
        "F1": f1,
        "False Alarms": fp,
        "Detected Failures": tp,
        "Missed Failures": fn,
        "True Negatives": tn
    })

# Save results
results_df = pd.DataFrame(results)

OUTPUT_PATH.parent.mkdir(
    parents=True, exist_ok=True
)

results_df.to_csv(OUTPUT_PATH, index=False)

print("\nThreshold analysis completed!")
print(f"Results saved to: {OUTPUT_PATH}")
