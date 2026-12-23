
import pandas as pd
import joblib

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline

from sklearn.ensemble import (
    RandomForestClassifier,
    GradientBoostingClassifier
)

from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    average_precision_score
)

from sklearn.utils.class_weight import compute_sample_weight

# ---------------------------------------
# 1. PROJECT PATHS
# ---------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "level1_data.csv"

OUTPUT_DIR = BASE_DIR / "outputs" / "model_analysis"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------
# 2. LOAD DATA
# ---------------------------------------

df = pd.read_csv(DATA_PATH)

X = df.drop("Machine failure", axis=1)

y = df["Machine failure"]

# ---------------------------------------
# 3. TRAIN TEST SPLIT
# ---------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# ---------------------------------------
# 4. PREPROCESSING
# ---------------------------------------

categorical_features = ["Type"]

# Logistic Regression needs scaled numerical
# features for better optimization.

numeric_features = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]"
]

preprocessor = ColumnTransformer(
    transformers=[
        (
            "type_encoder",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        ),
        (
            "numeric_scaler",
            StandardScaler(),
            numeric_features
        )
    ]
)

# ---------------------------------------
# 5. DEFINE MODELS
# ---------------------------------------

models = {
    "Random Forest": RandomForestClassifier(
        n_estimators=200,
        max_depth=15,
        min_samples_split=5,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    ),

    "Logistic Regression": LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        random_state=42
    ),

    "Decision Tree": DecisionTreeClassifier(
        max_depth=10,
        min_samples_split=10,
        class_weight="balanced",
        random_state=42
    ),

    "Gradient Boosting": GradientBoostingClassifier(
        n_estimators=150,
        learning_rate=0.05,
        max_depth=3,
        random_state=42
    )
}

results = []

# ---------------------------------------
# 6. TRAIN AND EVALUATE
# ---------------------------------------

for name, classifier in models.items():

    print(f"\nTraining {name}...")

    model = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("classifier", classifier)
        ]
    )

    if name == "Gradient Boosting":

        sample_weights = compute_sample_weight(
            class_weight="balanced",
            y=y_train
        )

        model.fit(
            X_train,
            y_train,
            classifier__sample_weight=sample_weights
        )

    else:

        model.fit(X_train, y_train)

    y_pred = model.predict(X_test)

    y_prob = model.predict_proba(X_test)[:, 1]

    accuracy = accuracy_score(y_test, y_pred)

    precision = precision_score(
        y_test,
        y_pred,
        zero_division=0
    )

    recall = recall_score(
        y_test,
        y_pred,
        zero_division=0
    )

    f1 = f1_score(
        y_test,
        y_pred,
        zero_division=0
    )

    pr_auc = average_precision_score(
        y_test,
        y_prob
    )

    print(f"{name} completed!")

    results.append({
        "Model": name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1 Score": f1,
        "PR-AUC": pr_auc
    })

# ---------------------------------------
# 7. DISPLAY COMPARISON
# ---------------------------------------

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="PR-AUC",
    ascending=False
)

print("\n========== MODEL COMPARISON ==========")

print(results_df.to_string(index=False))

# ---------------------------------------
# 8. SAVE RESULTS
# ---------------------------------------

results_path = OUTPUT_DIR / "model_comparison.csv"

results_df.to_csv(
    results_path,
    index=False
)

print("\nComparison Saved Successfully!")

print("Results Location:", results_path)
