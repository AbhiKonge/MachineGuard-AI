
import pandas as pd

# Load previous advanced LOF experiment results
df = pd.read_csv(
    "outputs/model_analysis/lof_advanced_results.csv"
)

# False alarm limits to investigate
fpr_limits = [5, 8, 10, 12, 15, 18, 20]

print("\n========== RECALL OPTIMIZATION ==========")

for limit in fpr_limits:

    # Keep configurations within the validation FPR limit
    eligible = df[
        df["Validation FPR"] <= limit
    ].copy()

    if eligible.empty:
        continue

    # Select highest recall within the limit
    best = eligible.sort_values(
        by=["Recall", "F1 Score"],
        ascending=False
    ).iloc[0]

    print(f"\nValidation FPR Limit: {limit}%")
    print("Neighbors:", int(best["n_neighbors"]))
    print("Metric:", best["metric"])
    print("Target FPR:", best["Target FPR"])
    print("Actual Validation FPR:",
          round(best["Validation FPR"], 2), "%")
    print("Precision:", round(best["Precision"], 4))
    print("Recall:", round(best["Recall"], 4))
    print("F1 Score:", round(best["F1 Score"], 4))

print("\nRecall optimization analysis completed!")
