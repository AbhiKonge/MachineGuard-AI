
import pandas as pd
import joblib

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    average_precision_score
)

# ---------------------------------------
# 1. PROJECT PATHS
# ---------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "level1_data.csv"

MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------
# 2. LOAD DATA
# ---------------------------------------

df = pd.read_csv(DATA_PATH)

print("Dataset Loaded:", df.shape)

# ---------------------------------------
# 3. SEPARATE FEATURES AND TARGET
# ---------------------------------------

X = df.drop("Machine failure", axis=1)

y = df["Machine failure"]

print("\nInput Features:")
print(X.columns.tolist())

print("\nTarget Distribution:")
print(y.value_counts())

# ---------------------------------------
# 4. TRAIN TEST SPLIT
# ---------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining Records:", len(X_train))
print("Testing Records:", len(X_test))

# ---------------------------------------
# 5. ENCODE MACHINE TYPE
# ---------------------------------------

categorical_features = ["Type"]

preprocessor = ColumnTransformer(
    transformers=[
        (
            "type_encoder",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        )
    ],
    remainder="passthrough"
)

# ---------------------------------------
# 6. CREATE RANDOM FOREST
# ---------------------------------------

rf_model = RandomForestClassifier(
    n_estimators=200,
    max_depth=15,
    min_samples_split=5,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

# ---------------------------------------
# 7. CREATE ML PIPELINE
# ---------------------------------------

model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("classifier", rf_model)
    ]
)

# ---------------------------------------
# 8. TRAIN MODEL
# ---------------------------------------

print("\nTraining Random Forest Model...")

model.fit(X_train, y_train)

print("Training Completed!")

# ---------------------------------------
# 9. MAKE PREDICTIONS
# ---------------------------------------

y_pred = model.predict(X_test)

y_prob = model.predict_proba(X_test)[:, 1]

# ---------------------------------------
# 10. EVALUATE MODEL
# ---------------------------------------

print("\n========== MODEL EVALUATION ==========")

print("Accuracy:", accuracy_score(y_test, y_pred))

print("Precision:", precision_score(y_test, y_pred, zero_division=0))

print("Recall:", recall_score(y_test, y_pred, zero_division=0))

print("F1 Score:", f1_score(y_test, y_pred, zero_division=0))

print("PR-AUC:", average_precision_score(y_test, y_prob))

print("\nConfusion Matrix:")

print(confusion_matrix(y_test, y_pred))

print("\nClassification Report:")

print(classification_report(
    y_test,
    y_pred,
    target_names=["Normal", "Failure"],
    zero_division=0
))

# ---------------------------------------
# 11. SAVE TRAINED MODEL
# ---------------------------------------

MODEL_PATH = MODEL_DIR / "machine_failure_model.pkl"

joblib.dump(model, MODEL_PATH)

print("\nModel Saved Successfully!")

print("Model Location:", MODEL_PATH)
