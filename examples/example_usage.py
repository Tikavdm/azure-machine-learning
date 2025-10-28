"""
Example: Register and use the Batch Scoring Monitor component in Azure ML
"""

from azure.ai.ml import MLClient, Input, Output, load_component
from azure.ai.ml.dsl import pipeline
from azure.identity import DefaultAzureCredential
from azure.ai.ml.entities import Environment

# ============================================================================
# STEP 1: Connect to Azure ML Workspace
# ============================================================================

credential = DefaultAzureCredential()
ml_client = MLClient(
    credential=credential,
    subscription_id="<YOUR_SUBSCRIPTION_ID>",
    resource_group_name="<YOUR_RESOURCE_GROUP>",
    workspace_name="<YOUR_WORKSPACE_NAME>"
)

print("Connected to Azure ML workspace")

# ============================================================================
# STEP 2: Register the Component
# ============================================================================

# Option A: Use the built-in sklearn environment (recommended for simplicity)
component = load_component(source="./component.yaml")
registered_component = ml_client.components.create_or_update(component)

print(f"Component registered: {registered_component.name}:{registered_component.version}")

# Option B: If you want a custom environment, uncomment below:
"""
# Create custom environment
custom_env = Environment(
    name="batch-monitor-env",
    description="Environment for batch scoring monitor",
    conda_file="./conda_env.yaml",
    image="mcr.microsoft.com/azureml/openmpi4.1.0-ubuntu20.04:latest"
)
ml_client.environments.create_or_update(custom_env)

# Update component.yaml to use: environment: azureml:batch-monitor-env:1
"""

# ============================================================================
# STEP 3: Create a Pipeline with the Monitoring Component
# ============================================================================

@pipeline(
    name="batch_scoring_with_monitoring",
    description="Batch scoring pipeline with monitoring",
)
def batch_scoring_pipeline(
    predictions_data,
    actuals_data=None,
    prediction_column="prediction",
    actual_column=None,
    task_type="regression"
):
    """
    Pipeline that includes batch scoring monitoring
    
    Args:
        predictions_data: Path to predictions file
        actuals_data: Path to actuals file (optional)
        prediction_column: Name of prediction column
        actual_column: Name of actual column (optional)
        task_type: 'regression' or 'classification'
    """
    
    # Add your scoring step here first (example placeholder)
    # scoring_step = your_scoring_component(input_data=input_data)
    
    # Monitor the predictions
    monitor_step = registered_component(
        predictions=predictions_data,  # Use scoring_step.outputs.predictions in real pipeline
        actuals=actuals_data,
        prediction_col=prediction_column,
        actual_col=actual_column,
        task_type=task_type
    )
    
    return {
        "monitoring_output": monitor_step.outputs.monitoring_output
    }

# ============================================================================
# STEP 4: Run the Pipeline
# ============================================================================

# Create pipeline instance
pipeline_job = batch_scoring_pipeline(
    predictions_data=Input(
        type="uri_file",
        path="azureml://datastores/workspaceblobstore/paths/predictions/latest.csv"
    ),
    actuals_data=Input(
        type="uri_file", 
        path="azureml://datastores/workspaceblobstore/paths/actuals/latest.csv"
    ),
    prediction_column="predicted_value",
    actual_column="actual_value",
    task_type="regression"
)

# Submit the job
pipeline_job = ml_client.jobs.create_or_update(
    pipeline_job,
    experiment_name="batch_scoring_monitoring"
)

print(f"Pipeline submitted: {pipeline_job.name}")
print(f"View in Studio: {pipeline_job.studio_url}")

# ============================================================================
# STEP 5: Schedule the Pipeline (Optional)
# ============================================================================

from azure.ai.ml.entities import RecurrenceSchedule, RecurrencePattern

schedule = RecurrenceSchedule(
    name="daily_batch_monitor",
    description="Daily monitoring of batch scoring",
    create_job=pipeline_job,
    recurrence=RecurrencePattern(
        frequency="day",
        interval=1,
        schedule={"hours": [2], "minutes": [0]}  # Run at 2 AM daily
    )
)

# Create the schedule
ml_client.schedules.begin_create_or_update(schedule)
print("Schedule created: daily_batch_monitor")

# ============================================================================
# STEP 6: Retrieve and View Results
# ============================================================================

# After job completes, download outputs
print("\nTo view outputs after job completes:")
print("1. Go to the Studio URL")
print("2. Navigate to Outputs + logs")
print("3. Download the monitoring_output folder")
print("4. View the PNG dashboard and metrics JSON")

# Or download programmatically:
"""
from azure.ai.ml.operations import JobOperations

# Wait for job to complete
ml_client.jobs.stream(pipeline_job.name)

# Download outputs
ml_client.jobs.download(
    name=pipeline_job.name,
    download_path="./outputs",
    output_name="monitoring_output"
)
print("Outputs downloaded to ./outputs")
"""
