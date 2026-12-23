
import pandas as pd
import joblib

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.ensemble import IsolationForest
from sklearn.metrics import confusion_matrix, classification_report

# ---------------------------------------
# 1. PROJECT PATHS
# ---------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "raw" / "ai4i2020.csv"

MODEL_DIR = BASE_DIR / "models"

OUTPUT_DIR = BASE_DIR / "outputs" / "model_analysis"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------
# 2. LOAD DATA
# ---------------------------------------

df = pd.read_csv(DATA_PATH)

print("Original Dataset Loaded:", df.shape)

# ---------------------------------------
# 3. SELECT SENSOR FEATURES
# ---------------------------------------

features = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]"
]

X = df[features]

# ---------------------------------------
# 4. SPLIT NORMAL RECORDS
# ---------------------------------------

normal_data = df[df["Machine failure"] == 0][features]

normal_train, normal_test = train_test_split(
    normal_data,
    test_size=0.20,
    random_state=42
)

# ---------------------------------------
# 5. CREATE TEST DATA
# ---------------------------------------

# Held-out normal records
# Target 0 = Normal
X_test_normal = normal_test.copy()

# Failure records
# Target 1 = Failure
X_test_failure = df[
    df["Machine failure"] == 1
][features].copy()

# Combine normal and failure records
X_test = pd.concat(
    [X_test_normal, X_test_failure],
    ignore_index=True
)

y_test = pd.Series(
    [0] * len(X_test_normal) +
    [1] * len(X_test_failure)
)

print("\nNormal Training Records:", len(normal_train))
print("Normal Testing Records:", len(X_test_normal))
print("Failure Testing Records:", len(X_test_failure))

# ---------------------------------------
# 6. TRAIN ISOLATION FOREST
# ---------------------------------------

model = IsolationForest(
    n_estimators=200,
    contamination="auto",
    random_state=42,
    n_jobs=-1
)

print("\nTraining Isolation Forest...")

model.fit(normal_train)

print("Training Completed!")

# ---------------------------------------
# 7. PREDICT ANOMALIES
# ---------------------------------------

predictions = model.predict(X_test)

# Isolation Forest:
#  1 = Normal
# -1 = Anomaly

y_pred = (predictions == -1).astype(int)

# ---------------------------------------
# 8. EVALUATE RESULTS
# ---------------------------------------

print("\n========== ANOMALY EVALUATION ==========")

print("Confusion Matrix:")

print(confusion_matrix(
    y_test,
    y_pred,
    labels=[0, 1]
))

print("\nClassification Report:")

print(classification_report(
    y_test,
    y_pred,
    target_names=["Normal", "Failure"],
    zero_division=0
))

# ---------------------------------------
# 9. SAVE MODEL
# ---------------------------------------

MODEL_PATH = MODEL_DIR / "machine_anomaly_model.pkl"

joblib.dump(model, MODEL_PATH)

print("\nAnomaly Model Saved Successfully!")

print("Model Location:", MODEL_PATH)

# ---------------------------------------
# 10. SAVE TEST RESULTS
# ---------------------------------------

results = X_test.copy()

results["Actual Status"] = y_test.values

results["Anomaly Prediction"] = y_pred

results["Anomaly Score"] = model.decision_function(X_test)

results_path = OUTPUT_DIR / "anomaly_test_results.csv"

results.to_csv(results_path, index=False)

print("\nTest Results Saved:", results_path)
