"""
Test the batch monitor locally before deploying to Azure ML
"""
import json
import os
import subprocess
from datetime import datetime, timedelta

import pandas as pd
import numpy as np

print("="*60)
print("GENERATING TEST DATA")
print("="*60)

# Create test directory
os.makedirs("data/test_data", exist_ok=True)
os.makedirs("data/test_output", exist_ok=True)

# Generate synthetic predictions
np.random.seed(42)
n_samples = 1000

base_time = datetime.now() - timedelta(days=7)
timestamps = [base_time + timedelta(hours=i) for i in range(n_samples)]

# Regression example
predictions_df = pd.DataFrame({
    'request_id': [f'req_{i:05d}' for i in range(n_samples)],
    'timestamp': timestamps,
    'prediction': np.random.normal(50, 10, n_samples),
    'feature_1': np.random.uniform(0, 100, n_samples),
    'feature_2': np.random.choice(['A', 'B', 'C'], n_samples)
})

actuals_df = pd.DataFrame({
    'request_id': [f'req_{i:05d}' for i in range(n_samples)],
    'actual_value': predictions_df['prediction'] + np.random.normal(0, 5, n_samples)
})

# Save test data
predictions_df.to_csv('data/test_data/predictions.csv', index=False)
actuals_df.to_csv('data/test_data/actuals.csv', index=False)

print(f"✓ Generated {n_samples} predictions")
print(f"✓ Generated {n_samples} actuals")
print(f"✓ Saved to data/test_data/")

# Create a baseline reference
baseline_stats = {
    "basic_stats": {
        "mean": 50.0,
        "std": 10.0,
        "count": 1000
    }
}

with open('data/test_data/baseline_stats.json', 'w') as f:
    json.dump(baseline_stats, f, indent=2)

print(f"✓ Created baseline statistics")

print("\n" + "="*60)
print("RUNNING LOCAL TEST")
print("="*60)

# Test the monitor

cmd = [
    'python', 'src/batch_monitor.py',
    '--predictions', 'data/test_data/predictions.csv',
    '--actuals', 'data/test_data/actuals.csv',
    '--prediction_col', 'prediction',
    '--actual_col', 'actual_value',
    '--task_type', 'regression',
    '--reference_stats', 'data/test_data/baseline_stats.json',
    '--output_dir', 'data/test_output'
]

result = subprocess.run(cmd, capture_output=True, text=True, check=False)
print(result.stdout)

if result.returncode == 0:
    print("\n" + "="*60)
    print("✅ TEST PASSED - Monitor executed successfully!")
    print("="*60)
    print("\nGenerated files in test_output/:")
    for file in os.listdir('data/test_output'):
        print(f"  - {file}")
    print("\n📊 Check the PNG file to see the monitoring dashboard!")
    print("📄 Check the JSON file for structured metrics")
else:
    print("\n" + "="*60)
    print("❌ TEST FAILED")
    print("="*60)
    print(result.stderr)

print("\n" + "="*60)
print("TESTING DRIFT SCENARIO")
print("="*60)

# Generate drifted data
drifted_predictions = pd.DataFrame({
    'request_id': [f'req_{i:05d}' for i in range(n_samples)],
    'timestamp': timestamps,
    'prediction': np.random.normal(75, 10, n_samples),  # Mean shifted from 50 to 75
    'feature_1': np.random.uniform(0, 100, n_samples),
    'feature_2': np.random.choice(['A', 'B', 'C'], n_samples)
})

drifted_predictions.to_csv('data/test_data/predictions_drifted.csv', index=False)
print("✓ Generated drifted predictions (mean=75 vs baseline=50)")

# Test with drift
cmd_drift = [
    'python', 'src/batch_monitor.py',
    '--predictions', 'data/test_data/predictions_drifted.csv',
    '--prediction_col', 'prediction',
    '--task_type', 'regression',
    '--reference_stats', 'data/test_data/baseline_stats.json',
    '--output_dir', 'data/test_output/drift_test'
]

result = subprocess.run(cmd_drift, capture_output=True, text=True, check=False)
print(result.stdout)

if "drift_detected: True" in result.stdout or "Drift detected: True" in result.stdout:
    print("\n✅ Drift detection working correctly!")
else:
    print("\n⚠️  Check drift detection results in output")

print("\n" + "="*60)
print("LOCAL TESTING COMPLETE")
print("="*60)
print("\nNext steps:")
print("1. Review the generated visualizations in data/test_output/")
print("2. If everything looks good, register the component:")
print("   az ml component create --file src/component.yaml")
print("3. Use examples/simple_pipeline.py as a template for your pipeline")
