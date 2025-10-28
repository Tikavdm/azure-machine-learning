# Architecture & Workflow

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Azure ML Workspace                           │
│                                                                 │
│  ┌──────────────────┐         ┌────────────────────────┐        │
│  │  Batch Scoring   │────────>│  Predictions File      │        │
│  │  Pipeline        │         │  (CSV/Parquet/JSON)    │        │
│  └──────────────────┘         └────────┬───────────────┘        │
│                                         │                       │
│                                         │ inputs                │
│                                         ▼                       │
│                          ┌──────────────────────────┐           │
│                          │  Monitoring Component    │           │
│                          │  (batch_monitor.py)      │           │
│                          └──────────┬───────────────┘           │
│                                     │                           │
│                                     │ outputs                   │
│                                     ▼                           │
│                    ┌────────────────────────────┐               │
│                    │  Monitoring Artifacts      │               │
│                    │  ├─ Dashboard.png          │               │
│                    │  ├─ metrics.json           │               │
│                    │  └─ summary_report.txt     │               │
│                    └────────────────────────────┘               │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow

```
Input Data              Processing              Output Artifacts
──────────              ──────────              ────────────────

Predictions.csv
     │
     ├──> Load Data ──────────> Basic Stats ──────> metrics.json
     │                                │
     │                                ├──> Mean, Std, Percentiles
     │                                └──> Missing values
     │
     ├──> Drift Detection ────> Compare with Baseline
     │         │                       │
     │         │                       └──> drift_detected: true/false
     │         │
     │         └──> reference_stats.json (optional)
     │
     ├──> Performance Metrics ──> Model Quality
     │         │                       │
     │         └──> actuals.csv ───────┼──> MAE, RMSE, R²
     │                                 │
     │                                 └──> Accuracy, F1, AUC
     │
     └──> Generate Visuals ─────────> monitoring_dashboard.png
              │                            │
              │                            ├─ Distribution plot
              │                            ├─ Box plot
              │                            ├─ Time series
              │                            └─ Actual vs Predicted
              │
              └──────────────────────────> summary_report.txt
```

## Component Workflow

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. Component Initialization                                     │
│    └─> Create output directory                                  │
│    └─> Set timestamp for artifacts                              │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ 2. Data Loading                                                 │
│    └─> Load predictions (required)                              │
│    └─> Load actuals (optional)                                  │
│    └─> Support CSV, Parquet, JSON formats                       │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ 3. Basic Statistics                                             │
│    └─> Compute mean, median, std                                │
│    └─> Calculate percentiles (25th, 75th)                       │
│    └─> Check for missing values                                 │
│    └─> Store in metrics dictionary                              │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ 4. Drift Detection                                              │
│    └─> Load reference statistics (if provided)                  │
│    └─> Compare current mean vs reference                        │
│    └─> Flag drift if shift > 2 std deviations                   │
│    └─> Store drift info in metrics                              │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ 5. Performance Metrics (if actuals available)                   │
│    ├─> Regression: MAE, RMSE, R²                                │
│    └─> Classification: Accuracy, Precision, Recall, F1, AUC     │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ 6. Visualization Generation                                     │
│    └─> Create 2x2 subplot figure                                │
│    └─> Plot distribution histogram                              │
│    └─> Plot box plot for outliers                               │
│    └─> Plot time series (if timestamp available)                │
│    └─> Plot actual vs predicted (if actuals available)          │
│    └─> Save as PNG with high DPI                                │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ 7. Save Artifacts                                               │
│    └─> Save metrics.json                                        │
│    └─> Generate summary_report.txt                              │
│    └─> All files timestamped for versioning                     │
└─────────────────────────────────────────────────────────────────┘
```

## Deployment Patterns

### Pattern 1: Standalone Monitoring
```
Schedule Trigger (daily/weekly)
        │
        ▼
Load Historical Predictions from Storage
        │
        ▼
Run Monitoring Component
        │
        ▼
Save Results to Output Storage
        │
        ▼
[Optional] Send Alert if Drift Detected
```

### Pattern 2: Integrated Pipeline
```
Input Data
    │
    ▼
Preprocessing Component
    │
    ▼
Scoring Component
    │
    ├──> Predictions Output
    │         │
    │         ▼
    │    Monitoring Component
    │         │
    │         ▼
    │    Visual Dashboard
    │
    └──> Final Predictions (continue to downstream)
