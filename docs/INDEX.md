# 📦 Batch Monitoring Component - Package Index

## Welcome! 👋

This is your **lightweight, no-BS monitoring solution** for Azure ML batch scoring pipelines. You asked for something simple that actually works - here it is!

## 📂 File Guide

### 🚀 Start Here (Pick One)

1. **QUICKSTART.md** - 3-minute setup guide
   - Quick overview of what this is
   - Fastest path to get running
   - Common scenarios

2. **test_local.py** - Test before deploying
   - Run this first to see it in action
   - Generates sample data
   - Creates visualizations locally

### 📖 Core Files (These Do the Work)

3. **batch_monitor.py** - The actual monitoring script
   - Main Python script that does all the monitoring
   - This is what runs in Azure ML
   - Well-commented, easy to customize

4. **component.yaml** - Azure ML component definition
   - Tells Azure ML how to run the script
   - Defines inputs/outputs
   - Required for registration

### 🎯 Ready-to-Use Templates

5. **simple_pipeline.py** - Copy this and modify for your needs
   - Complete working pipeline example
   - Just update the config section at top
   - Includes scheduling setup

6. **example_usage.py** - More comprehensive example
   - Shows various usage patterns
   - Multiple integration options
   - Custom environment setup

### 📚 Documentation

7. **README.md** - Complete documentation
   - Full feature list
   - Detailed usage examples
   - Troubleshooting guide

8. **DEPLOYMENT_GUIDE.md** - Step-by-step deployment
   - Azure CLI commands
   - Python SDK examples
   - Integration patterns
   - Best practices

9. **ARCHITECTURE.md** - System design & workflows
   - How everything works together
   - Data flow diagrams
   - Extension points
   - Performance characteristics

### 🛠️ Setup Files

10. **requirements.txt** - Python dependencies
    - Install with: `pip install -r requirements.txt`

11. **conda_env.yaml** - Conda environment (optional)
    - Use if you prefer conda
    - Alternative to requirements.txt

---

## 🎯 Quickest Path to Success

```bash
# 1. Test locally (5 minutes)
pip install -r requirements.txt
python test_local.py

# 2. Check the output
ls test_output/  # See the generated dashboard!

# 3. Deploy to Azure ML
az ml component create --file component.yaml

# 4. Use it
# Edit simple_pipeline.py with your settings
python simple_pipeline.py
```

---

## 📋 Use Cases & Which File to Use

### "I want to test this locally first"
→ Start with **test_local.py**

### "I want to get this running in Azure ML ASAP"
→ Read **QUICKSTART.md**, then use **simple_pipeline.py**

### "I need to understand how this works"
→ Read **README.md** and **ARCHITECTURE.md**

### "I need step-by-step deployment instructions"
→ Follow **DEPLOYMENT_GUIDE.md**

### "I want to customize the monitoring logic"
→ Edit **batch_monitor.py** (it's well-commented)

### "I need a complete working example"
→ Use **example_usage.py** as reference

---

## 🔧 Configuration Quick Reference

### Minimal Configuration
```yaml
predictions: path/to/predictions.csv
prediction_col: "score"
```

### With Performance Metrics
```yaml
predictions: path/to/predictions.csv
actuals: path/to/actuals.csv
prediction_col: "predicted_value"
actual_col: "actual_value"
task_type: "regression"
```

### With Drift Detection
```yaml
predictions: path/to/predictions.csv
prediction_col: "score"
reference_stats: path/to/baseline.json
```

---

## 📊 What You Get

Every monitoring run produces:

1. **Visual Dashboard (PNG)**
   - Distribution histogram
   - Box plot for outliers
   - Time series (if timestamps available)
   - Actual vs predicted scatter (if actuals available)

2. **Structured Metrics (JSON)**
   - Basic statistics
   - Drift detection results
   - Performance metrics (if actuals provided)

3. **Summary Report (TXT)**
   - Human-readable summary
   - Easy to share with stakeholders

---

## 🚨 Common Issues & Solutions

### "Component registration fails"
→ Check DEPLOYMENT_GUIDE.md troubleshooting section

### "Job runs but no output"
→ Check prediction column name matches exactly

### "Want to customize the visuals"
→ Edit the `generate_visualizations()` function in batch_monitor.py

### "Need different metrics"
→ Add to `compute_basic_stats()` or `compute_model_metrics()` in batch_monitor.py

### "Drift not detecting"
→ Ensure reference_stats.json has "basic_stats" key and sufficient difference exists

---

## 💡 Pro Tips

1. **Always test locally first** - Run test_local.py before deploying
2. **Start simple** - Get basic monitoring working before adding complexity
3. **Use the templates** - simple_pipeline.py is ready to go, just configure
4. **Read the code** - batch_monitor.py is well-commented and easy to understand
5. **Customize freely** - This is your code now, modify as needed

---

## 🎯 Project Structure

```
batch-monitoring-component/
│
├── 📘 Quick Start
│   ├── QUICKSTART.md          ← Start here!
│   └── test_local.py          ← Test locally
│
├── 🔧 Core Implementation
│   ├── batch_monitor.py       ← Main logic
│   └── component.yaml         ← Azure ML spec
│
├── 📝 Templates & Examples
│   ├── simple_pipeline.py     ← Ready to use
│   └── example_usage.py       ← More examples
│
├── 📚 Documentation
│   ├── README.md              ← Full docs
│   ├── DEPLOYMENT_GUIDE.md    ← How to deploy
│   └── ARCHITECTURE.md        ← How it works
│
└── ⚙️ Configuration
    ├── requirements.txt       ← Python deps
    └── conda_env.yaml        ← Conda env
```

**Happy monitoring! 📊**
