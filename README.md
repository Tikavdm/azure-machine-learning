# Azure ML Batch Scoring Monitor

A lightweight, production-ready monitoring component for Azure Machine Learning batch scoring pipelines. Generate visual dashboards and track model performance with minimal setup.

## 🎯 Features

- **Simple to use**: Point it at your predictions, get visual dashboards
- **Lightweight**: Minimal dependencies, runs fast
- **Visual outputs**: Automatic generation of monitoring charts in Azure ML Studio
- **Drift detection**: Statistical drift detection with configurable baselines
- **Performance tracking**: Optional metrics when ground truth is available
- **Flexible formats**: Supports CSV, Parquet, and JSON inputs
- **Schedulable**: Easy integration with Azure ML schedules

## 🚀 Quick Start

### 1. Test Locally
```bash
pip install -r config/requirements.txt
python examples/test_local.py
```

### 2. Deploy to Azure ML
```bash
az ml component create --file src/component.yaml
```

### 3. Use in Your Pipeline
```bash
# Edit examples/simple_pipeline.py with your settings
python examples/simple_pipeline.py
```

## 📁 Project Structure

```
azure-machine-learning/
├── 📁 src/                    # Core implementation
│   ├── batch_monitor.py       # Main monitoring script
│   └── component.yaml         # Azure ML component definition
│
├── 📁 examples/               # Ready-to-use templates
│   ├── simple_pipeline.py     # Basic pipeline template
│   ├── example_usage.py       # Comprehensive examples
│   └── test_local.py          # Local testing script
│
├── 📁 docs/                   # Documentation
│   ├── INDEX.md               # Complete file guide
│   ├── QUICKSTART.md          # 3-minute setup guide
│   ├── DEPLOYMENT_GUIDE.md    # Step-by-step deployment
│   └── ARCHITECTURE.md        # System design & workflows
│
├── 📁 config/                 # Configuration files
│   ├── requirements.txt       # Python dependencies
│   └── conda_env.yaml        # Conda environment (optional)
│
├── 📁 tests/                  # Test files (future)
│
├── _START_HERE.txt           # Quick navigation guide
└── README.md                 # This file
```

## 📊 What You Get

Every monitoring run produces:

1. **Visual Dashboard** (PNG): 4-panel monitoring charts
2. **Structured Metrics** (JSON): Statistics, drift detection, performance metrics
3. **Summary Report** (TXT): Human-readable summary

## 📚 Documentation

- **[Quick Start Guide](docs/QUICKSTART.md)** - Get running in 3 minutes
- **[Complete Documentation](docs/INDEX.md)** - Comprehensive file guide
- **[Deployment Guide](docs/DEPLOYMENT_GUIDE.md)** - Step-by-step deployment
- **[Architecture](docs/ARCHITECTURE.md)** - How it works under the hood

## 🔧 Component Inputs

| Input | Required | Type | Description |
|-------|----------|------|-------------|
| `predictions` | ✅ | uri_file | Your predictions file (CSV/Parquet/JSON) |
| `prediction_col` | ✅ | string | Name of the prediction column |
| `actuals` | ❌ | uri_file | Ground truth file (for performance metrics) |
| `actual_col` | ❌ | string | Name of the actual/target column |
| `task_type` | ❌ | string | 'regression' or 'classification' (default: regression) |
| `reference_stats` | ❌ | uri_file | Reference statistics JSON for drift detection |

## 🎯 Use Cases

### "I want to test this locally first"
→ Start with `examples/test_local.py`

### "I want to get this running in Azure ML ASAP"
→ Read `docs/QUICKSTART.md`, then use `examples/simple_pipeline.py`

### "I need to understand how this works"
→ Read `docs/README.md` and `docs/ARCHITECTURE.md`

### "I want to customize the monitoring logic"
→ Edit `src/batch_monitor.py` (it's well-commented)

## 🔄 Integration Example

```python
from azure.ai.ml.dsl import pipeline

@pipeline()
def my_batch_pipeline(input_data, prediction_col="prediction"):
    # Your scoring step
    scoring = your_scoring_component(data=input_data)
    
    # Add monitoring
    monitor = batch_scoring_monitor_component(
        predictions=scoring.outputs.predictions,
        prediction_col=prediction_col,
        task_type="regression"
    )
    
    return {"monitoring": monitor.outputs.monitoring_output}
```

## 🐛 Troubleshooting

**"Column not found"**
- Check that `prediction_col` matches your actual column name exactly

**"No visualization generated"**
- Check that your predictions file has data
- Ensure matplotlib can write to the output directory

**"Drift detection not working"**
- You need to provide `reference_stats` JSON from a previous run
- The JSON should contain a `basic_stats` key

## 📄 License

Use it however you want - it's your code now!

## 🤝 Support

This is a lightweight, no-frills solution. If Azure ML's built-in monitoring doesn't work for your batch scenarios, this gives you control.

---

**Ready to start?** Check out `_START_HERE.txt` for quick navigation!