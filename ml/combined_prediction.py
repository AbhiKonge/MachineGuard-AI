
import joblib
import pandas as pd

# ==========================================
# 1. LOAD TRAINED MODELS
# ==========================================

print("Loading MachineGuard AI models...")

failure_model = joblib.load(
    "models/machine_failure_model.pkl"
)

lof_bundle = joblib.load(
    "models/lof_balanced_fresh_holdout.pkl"
)

lof_model = lof_bundle["model"]
lof_scaler = lof_bundle["scaler"]
lof_threshold = lof_bundle["threshold"]

print("Both models loaded successfully!")


# ==========================================
# 2. DEFINE INPUT FEATURES
# ==========================================

failure_features = [
    "Type",
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]"
]

anomaly_features = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]"
]


# ==========================================
# 3. COMBINED PREDICTION FUNCTION
# ==========================================

def predict_machine(
    machine_type,
    air_temperature,
    process_temperature,
    rotational_speed,
    torque,
    tool_wear
):

    # --------------------------------------
    # Prepare input
    # --------------------------------------

    sensor_values = {
        "Air temperature [K]": air_temperature,
        "Process temperature [K]": process_temperature,
        "Rotational speed [rpm]": rotational_speed,
        "Torque [Nm]": torque,
        "Tool wear [min]": tool_wear
    }

    level1_input = pd.DataFrame([{
        "Type": machine_type,
        **sensor_values
    }], columns=failure_features)

    level2_input = pd.DataFrame(
        [sensor_values],
        columns=anomaly_features
    )

    # --------------------------------------
    # LEVEL 1: RANDOM FOREST
    # --------------------------------------

    probabilities = failure_model.predict_proba(
        level1_input
    )[0]

    classes = list(failure_model.classes_)
    failure_index = classes.index(1)

    failure_probability = float(
        probabilities[failure_index]
    )

    # Initial display categories.
    # These are not yet validated operational thresholds.

    if failure_probability >= 0.60:
        risk_level = "High"
    elif failure_probability >= 0.30:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    # --------------------------------------
    # LEVEL 2: LOF ANOMALY DETECTION
    # --------------------------------------

    scaled_input = lof_scaler.transform(
        level2_input
    )

    anomaly_score = float(
        -lof_model.score_samples(scaled_input)[0]
    )

    if anomaly_score >= lof_threshold:
        anomaly_status = "Anomalous"
    else:
        anomaly_status = "Normal"

    # --------------------------------------
    # COMBINED MACHINE CONDITION
    # --------------------------------------

    if risk_level == "High" and anomaly_status == "Anomalous":
        machine_condition = "High Concern"

    elif risk_level == "High" or anomaly_status == "Anomalous":
        machine_condition = "Needs Inspection"

    else:
        machine_condition = "No Strong Warning"

    # --------------------------------------
    # RETURN RESULTS
    # --------------------------------------

    return {
        "failure_probability": round(
            failure_probability * 100, 2
        ),
        "failure_risk": risk_level,
        "anomaly_score": round(anomaly_score, 4),
        "anomaly_status": anomaly_status,
        "machine_condition": machine_condition
    }


# ==========================================
# 4. TEST WITH SAMPLE SENSOR READINGS
# ==========================================

if __name__ == "__main__":

    result = predict_machine(
        machine_type="M",
        air_temperature=300.5,
        process_temperature=310.0,
        rotational_speed=1500,
        torque=40.0,
        tool_wear=100
    )

    print("\n========== MACHINEGUARD AI RESULTS ==========")

    print(
        "Failure Probability:",
        result["failure_probability"], "%"
    )

    print(
        "Failure Risk:",
        result["failure_risk"]
    )

    print(
        "Anomaly Score:",
        result["anomaly_score"]
    )

    print(
        "Anomaly Status:",
        result["anomaly_status"]
    )

    print(
        "Overall Machine Condition:",
        result["machine_condition"]
    )

    print("\n==============================================")
