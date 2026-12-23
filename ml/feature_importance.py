
import joblib
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

# ---------------------------------------
# 1. PROJECT PATHS
# ---------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "models" / "machine_failure_model.pkl"

OUTPUT_DIR = BASE_DIR / "outputs" / "model_analysis"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------
# 2. LOAD TRAINED MODEL
# ---------------------------------------

model = joblib.load(MODEL_PATH)

print("Trained Model Loaded Successfully!")

# ---------------------------------------
# 3. GET RANDOM FOREST CLASSIFIER
# ---------------------------------------

rf_model = model.named_steps["classifier"]

# ---------------------------------------
# 4. GET FEATURE NAMES
# ---------------------------------------

preprocessor = model.named_steps["preprocessor"]

feature_names = preprocessor.get_feature_names_out()

# ---------------------------------------
# 5. GET FEATURE IMPORTANCE
# ---------------------------------------

importance_values = rf_model.feature_importances_

# ---------------------------------------
# 6. CREATE DATAFRAME
# ---------------------------------------

importance_df = pd.DataFrame({
    "Feature": feature_names,
    "Importance": importance_values
})

# Remove pipeline naming prefixes
importance_df["Feature"] = importance_df["Feature"].str.replace(
    "type_encoder__", "", regex=False
)

importance_df["Feature"] = importance_df["Feature"].str.replace(
    "remainder__", "", regex=False
)

# Sort from highest to lowest importance
importance_df = importance_df.sort_values(
    by="Importance",
    ascending=False
)

# ---------------------------------------
# 7. DISPLAY RESULTS
# ---------------------------------------

print("\n========== FEATURE IMPORTANCE ==========")

print(importance_df.to_string(index=False))

# ---------------------------------------
# 8. SAVE RESULTS
# ---------------------------------------

csv_path = OUTPUT_DIR / "feature_importance.csv"

importance_df.to_csv(csv_path, index=False)

# ---------------------------------------
# 9. CREATE BAR CHART
# ---------------------------------------

plt.figure(figsize=(10, 6))

plt.barh(
    importance_df["Feature"],
    importance_df["Importance"]
)

plt.xlabel("Importance Score")

plt.ylabel("Machine Parameters")

plt.title("MachineGuard AI - Feature Importance")

plt.gca().invert_yaxis()

plt.tight_layout()

chart_path = OUTPUT_DIR / "feature_importance.png"

plt.savefig(chart_path, dpi=300)

plt.show()

print("\nAnalysis Saved Successfully!")

print("CSV:", csv_path)

print("Chart:", chart_path)
