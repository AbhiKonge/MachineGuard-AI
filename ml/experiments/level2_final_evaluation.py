
import os
import pandas as pd
import matplotlib.pyplot as plt

# Create output folder
OUTPUT_DIR = "outputs/model_analysis"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# --------------------------------------------------
# 1. CONSOLIDATED EXPERIMENT RESULTS
# --------------------------------------------------

results = [
    {
        "Experiment": "Isolation Forest Baseline",
        "Evaluation Setup": "Original test split",
        "Precision": 0.3776,
        "Recall": 0.8053,
        "F1 Score": 0.5141,
        "False Alarms": 450,
        "Failures Detected": 273
    },
    {
        "Experiment": "Best Parameter Configuration",
        "Evaluation Setup": "Parameter comparison test split",
        "Precision": 0.4196,
        "Recall": 0.7463,
        "F1 Score": 0.5372,
        "False Alarms": 350,
        "Failures Detected": 253
    },
    {
        "Experiment": "Validation-Based Threshold",
        "Evaluation Setup": "Separate validation and test split",
        "Precision": 0.3069,
        "Recall": 0.6824,
        "F1 Score": 0.4234,
        "False Alarms": 262,
        "Failures Detected": 116
    },
]

# False alarm control results
false_alarm_results = [
    {
        "Target FPR": 5,
        "Actual FPR": 6.41,
        "Precision": 0.376,
        "Recall": 0.329,
        "F1 Score": 0.351,
        "False Alarms": 93,
        "Failures Detected": 56
    },
    {
        "Target FPR": 10,
        "Actual FPR": 12.00,
        "Precision": 0.333,
        "Recall": 0.512,
        "F1 Score": 0.404,
        "False Alarms": 174,
        "Failures Detected": 87
    },
    {
        "Target FPR": 15,
        "Actual FPR": 19.03,
        "Precision": 0.305,
        "Recall": 0.712,
        "F1 Score": 0.427,
        "False Alarms": 276,
        "Failures Detected": 121
    },
    {
        "Target FPR": 20,
        "Actual FPR": 23.72,
        "Precision": 0.276,
        "Recall": 0.771,
        "F1 Score": 0.406,
        "False Alarms": 344,
        "Failures Detected": 131
    }
]

# Save consolidated experiment table
summary_df = pd.DataFrame(results)
summary_df.to_csv(
    f"{OUTPUT_DIR}/level2_experiment_summary.csv",
    index=False
)

print("\n========== LEVEL 2 EXPERIMENT SUMMARY ==========")
print(summary_df.to_string(index=False))

# Save false alarm control table
fpr_df = pd.DataFrame(false_alarm_results)
fpr_df.to_csv(
    f"{OUTPUT_DIR}/false_alarm_control_summary.csv",
    index=False
)

print("\n========== FALSE ALARM CONTROL SUMMARY ==========")
print(fpr_df.to_string(index=False))


# --------------------------------------------------
# 2. GRAPH: PRECISION, RECALL AND F1
# --------------------------------------------------

plt.figure(figsize=(9, 5))

plt.plot(
    fpr_df["Target FPR"],
    fpr_df["Precision"],
    marker="o",
    label="Precision"
)

plt.plot(
    fpr_df["Target FPR"],
    fpr_df["Recall"],
    marker="o",
    label="Recall"
)

plt.plot(
    fpr_df["Target FPR"],
    fpr_df["F1 Score"],
    marker="o",
    label="F1 Score"
)

plt.xlabel("Target False Positive Rate (%)")
plt.ylabel("Score")
plt.title("Isolation Forest: False Alarm Control")
plt.xticks([5, 10, 15, 20])
plt.ylim(0, 1)
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    f"{OUTPUT_DIR}/level2_metrics_comparison.png",
    dpi=300
)

plt.show()


# --------------------------------------------------
# 3. GRAPH: TARGET FPR VS ACTUAL FPR
# --------------------------------------------------

plt.figure(figsize=(9, 5))

plt.plot(
    fpr_df["Target FPR"],
    fpr_df["Actual FPR"],
    marker="o",
    label="Actual Test FPR"
)

plt.plot(
    [5, 20],
    [5, 20],
    linestyle="--",
    label="Ideal FPR"
)

plt.xlabel("Target FPR (%)")
plt.ylabel("Actual Test FPR (%)")
plt.title("Target vs Actual False Alarm Rate")
plt.xticks([5, 10, 15, 20])
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    f"{OUTPUT_DIR}/level2_false_alarm_comparison.png",
    dpi=300
)

plt.show()

print("\nEvaluation completed successfully!")
print("Files saved inside:", OUTPUT_DIR)
