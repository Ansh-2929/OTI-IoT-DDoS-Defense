import json
import numpy as np
import pandas as pd
from pathlib import Path
import seaborn as sns  # For color palettes
import dataframe_image as dfi # For saving the image

# --- Configuration ---
MODEL_DIR = Path("ids/models")
LABEL_NAMES = ["BENIGN", "Portmap", "NetBIOS", "MSSQL", "UDP", "SYN"]
OUTPUT_FILE = "metrics_table.png"

# Define which metrics are "good" (higher is better)
# and which are "bad" (lower is better)
METRICS_HIGHER_IS_BETTER = [
    "Overall Accuracy", 
    "Precision", 
    "Recall (Sensitivity)", 
    "F-Score", 
    "Specificity", 
    "MCC"
]
METRICS_LOWER_IS_BETTER = ["FPR", "FAR"]

# --- Calculation Logic (Same as before) ---
report_data = []
print(f"Scanning for metrics in {MODEL_DIR}...")
metric_files = sorted(list(MODEL_DIR.glob("*_metrics.json")))

if not metric_files:
    print(f"Error: No `_metrics.json` files found in {MODEL_DIR}.")
    print("Please run `npm run train` first.")
    exit()

print(f"Found {len(metric_files)} metric files. Calculating metrics...")

for metric_file in metric_files:
    model_name = metric_file.name.replace("_metrics.json", "")
    with open(metric_file) as f:
        data = json.load(f)
        
    cm = np.array(data.get("confusion_matrix"))
    class_report = data.get("classification_report", {})
    
    if cm.size == 0:
        print(f"Skipping {model_name}: No confusion matrix found.")
        continue
        
    overall_accuracy = np.trace(cm) / np.sum(cm)
        
    model_entry = {
        "model": model_name,
        "label": "--- OVERALL ---",
        "Overall Accuracy": overall_accuracy,
    }
    report_data.append(model_entry)

    for i, label in enumerate(LABEL_NAMES):
        TP = cm[i, i]
        FP = cm[:, i].sum() - TP
        FN = cm[i, :].sum() - TP
        TN = cm.sum() - (TP + FP + FN)
        epsilon = 1e-9

        precision = class_report.get(label, {}).get("precision", TP / (TP + FP + epsilon))
        recall = class_report.get(label, {}).get("recall", TP / (TP + FN + epsilon))
        f1_score = class_report.get(label, {}).get("f1-score", 2 * (precision * recall) / (precision + recall + epsilon))
        sensitivity = recall
        specificity = TN / (TN + FP + epsilon)
        fpr = FP / (FP + TN + epsilon)
        far = (FP + FN) / (TP + TN + FP + FN + epsilon)
        
        mcc_numerator = (TP * TN) - (FP * FN)
        mcc_denominator = np.sqrt((TP + FP + epsilon) * (TP + FN + epsilon) * (TN + FP + epsilon) * (TN + FN + epsilon))
        mcc = mcc_numerator / (mcc_denominator + epsilon)
        
        class_entry = {
            "model": model_name,
            "label": label,
            "Overall Accuracy": np.nan,
            "Precision": precision,
            "Recall (Sensitivity)": recall,
            "F-Score": f1_score,
            "Specificity": specificity,
            "FPR": fpr,
            "FAR": far,
            "MCC": mcc,
        }
        report_data.append(class_entry)
        
df = pd.DataFrame(report_data)
df = df.set_index(["model", "label"])

# --- NEW: Styling and Saving ---
print("Metrics calculated. Now generating styled image...")

# Define our color palettes
# "Greens" for high-is-good, "Reds" for high-is-bad
# We use "Reds_r" (reversed) for low-is-good (so 0.0 is green)
green_cmap = sns.light_palette("green", as_cmap=True)
red_cmap_r = sns.light_palette("red", as_cmap=True).reversed()

# Apply the styles
styled_df = (
    df.style
    .background_gradient(cmap=green_cmap, subset=METRICS_HIGHER_IS_BETTER)
    .background_gradient(cmap=red_cmap_r, subset=METRICS_LOWER_IS_BETTER)
    .format(precision=6, na_rep="---")  # Format numbers and replace NaN
    .set_properties(**{'border': '1px solid black', 'text-align': 'right'})
)

# Save the styled table to a PNG file
dfi.export(styled_df, OUTPUT_FILE, max_rows=-1)

print("\n" + "="*50)
print(f"Success! Visual metrics table saved as {OUTPUT_FILE}")
print("="*50)