```

### Pattern 3: Continuous Monitoring
```
Batch Scoring Job Completes
        │
        ▼
Event Trigger / Logic App
        │
        ▼
Start Monitoring Pipeline
        │
        ├──> Current Predictions
        └──> Baseline Stats
        │
        ▼
Generate Monitoring Report
        │
        ▼
If Drift Detected:
    ├──> Send Email Alert
    ├──> Log to Monitoring System
    └──> Create Azure DevOps Work Item
```

## Scheduling Options

```
Azure ML Schedules
├─── Recurrence Schedule
│    ├─── Daily at specific time
│    ├─── Weekly on specific days
│    └─── Monthly on specific dates
│
├─── Cron Schedule (advanced)
│    └─── Custom cron expressions
│
└─── Event-based (external trigger)
     ├─── Azure Logic Apps
     ├─── Azure Functions
     └─── Event Grid
```

## Component I/O Structure

```
Inputs:
├─── predictions (uri_file) [REQUIRED]
│    └─── Formats: CSV, Parquet, JSON
│
├─── prediction_col (string) [REQUIRED]
│    └─── Name of prediction column
│
├─── actuals (uri_file) [OPTIONAL]
│    └─── Ground truth for performance metrics
│
├─── actual_col (string) [OPTIONAL]
│    └─── Name of actual/target column
│
├─── task_type (string) [OPTIONAL]
│    └─── Values: "regression" or "classification"
│
└─── reference_stats (uri_file) [OPTIONAL]
     └─── Baseline statistics for drift detection

Output:
└─── monitoring_output (uri_folder)
     ├─── monitoring_dashboard_YYYYMMDD_HHMMSS.png
     ├─── metrics_YYYYMMDD_HHMMSS.json
     └─── summary_report_YYYYMMDD_HHMMSS.txt
```

## Monitoring Metrics Hierarchy

```
metrics.json
├─── timestamp: "20241028_143022"
├─── run_date: "2024-10-28T14:30:22"
│
├─── basic_stats
│    ├─── count: 10000
│    ├─── mean: 45.23
│    ├─── median: 44.81
│    ├─── std: 12.45
│    ├─── min: 10.23
│    ├─── max: 89.67
│    ├─── q25: 38.45
│    ├─── q75: 52.11
│    ├─── missing: 0
│    └─── missing_pct: 0.0
│
├─── drift_detection
│    ├─── current_mean: 45.23
│    ├─── reference_mean: 44.50
│    ├─── mean_shift_std_devs: 0.45
│    └─── drift_detected: false
│
└─── performance (if actuals provided)
     ├─── mae: 3.24
     ├─── mse: 15.67
     ├─── rmse: 4.56
     └─── r2_score: 0.87
```

## Technology Stack

```
Core Script:
├─── Python 3.8+
├─── pandas (data manipulation)
├─── numpy (numerical operations)
├─── matplotlib (visualization)
├─── seaborn (enhanced plots)
└─── scikit-learn (metrics computation)

Azure Integration:
├─── Azure ML Python SDK v2
├─── Azure ML CLI v2
└─── Azure Identity

Supported Formats:
├─── CSV (pandas)
├─── Parquet (pyarrow)
└─── JSON Lines (pandas)
```

## Extensibility Points

```
Custom Extensions:
├─── Additional Metrics
│    └─── Edit compute_basic_stats() or compute_model_metrics()
│
├─── Custom Visualizations
│    └─── Modify generate_visualizations()
│
├─── Alerting Integration
│    └─── Add alert logic in main()
│
├─── Custom Drift Detection
│    └─── Modify detect_data_drift() with your algorithm
│
└─── External System Integration
     ├─── Add API calls in save_metrics()
     ├─── Post to monitoring dashboards
     └─── Integration with ITSM tools
```

## Performance Characteristics

```
Typical Performance:
├─── 10K rows: < 30 seconds
├─── 100K rows: 1-2 minutes
├─── 1M rows: 5-10 minutes
└─── 10M rows: Consider sampling

Resource Requirements:
├─── CPU: 1-2 cores sufficient
├─── Memory: 2-4 GB for most workloads
└─── Storage: Minimal (artifacts < 10 MB)

Optimization Tips:
├─── Use Parquet for large files
├─── Sample data if > 1M rows
├─── Use smaller compute for monitoring
└─── Disable plotting for very large datasets
```
