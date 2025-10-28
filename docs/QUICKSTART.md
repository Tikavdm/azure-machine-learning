# 🚀 Batch Scoring Monitor - Quick Start

## What You Got

A **lean, no-BS monitoring solution** for Azure ML batch scoring pipelines. Unlike Azure's overcomplicated built-in monitoring, this actually works for batch scenarios and gives you visual outputs you can see.

## 📦 Files Overview

```
batch-monitoring-component/
├── batch_monitor.py          # Main monitoring script (the workhorse)
├── component.yaml             # Azure ML component definition
├── example_usage.py           # Complete working example
├── simple_pipeline.py         # Ready-to-use pipeline template
├── test_local.py              # Test locally before deploying
├── requirements.txt           # Python dependencies
├── conda_env.yaml            # Conda environment (optional)
├── README.md                 # Full documentation
└── DEPLOYMENT_GUIDE.md       # Step-by-step deployment guide
```

## ⚡ 3-Minute Setup

### 1. Test Locally (Recommended)
```bash
pip install -r requirements.txt
python test_local.py
```

This generates sample data and runs the monitor locally. Check `test_output/` for the dashboard PNG.

### 2. Register Component
```bash
az login
az ml component create --file component.yaml
```

### 3. Use It
Edit `simple_pipeline.py` with your settings and run:
```bash
python simple_pipeline.py
```

Choose option 1 for a test run, or option 2 to schedule it daily.

## 🎯 What It Does

**Automatically generates:**
- 📊 Visual dashboard with 4 charts (distribution, box plot, time series, actual vs predicted)
- 📈 Metrics JSON (mean, std, percentiles, drift detection, model performance)
- 📄 Human-readable text report

**Key features:**
- ✅ Works with CSV, Parquet, JSON
- ✅ Drift detection with baseline comparison
- ✅ Optional performance metrics (when you have actuals)
- ✅ Schedulable for daily/weekly monitoring
- ✅ Outputs visible in Azure ML Studio

## 🔧 Common Scenarios

### Scenario 1: Just Monitor Predictions (No Actuals)
```python
monitor = batch_scoring_monitor(
    predictions=my_predictions_file,
    prediction_col="score",
    task_type="regression"
)
```

### Scenario 2: Monitor with Performance Metrics
```python
monitor = batch_scoring_monitor(
    predictions=my_predictions_file,
    actuals=my_actuals_file,
    prediction_col="predicted_value",
    actual_col="actual_value",
    task_type="regression"
)
```

### Scenario 3: Detect Drift vs Baseline
```python
# First run - establish baseline
monitor = batch_scoring_monitor(
    predictions=predictions,
    prediction_col="score"
)
# Save the output metrics.json as baseline

# Subsequent runs - compare
monitor = batch_scoring_monitor(
    predictions=new_predictions,
    prediction_col="score",
    reference_stats=baseline_metrics_json
)
```

## 📊 Example Output

Your monitoring dashboard PNG will show:
```
┌─────────────────┬─────────────────┐
│  Distribution   │    Box Plot     │
│   Histogram     │   (Outliers)    │
├─────────────────┼─────────────────┤
│  Time Series    │  Actual vs      │
│   (if avail)    │  Predicted      │
└─────────────────┴─────────────────┘
```

Metrics JSON includes:
```json
{
  "basic_stats": {
    "mean": 45.23,
    "std": 12.45,
    "missing_pct": 0.0
  },
  "drift_detection": {
    "drift_detected": false,
    "mean_shift_std_devs": 0.45
  },
  "performance": {
    "mae": 3.24,
    "rmse": 4.56,
    "r2_score": 0.87
  }
}
```

## 🎓 Integration Patterns

### Pattern A: Standalone Monitoring
Monitor existing prediction files on a schedule (daily/weekly).

### Pattern B: Pipeline Integration
Add monitoring as the last step in your scoring pipeline:
```python
scoring → monitoring → done
```

### Pattern C: Continuous Monitoring
Schedule to run after each batch scoring job completes.

## 🔍 Key Differences from Azure ML's Built-in Monitoring

| Feature | This Solution | Azure ML Built-in |
|---------|--------------|------------------|
| Works with batch | ✅ Yes | ❌ Complex/Limited |
| Visual outputs | ✅ PNG in Studio | ⚠️ Requires additional setup |
| Simple setup | ✅ < 5 minutes | ❌ Hours of config |
| Lightweight | ✅ Minimal deps | ❌ Heavy dependencies |
| Customizable | ✅ Just edit .py | ❌ Limited flexibility |
| Drift detection | ✅ Built-in | ⚠️ Requires data collection setup |

## 🚨 Prerequisites

- Azure ML workspace
- Python 3.8+
- Azure CLI with ML extension OR Azure ML Python SDK
- Compute cluster (even a 1-core CPU cluster works)

## 📚 Next Steps

1. **Test locally**: `python test_local.py`
2. **Read docs**: Check `README.md` for details
3. **Deploy**: Follow `DEPLOYMENT_GUIDE.md`
4. **Customize**: Edit `batch_monitor.py` to add your own metrics
5. **Schedule**: Use `simple_pipeline.py` for automated runs

## 💡 Pro Tips

- Start with a one-time run to verify everything works
- Use Parquet for large files (faster than CSV)
- Store baseline stats in blob storage for consistency
- Set up alerts based on the `drift_detected` flag
- Review dashboards weekly, automate alert emails if drift detected

## 🆘 Need Help?

1. Check `README.md` for detailed documentation
2. Review `DEPLOYMENT_GUIDE.md` for troubleshooting
3. Run `test_local.py` to verify setup
4. Check Azure ML Studio logs if job fails

## 🎉 You're All Set!

You now have a **simple, working monitoring solution** that doesn't require a PhD in Azure ML to configure. Just point it at your predictions and get visual dashboards.

No more fighting with Azure ML's built-in monitoring that doesn't work for batch scenarios. You're in control now! 💪
