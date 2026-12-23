
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "raw" / "ai4i2020.csv"

OUTPUT_DIR = BASE_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load original dataset
df = pd.read_csv(DATA_PATH)

print("Original Dataset Shape:", df.shape)

# ----------------------------------
# LEVEL 1: FAILURE PREDICTION
# ----------------------------------

level1_features = [
    "Type",
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]"
]

target = "Machine failure"

level1_data = df[level1_features + [target]].copy()

level1_path = OUTPUT_DIR / "level1_data.csv"

level1_data.to_csv(level1_path, index=False)

print("\nLevel 1 Dataset Shape:", level1_data.shape)
print("Level 1 Failure Distribution:")
print(level1_data[target].value_counts())

# ----------------------------------
# LEVEL 2: ANOMALY DETECTION
# ----------------------------------

level2_features = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]"
]

# Initially use normal records to learn
# normal machine behavior
normal_data = df[df["Machine failure"] == 0]

level2_data = normal_data[level2_features].copy()

level2_path = OUTPUT_DIR / "level2_normal_data.csv"

level2_data.to_csv(level2_path, index=False)

print("\nLevel 2 Normal Dataset Shape:", level2_data.shape)

print("\nData preparation completed successfully!")
