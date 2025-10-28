"""
Simple Pipeline Template - Modify this for your batch scoring + monitoring
"""

from azure.ai.ml import MLClient, Input, Output
from azure.ai.ml.dsl import pipeline
from azure.ai.ml.entities import RecurrenceSchedule, RecurrencePattern
from azure.identity import DefaultAzureCredential

# ============================================================================
# CONFIGURATION - UPDATE THESE VALUES
# ============================================================================

SUBSCRIPTION_ID = "<YOUR_SUBSCRIPTION_ID>"
RESOURCE_GROUP = "<YOUR_RESOURCE_GROUP>"
WORKSPACE_NAME = "<YOUR_WORKSPACE_NAME>"

# Data paths (adjust to your datastores)
PREDICTIONS_PATH = "azureml://datastores/workspaceblobstore/paths/batch_predictions/latest.csv"
ACTUALS_PATH = "azureml://datastores/workspaceblobstore/paths/actuals/latest.csv"  # Optional
BASELINE_PATH = "azureml://datastores/workspaceblobstore/paths/baselines/stats.json"  # Optional

# Column names in your data
PREDICTION_COLUMN = "prediction"  # Name of your prediction column
ACTUAL_COLUMN = "actual_value"    # Name of your actual/target column (if you have it)

# Task configuration
TASK_TYPE = "regression"  # or "classification"

# Compute
COMPUTE_NAME = "cpu-cluster"  # Your compute cluster name

# ============================================================================
# CONNECT TO AZURE ML
# ============================================================================

credential = DefaultAzureCredential()
ml_client = MLClient(
    credential=credential,
    subscription_id=SUBSCRIPTION_ID,
    resource_group_name=RESOURCE_GROUP,
    workspace_name=WORKSPACE_NAME
)

print(f"Connected to workspace: {WORKSPACE_NAME}")

# ============================================================================
# LOAD THE MONITORING COMPONENT
# ============================================================================

# The component should already be registered - if not, run:
# az ml component create --file ../src/component.yaml

monitor_component = ml_client.components.get(
    name="batch_scoring_monitor",
    version="1.0.0"
)

print("Loaded monitoring component")

# ============================================================================
# DEFINE PIPELINE
# ============================================================================

@pipeline(
    name="simple_batch_monitoring",
    description="Simple batch scoring monitoring pipeline",
    compute=COMPUTE_NAME
)
def simple_monitoring_pipeline(
    predictions_input,
    actuals_input=None,
    baseline_input=None,
    pred_col="prediction",
    actual_col=None
):
    """
    Simple pipeline that monitors batch scoring predictions
    
    Args:
        predictions_input: Path to predictions file
        actuals_input: Path to actuals file (optional)
        baseline_input: Path to baseline stats (optional)
        pred_col: Prediction column name
        actual_col: Actual column name (optional)
    """
    
    # If you have a scoring step, add it here:
    # scoring_step = your_scoring_component(input_data=input_data)
    # predictions_to_monitor = scoring_step.outputs.predictions
    
    # For now, we'll just monitor the input predictions
    predictions_to_monitor = predictions_input
    
    # Add monitoring step
    monitor_step = monitor_component(
        predictions=predictions_to_monitor,
        actuals=actuals_input,
        prediction_col=pred_col,
        actual_col=actual_col,
        task_type=TASK_TYPE,
        reference_stats=baseline_input
    )
    
    # Configure output mode for visualization
    monitor_step.outputs.monitoring_output.mode = "rw_mount"
    
    return {
        "monitoring_output": monitor_step.outputs.monitoring_output
    }

# ============================================================================
# CREATE PIPELINE JOB
# ============================================================================

pipeline_job = simple_monitoring_pipeline(
    predictions_input=Input(type="uri_file", path=PREDICTIONS_PATH),
    actuals_input=Input(type="uri_file", path=ACTUALS_PATH) if ACTUALS_PATH else None,
    baseline_input=Input(type="uri_file", path=BASELINE_PATH) if BASELINE_PATH else None,
    pred_col=PREDICTION_COLUMN,
    actual_col=ACTUAL_COLUMN if ACTUALS_PATH else None
)

# Set pipeline level settings
pipeline_job.settings.default_compute = COMPUTE_NAME

# ============================================================================
# SUBMIT JOB (ONE-TIME RUN)
# ============================================================================

def run_once():
    """Submit a single monitoring job"""
    submitted_job = ml_client.jobs.create_or_update(
        pipeline_job,
        experiment_name="batch_monitoring"
    )
    
    print(f"\n{'='*60}")
    print("Pipeline submitted successfully!")
    print(f"{'='*60}")
    print(f"Job name: {submitted_job.name}")
    print(f"Status: {submitted_job.status}")
    print(f"\nView in Studio:")
    print(submitted_job.studio_url)
    print(f"\n{'='*60}")
    
    return submitted_job

