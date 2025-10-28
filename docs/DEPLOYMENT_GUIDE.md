# Deployment Checklist & Quick Reference

## 📋 Pre-Deployment Checklist

- [ ] Test locally using `test_local.py`
- [ ] Verify visualizations look good
- [ ] Confirm your prediction file format matches expected structure
- [ ] Have Azure ML workspace credentials ready
- [ ] Install Azure ML CLI or Python SDK

## 🚀 Deployment Steps

### Option 1: Azure CLI (Simplest)

```bash
# 1. Login to Azure
az login

# 2. Set defaults (optional but recommended)
az configure --defaults \
    workspace=<YOUR_WORKSPACE> \
    group=<YOUR_RESOURCE_GROUP> \
    subscription=<YOUR_SUBSCRIPTION>

# 3. Register the component
az ml component create --file component.yaml

# 4. Verify registration
az ml component show --name batch_scoring_monitor --version 1.0.0
```

### Option 2: Python SDK

```python
# See example_usage.py for complete code
from azure.ai.ml import MLClient, load_component
from azure.identity import DefaultAzureCredential

ml_client = MLClient(DefaultAzureCredential(), "<sub>", "<rg>", "<ws>")
component = load_component(source="./component.yaml")
ml_client.components.create_or_update(component)
```

## 🔧 Integration Patterns

### Pattern 1: Standalone Monitoring Job

```python
from azure.ai.ml import command, Input

job = command(
    component="azureml:batch_scoring_monitor:1.0.0",
    inputs={
        "predictions": Input(path="azureml://datastores/workspaceblobstore/paths/predictions/latest.csv"),
        "prediction_col": "score"
    },
    outputs={"monitoring_output": Output(path="azureml://datastores/workspaceblobstore/paths/monitoring/")},
    compute="cpu-cluster"
)

ml_client.jobs.create_or_update(job)
```

### Pattern 2: As Part of Scoring Pipeline

```python
@pipeline()
def scoring_with_monitoring(input_data):
    # Your scoring
    scoring = score_model(data=input_data)
    
    # Monitor it
    monitor = batch_scoring_monitor(
        predictions=scoring.outputs.predictions,
        prediction_col="score",
        task_type="regression"
    )
    
    return {
        "predictions": scoring.outputs.predictions,
        "monitoring": monitor.outputs.monitoring_output
    }
```

### Pattern 3: Scheduled Daily Monitoring

```python
from azure.ai.ml.entities import RecurrenceSchedule, RecurrencePattern

schedule = RecurrenceSchedule(
    name="daily_monitor_2am",
    create_job=pipeline_job,
    recurrence=RecurrencePattern(
        frequency="day", 
        interval=1,
        schedule={"hours": [2], "minutes": [0]}
    )
)

ml_client.schedules.begin_create_or_update(schedule)
```

## 📊 Viewing Results

### In Azure ML Studio
1. Go to Jobs → Your pipeline/job
2. Navigate to "Outputs + logs"
3. Open `monitoring_output` folder
4. Download the PNG dashboard

### Programmatically
```python
# Download after job completes
ml_client.jobs.download(
    name="<job_name>",
    download_path="./local_outputs",
    output_name="monitoring_output"
)
```

### In Notebooks
```python
# If running in Azure ML notebook
import os
from IPython.display import Image, display

# After pipeline runs
output_path = "/path/to/monitoring_output"
for file in os.listdir(output_path):
    if file.endswith('.png'):
        display(Image(os.path.join(output_path, file)))
```

## 🎯 Common Use Cases

### Use Case 1: Daily Batch Scoring Monitoring
- Schedule: Daily at 2 AM
- Inputs: Latest predictions from yesterday
- Reference: Last week's baseline
- Alert: Check drift_detected flag

### Use Case 2: A/B Test Monitoring
- Compare predictions from model A vs model B
- Run monitor on both outputs
- Compare metrics JSON files

### Use Case 3: Gradual Rollout Monitoring
- Week 1: Establish baseline (no reference_stats)
- Week 2+: Monitor with baseline, check drift
- Action: Rollback if drift > threshold

## 🔍 Troubleshooting

### Component registration fails
```bash
# Check component syntax
az ml component validate --file component.yaml

# Check if already exists
az ml component list --name batch_scoring_monitor
```

### Job fails with "column not found"
- Verify prediction column name exactly matches
- Check CSV header or dataframe column names
- Test locally first with actual data sample

### No plots generated
- Check compute has display capability (usually fine)
- Check output path permissions
- Verify matplotlib in environment

### Drift not detected when expected
- Verify reference_stats JSON has "basic_stats" key
- Check that mean actually shifted by >2 std devs
- Adjust threshold in batch_monitor.py if needed

## 📈 Performance Tips

1. **Large files**: Use Parquet instead of CSV
2. **Fast runs**: Sample data if >1M rows for monitoring
3. **Storage**: Configure output to specific datastore
4. **Compute**: Small CPU compute is fine (1-2 cores)

## 🔄 Updating the Component

```bash
# Update version in component.yaml
# version: 1.0.1

# Register new version
az ml component create --file component.yaml

# Update pipeline to use new version
component_name: azureml:batch_scoring_monitor:1.0.1
```

## 📝 Customization Examples

### Add email alerts on drift:
```python
# In batch_monitor.py, after drift detection:
if drift_detected:
    send_email_alert(drift_info)
```

### Custom metrics:
```python
# Add to compute_basic_stats():
stats['p95'] = float(preds.quantile(0.95))
stats['p99'] = float(preds.quantile(0.99))
```

### Integration with monitoring systems:
```python
# At end of main():
post_to_monitoring_api(monitor.metrics)
```

## 🎓 Best Practices

1. **Always test locally** before deploying
2. **Use specific column names** in production
3. **Version your components** for reproducibility
4. **Store baselines** in blob storage for consistency
5. **Schedule during low-activity hours**
6. **Set up alerts** on the drift_detected flag
7. **Review dashboards regularly** - automate if possible

## 📞 Getting Help

- Azure ML Docs: https://docs.microsoft.com/azure/machine-learning/
- Component Schema: https://learn.microsoft.com/azure/machine-learning/reference-yaml-component-command
- Python SDK: https://learn.microsoft.com/python/api/overview/azure/ai-ml-readme

## 🎉 You're Ready!

Your lightweight monitoring solution is ready to deploy. No more wrestling with Azure ML's complex monitoring—you have full control!
