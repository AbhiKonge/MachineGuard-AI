
# ==========================================
# MachineGuard AI
# Step 3: Exploratory Data Analysis
# ==========================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Project paths
DATA_PATH = Path("data/raw/ai4i2020.csv")
OUTPUT_PATH = Path("outputs/eda")

OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(DATA_PATH)

print("\n========== DATASET OVERVIEW ==========")

print("Dataset Shape:", df.shape)

print("\nFirst 5 Records:")
print(df.head())

print("\nColumn Names:")
print(df.columns.tolist())

print("\nDataset Information:")
df.info()

print("\n========== STATISTICAL SUMMARY ==========")

print(df.describe())

# Check missing values
print("\n========== MISSING VALUES ==========")

print(df.isnull().sum())

# Check duplicate records
print("\n========== DUPLICATE RECORDS ==========")

print("Duplicate rows:", df.duplicated().sum())

# Machine failure distribution
print("\n========== FAILURE DISTRIBUTION ==========")

failure_counts = df["Machine failure"].value_counts()

print(failure_counts)

print("\nFailure Percentage:")

print(
    df["Machine failure"]
    .value_counts(normalize=True)
    * 100
)

# Failure mode analysis
failure_modes = ["TWF", "HDF", "PWF", "OSF", "RNF"]

print("\n========== FAILURE MODES ==========")

print(df[failure_modes].sum())

# ==========================================
# VISUALIZATION 1: FAILURE DISTRIBUTION
# ==========================================

plt.figure(figsize=(8, 5))

sns.countplot(
    data=df,
    x="Machine failure"
)

plt.title("Machine Failure Distribution")
plt.xlabel("Machine Failure (0 = No, 1 = Yes)")
plt.ylabel("Number of Records")

plt.savefig(
    OUTPUT_PATH / "failure_distribution.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

# ==========================================
# VISUALIZATION 2: FAILURE MODE DISTRIBUTION
# ==========================================

mode_counts = df[failure_modes].sum()

plt.figure(figsize=(9, 5))

sns.barplot(
    x=mode_counts.index,
    y=mode_counts.values
)

plt.title("Distribution of Machine Failure Modes")
plt.xlabel("Failure Mode")
plt.ylabel("Number of Records")

plt.savefig(
    OUTPUT_PATH / "failure_modes.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

# ==========================================
# VISUALIZATION 3: SENSOR CORRELATION
# ==========================================

numeric_features = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]",
    "Machine failure"
]

correlation = df[numeric_features].corr()

plt.figure(figsize=(10, 7))

sns.heatmap(
    correlation,
    annot=True,
    cmap="coolwarm",
    fmt=".2f"
)

plt.title("Sensor Feature Correlation Heatmap")

plt.savefig(
    OUTPUT_PATH / "correlation_heatmap.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

# ==========================================
# VISUALIZATION 4: SENSOR DISTRIBUTIONS
# ==========================================

sensor_features = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]"
]

for feature in sensor_features:

    plt.figure(figsize=(8, 5))

    sns.histplot(
        data=df,
        x=feature,
        kde=True
    )

    plt.title(f"Distribution of {feature}")

    plt.savefig(
        OUTPUT_PATH / f"{feature}_distribution.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.show()

# ==========================================
# VISUALIZATION 5: FAILURE VS SENSOR VALUES
# ==========================================

for feature in sensor_features:

    plt.figure(figsize=(8, 5))

    sns.boxplot(
        data=df,
        x="Machine failure",
        y=feature
    )

    plt.title(f"{feature} vs Machine Failure")

    plt.savefig(
        OUTPUT_PATH / f"{feature}_failure_boxplot.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.show()

# ==========================================
# VISUALIZATION 6: FAILURE RATE BY TYPE
# ==========================================

failure_by_type = (
    df.groupby("Type")["Machine failure"]
    .mean()
    * 100
)

plt.figure(figsize=(8, 5))

sns.barplot(
    x=failure_by_type.index,
    y=failure_by_type.values
)

plt.title("Machine Failure Rate by Product Type")
plt.xlabel("Machine Type")
plt.ylabel("Failure Rate (%)")

plt.savefig(
    OUTPUT_PATH / "failure_by_type.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("\nEDA completed successfully!")

print("Charts saved inside:", OUTPUT_PATH)
