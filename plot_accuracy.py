import json
import numpy as np
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt

# Define the models directory
MODEL_DIR = Path("ids/models")

print(f"Scanning for metrics in {MODEL_DIR}...")

metric_files = sorted(list(MODEL_DIR.glob("*_metrics.json")))

if not metric_files:
    print(f"Error: No `_metrics.json` files found in {MODEL_DIR}.")
    print("Please run `npm run train` first.")
    exit()

print(f"Found {len(metric_files)} metric files. Calculating accuracies...")

# These lists will hold our data for the chart
model_names = []
accuracies = []

for metric_file in metric_files:
    model_name = metric_file.name.replace("_metrics.json", "")
    with open(metric_file) as f:
        data = json.load(f)
        
    cm = np.array(data.get("confusion_matrix"))
    
    if cm.size == 0:
        print(f"Skipping {model_name}: No confusion matrix found.")
        continue
        
    # Calculate overall accuracy
    overall_accuracy = np.trace(cm) / np.sum(cm)
    
    model_names.append(model_name)
    accuracies.append(overall_accuracy * 100) # Convert to percentage

# --- Plotting ---

if not model_names:
    print("No valid model data to plot.")
    exit()

# Sort the data by accuracy (like the paper's chart)
sorted_data = sorted(zip(accuracies, model_names))
accuracies_sorted = [acc for acc, name in sorted_data]
model_names_sorted = [name for acc, name in sorted_data]

print("Generating plot...")

# Create the bar chart
plt.figure(figsize=(10, 6))
bars = plt.bar(model_names_sorted, accuracies_sorted, color='gray')

# Add labels and title
plt.title('Attack Detection Accuracy by Model', fontsize=16)
plt.ylabel('Attack Detection Accuracy (%)', fontsize=12)
plt.xlabel('Trained IDS Models', fontsize=12)

# Set Y-axis limits to zoom in on the high accuracy
# The paper's chart starts at 93.5
# We can start at 90 to be safe
min_acc = min(accuracies_sorted)
plt.ylim(max(90, min_acc - 1), 100.0) 

# Rotate x-axis labels for readability
plt.xticks(rotation=45, ha='right')

# Add accuracy values on top of each bar
for bar in bars:
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2.0, yval + 0.05, f'{yval:.2f}%', va='bottom', ha='center')

# Ensure layout is clean
plt.tight_layout()

# Save the figure
output_file = "attack_detection_accuracy.png"
plt.savefig(output_file)

print("\n" + "="*50)
print(f"Success! Plot saved as {output_file}")
print("="*50)