
import pandas as pd
import joblib
import matplotlib.pyplot as plt

from pathlib import Path
from sklearn.model_selection import train_test_split

BASE_DIR = Path(__file__).resolve().parent.parent

df = pd.read_csv(BASE_DIR / "data" / "raw" / "ai4i2020.csv")

model = joblib.load(
    BASE_DIR / "models" / "machine_anomaly_model.pkl"
)

features = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]"
]

normal_data = df[df["Machine failure"] == 0][features]

normal_train, normal_test = train_test_split(
    normal_data,
    test_size=0.20,
    random_state=42
)

failure_data = df[df["Machine failure"] == 1][features]

normal_scores = model.decision_function(normal_test)
failure_scores = model.decision_function(failure_data)

# Plot score distributions
plt.figure(figsize=(10, 6))

plt.hist(
    normal_scores,
    bins=50,
    alpha=0.6,
    label="Normal Records",
    density=True
)

plt.hist(
    failure_scores,
    bins=50,
    alpha=0.6,
    label="Failure Records",
    density=True
)

plt.axvline(
    -0.0142,
    linestyle="--",
    label="Candidate Threshold (-0.0142)"
)

plt.xlabel("Isolation Forest Decision Score")
plt.ylabel("Density")
plt.title("Anomaly Score Distribution: Normal vs Failure Records")

plt.legend()
plt.grid(alpha=0.3)

OUTPUT_DIR = BASE_DIR / "outputs" / "model_analysis"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

plt.savefig(
    OUTPUT_DIR / "anomaly_score_distribution.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