# ============================================================================
# SCHEDULE JOB (RECURRING)
# ============================================================================

def create_schedule(frequency="day", interval=1, hour=2, minute=0):
    """
    Create a recurring schedule for monitoring
    
    Args:
        frequency: 'day', 'week', 'month'
        interval: Run every N days/weeks/months
        hour: Hour of day (0-23)
        minute: Minute of hour (0-59)
    """
    
    schedule = RecurrenceSchedule(
        name="batch_monitoring_schedule",
        description=f"Runs every {interval} {frequency}(s) at {hour:02d}:{minute:02d}",
        create_job=pipeline_job,
        recurrence=RecurrencePattern(
            frequency=frequency,
            interval=interval,
            schedule={"hours": [hour], "minutes": [minute]}
        ),
        # Optional: Set time zone
        # time_zone="UTC"
    )
    
    created_schedule = ml_client.schedules.begin_create_or_update(schedule).result()
    
    print(f"\n{'='*60}")
    print("Schedule created successfully!")
    print(f"{'='*60}")
    print(f"Schedule name: {created_schedule.name}")
    print(f"Frequency: Every {interval} {frequency}(s) at {hour:02d}:{minute:02d}")
    print(f"Status: {created_schedule.provisioning_state}")
    print(f"\n{'='*60}")
    
    return created_schedule

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    import sys
    
    print("\nBatch Scoring Monitor - Pipeline Setup")
    print("="*60)
    print("\nChoose an option:")
    print("1. Run monitoring once (one-time job)")
    print("2. Create daily schedule (runs automatically)")
    print("3. Create custom schedule")
    
    choice = input("\nEnter choice (1-3): ").strip()
    
    if choice == "1":
        print("\nSubmitting one-time monitoring job...")
        job = run_once()
        
        # Optionally stream logs
        print("\nStreaming logs (Ctrl+C to stop)...")
        try:
            ml_client.jobs.stream(job.name)
        except KeyboardInterrupt:
            print("\nStopped streaming. Job continues running.")
            print(f"Check status at: {job.studio_url}")
    
    elif choice == "2":
        print("\nCreating daily schedule at 2:00 AM...")
        schedule = create_schedule(frequency="day", interval=1, hour=2, minute=0)
        print("\n✅ Monitoring will run automatically every day!")
        print("To disable: ml_client.schedules.begin_disable(schedule.name)")
    
    elif choice == "3":
        print("\nCustom schedule configuration:")
        freq = input("Frequency (day/week/month) [day]: ").strip() or "day"
        interval = int(input("Interval (run every N periods) [1]: ").strip() or "1")
        hour = int(input("Hour (0-23) [2]: ").strip() or "2")
        minute = int(input("Minute (0-59) [0]: ").strip() or "0")
        
        schedule = create_schedule(frequency=freq, interval=interval, hour=hour, minute=minute)
        print("\n✅ Custom schedule created!")
    
    else:
        print("Invalid choice. Run the script again.")
    
    print("\n" + "="*60)
    print("Setup complete!")
    print("="*60)

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def list_monitoring_runs():
    """List recent monitoring job runs"""
    jobs = ml_client.jobs.list(experiment_name="batch_monitoring")
    print("\nRecent monitoring runs:")
    print("-" * 60)
    for job in list(jobs)[:10]:  # Last 10 runs
        print(f"{job.name} | {job.status} | {job.creation_context.created_at}")

def download_latest_results(output_dir="./monitoring_results"):
    """Download results from the latest monitoring run"""
    import os
    
    jobs = list(ml_client.jobs.list(experiment_name="batch_monitoring"))
    if not jobs:
        print("No monitoring jobs found")
        return
    
    latest_job = jobs[0]
    print(f"\nDownloading results from: {latest_job.name}")
    
    ml_client.jobs.download(
        name=latest_job.name,
        download_path=output_dir,
        output_name="monitoring_output"
    )
    
    print(f"✅ Results downloaded to: {output_dir}")
    
    # List downloaded files
    output_path = os.path.join(output_dir, "named-outputs", "monitoring_output")
    if os.path.exists(output_path):
        print("\nDownloaded files:")
        for file in os.listdir(output_path):
            print(f"  - {file}")

def disable_schedule():
    """Disable the monitoring schedule"""
    ml_client.schedules.begin_disable("batch_monitoring_schedule").result()
    print("✅ Schedule disabled")

def enable_schedule():
    """Enable the monitoring schedule"""
    ml_client.schedules.begin_enable("batch_monitoring_schedule").result()
    print("✅ Schedule enabled")

# Uncomment to use utility functions:
# list_monitoring_runs()
# download_latest_results()
# disable_schedule()
# enable_schedule()
