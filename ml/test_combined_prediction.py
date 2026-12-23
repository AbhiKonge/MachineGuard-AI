
import pandas as pd

from combined_prediction import predict_machine

# Load original dataset
df = pd.read_csv("data/raw/ai4i2020.csv")

# Select 3 normal and 3 failure-labelled records
normal_samples = df[df["Machine failure"] == 0].head(3)
failure_samples = df[df["Machine failure"] == 1].head(3)

samples = pd.concat(
    [normal_samples, failure_samples]
)

print("\n========== MACHINEGUARD AI BATCH TEST ==========")

for index, row in samples.iterrows():

    result = predict_machine(
        machine_type=row["Type"],
        air_temperature=row["Air temperature [K]"],
        process_temperature=row["Process temperature [K]"],
        rotational_speed=row["Rotational speed [rpm]"],
        torque=row["Torque [Nm]"],
        tool_wear=row["Tool wear [min]"]
    )

    actual = int(row["Machine failure"])

    print(f"\nMachine Record: {index}")
    print("Actual Dataset Label:",
          "Failure" if actual == 1 else "Normal")

    print("Predicted Failure Probability:",
          result["failure_probability"], "%")

    print("Predicted Failure Risk:",
          result["failure_risk"])

    print("Anomaly Score:",
          result["anomaly_score"])

    print("Anomaly Status:",
          result["anomaly_status"])

    print("Overall Condition:",
          result["machine_condition"])

    print("---------------------------------------------")
