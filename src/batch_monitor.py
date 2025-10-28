"""
Lightweight Batch Scoring Monitor for Azure ML
A simple component for monitoring batch scoring pipelines with visual outputs
"""

import argparse
import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Set style for better-looking plots
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)


class BatchScoringMonitor:
    """Simple monitoring for batch scoring jobs"""

    def __init__(self, output_dir):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.metrics = {}
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    def load_data(self, predictions_path, actuals_path=None):
        """Load prediction data and optionally ground truth"""
        print(f"Loading predictions from: {predictions_path}")

        # Support multiple formats
        if predictions_path.endswith('.csv'):
            self.predictions = pd.read_csv(predictions_path)
        elif predictions_path.endswith('.parquet'):
            self.predictions = pd.read_parquet(predictions_path)
        elif predictions_path.endswith('.json'):
            self.predictions = pd.read_json(predictions_path, lines=True)
        else:
            raise ValueError("Unsupported file format. Use CSV, Parquet, or JSON")

        print(f"Loaded {len(self.predictions)} predictions")

        # Load actuals if provided
        self.actuals = None
        if actuals_path:
            print(f"Loading actuals from: {actuals_path}")
            if actuals_path.endswith('.csv'):
                self.actuals = pd.read_csv(actuals_path)
            elif actuals_path.endswith('.parquet'):
                self.actuals = pd.read_parquet(actuals_path)
            elif actuals_path.endswith('.json'):
                self.actuals = pd.read_json(actuals_path, lines=True)
            print(f"Loaded {len(self.actuals)} actuals")

    def compute_basic_stats(self, prediction_col):
        """Compute basic statistics on predictions"""
        print("\n=== Computing Basic Statistics ===")
        preds = self.predictions[prediction_col]

        stats = {
            'count': len(preds),
            'mean': float(preds.mean()),
            'median': float(preds.median()),
            'std': float(preds.std()),
            'min': float(preds.min()),
            'max': float(preds.max()),
            'q25': float(preds.quantile(0.25)),
            'q75': float(preds.quantile(0.75)),
            'missing': int(preds.isna().sum()),
            'missing_pct': float(preds.isna().sum() / len(preds) * 100)
        }

        self.metrics['basic_stats'] = stats

        for key, value in stats.items():
            print(f"  {key}: {value}")

        return stats

    def detect_data_drift(self, prediction_col, reference_stats=None):
        """Simple data drift detection"""
        print("\n=== Checking for Data Drift ===")
        preds = self.predictions[prediction_col]

        current_mean = preds.mean()
        current_std = preds.std()
    
        drift_detected = False
        drift_info = {}

        if reference_stats:
            ref_mean = reference_stats.get('mean', current_mean)
            ref_std = reference_stats.get('std', current_std)

            # Simple drift detection: check if mean shifted by more than 2 std devs
            mean_shift = abs(current_mean - ref_mean) / ref_std if ref_std > 0 else 0

            drift_detected = mean_shift > 2.0
            drift_info = {
                'current_mean': float(current_mean),
                'reference_mean': float(ref_mean),
                'mean_shift_std_devs': float(mean_shift),
                'drift_detected': drift_detected
            }

            print(f"  Reference mean: {ref_mean:.4f}")
            print(f"  Current mean: {current_mean:.4f}")
            print(f"  Shift: {mean_shift:.2f} std devs")
            print(f"  Drift detected: {drift_detected}")
        else:
            print("  No reference stats provided - using current run as baseline")
            drift_info = {
                'current_mean': float(current_mean),
                'note': 'No reference provided - baseline established'
            }

        self.metrics['drift_detection'] = drift_info
        return drift_info

    def compute_model_metrics(self, prediction_col, actual_col, task_type='regression'):
        """Compute model performance metrics if actuals are available"""
        if self.actuals is None:
            print("\n=== No actuals provided - skipping performance metrics ===")
            return None

        print(f"\n=== Computing {task_type.title()} Metrics ===")

        # Merge predictions with actuals
        merged = self.predictions.merge(self.actuals, left_index=True, right_index=True, how='inner')
        y_pred = merged[prediction_col]
        y_true = merged[actual_col]

        metrics = {}

        if task_type == 'regression':
            from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

            mae = mean_absolute_error(y_true, y_pred)
            mse = mean_squared_error(y_true, y_pred)
            rmse = np.sqrt(mse)
            r2 = r2_score(y_true, y_pred)

            metrics = {
                'mae': float(mae),
                'mse': float(mse),
                'rmse': float(rmse),
                'r2_score': float(r2)
            }

            print(f"  MAE: {mae:.4f}")
            print(f"  RMSE: {rmse:.4f}")
            print(f"  R²: {r2:.4f}")

        elif task_type == 'classification':
            from sklearn.metrics import accuracy_score, precision_recall_fscore_support, roc_auc_score

            accuracy = accuracy_score(y_true, y_pred)
            precision, recall, f1, _ = precision_recall_fscore_support(y_true, y_pred, average='weighted')

            metrics = {
                'accuracy': float(accuracy),
                'precision': float(precision),
                'recall': float(recall),
                'f1_score': float(f1)
            }
            
            # Try to compute AUC if prediction probabilities are available
            try:
                if 'prediction_proba' in merged.columns:
                    auc = roc_auc_score(y_true, merged['prediction_proba'], multi_class='ovr')
                    metrics['auc'] = float(auc)
                    print(f"  AUC: {auc:.4f}")
            except:
                pass

            print(f"  Accuracy: {accuracy:.4f}")
            print(f"  Precision: {precision:.4f}")
            print(f"  Recall: {recall:.4f}")
            print(f"  F1: {f1:.4f}")

        self.metrics['performance'] = metrics
        return metrics

    def generate_visualizations(self, prediction_col, actual_col=None, task_type='regression'):
        """Generate monitoring visualizations"""
        print("\n=== Generating Visualizations ===")

        # 1. Prediction Distribution
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))

        # Distribution plot
        ax = axes[0, 0]
        self.predictions[prediction_col].hist(bins=50, ax=ax, edgecolor='black', alpha=0.7)
        ax.axvline(self.predictions[prediction_col].mean(), color='red', linestyle='--', 
                   linewidth=2, label=f'Mean: {self.predictions[prediction_col].mean():.2f}')
        ax.set_xlabel('Prediction Value')
        ax.set_ylabel('Frequency')
        ax.set_title('Prediction Distribution')
        ax.legend()
        ax.grid(True, alpha=0.3)

        # Box plot
        ax = axes[0, 1]
        self.predictions[[prediction_col]].boxplot(ax=ax)
        ax.set_ylabel('Prediction Value')
        ax.set_title('Prediction Box Plot')
        ax.grid(True, alpha=0.3)

        # Time series (if timestamp available)
        ax = axes[1, 0]
        if 'timestamp' in self.predictions.columns:
            self.predictions.sort_values('timestamp')[prediction_col].plot(ax=ax, marker='o', alpha=0.6)
            ax.set_xlabel('Record Index (sorted by time)')
            ax.set_ylabel('Prediction Value')
            ax.set_title('Predictions Over Time')
        else:
            self.predictions[prediction_col].plot(ax=ax, alpha=0.6)
            ax.set_xlabel('Record Index')
            ax.set_ylabel('Prediction Value')
            ax.set_title('Predictions Sequence')
        ax.grid(True, alpha=0.3)

        # Actual vs Predicted (if actuals available)
        ax = axes[1, 1]
        if self.actuals is not None and actual_col:
            merged = self.predictions.merge(self.actuals, left_index=True, right_index=True, how='inner')
            ax.scatter(merged[actual_col], merged[prediction_col], alpha=0.5)

            # Perfect prediction line
            min_val = min(merged[actual_col].min(), merged[prediction_col].min())
            max_val = max(merged[actual_col].max(), merged[prediction_col].max())
            ax.plot([min_val, max_val], [min_val, max_val], 'r--', linewidth=2, label='Perfect Prediction')

            ax.set_xlabel('Actual Value')
            ax.set_ylabel('Predicted Value')
            ax.set_title('Actual vs Predicted')
            ax.legend()
        else:
            ax.text(0.5, 0.5, 'No actuals provided', 
                   horizontalalignment='center', verticalalignment='center',
                   transform=ax.transAxes, fontsize=12)
            ax.set_title('Actual vs Predicted (N/A)')
        ax.grid(True, alpha=0.3)

        plt.tight_layout()

        # Save figure
        plot_path = self.output_dir / f'monitoring_dashboard_{self.timestamp}.png'
        plt.savefig(plot_path, dpi=150, bbox_inches='tight')
        print(f"  Saved dashboard: {plot_path}")
        plt.close()

        return str(plot_path)

    def save_metrics(self):
        """Save metrics to JSON"""
        self.metrics['timestamp'] = self.timestamp
        self.metrics['run_date'] = datetime.now().isoformat()

        metrics_path = self.output_dir / f'metrics_{self.timestamp}.json'
        with open(metrics_path, 'w') as f:
            json.dump(self.metrics, f, indent=2)

        print(f"\n=== Metrics saved to: {metrics_path} ===")
        return str(metrics_path)
    
    def generate_summary_report(self):
        """Generate a text summary report"""
        report_path = self.output_dir / f'summary_report_{self.timestamp}.txt'
        
        with open(report_path, 'w') as f:
            f.write("="*60 + "\n")
            f.write("BATCH SCORING MONITORING REPORT\n")
            f.write("="*60 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("BASIC STATISTICS\n")
            f.write("-"*60 + "\n")
            for key, value in self.metrics.get('basic_stats', {}).items():
                f.write(f"{key:20s}: {value}\n")
            
            if 'drift_detection' in self.metrics:
                f.write("\n" + "="*60 + "\n")
                f.write("DATA DRIFT DETECTION\n")
                f.write("-"*60 + "\n")
                for key, value in self.metrics['drift_detection'].items():
                    f.write(f"{key:20s}: {value}\n")
            
            if 'performance' in self.metrics:
                f.write("\n" + "="*60 + "\n")
                f.write("MODEL PERFORMANCE\n")
                f.write("-"*60 + "\n")
                for key, value in self.metrics['performance'].items():
                    f.write(f"{key:20s}: {value:.4f}\n")
            
            f.write("\n" + "="*60 + "\n")
        
        print(f"  Summary report saved: {report_path}")
        return str(report_path)


def main():
    parser = argparse.ArgumentParser(description='Lightweight Batch Scoring Monitor')
    
    # Input arguments
    parser.add_argument('--predictions', type=str, required=True,
                       help='Path to predictions file (CSV, Parquet, or JSON)')
    parser.add_argument('--actuals', type=str, default=None,
                       help='Path to actuals/ground truth file (optional)')
    parser.add_argument('--prediction_col', type=str, required=True,
                       help='Name of the prediction column')
    parser.add_argument('--actual_col', type=str, default=None,
                       help='Name of the actual/target column (if actuals provided)')
    
    # Task type
    parser.add_argument('--task_type', type=str, default='regression',
                       choices=['regression', 'classification'],
                       help='Type of ML task')
    
    # Reference statistics for drift detection
    parser.add_argument('--reference_stats', type=str, default=None,
                       help='Path to reference statistics JSON file for drift detection')
    
    # Output
    parser.add_argument('--output_dir', type=str, required=True,
                       help='Output directory for monitoring artifacts')
    
    args = parser.parse_args()
    
    print("="*60)
    print("BATCH SCORING MONITOR")
    print("="*60)
    print(f"Predictions: {args.predictions}")
    print(f"Actuals: {args.actuals}")
    print(f"Prediction column: {args.prediction_col}")
    print(f"Task type: {args.task_type}")
    print(f"Output directory: {args.output_dir}")
    print("="*60)
    
    # Initialize monitor
    monitor = BatchScoringMonitor(args.output_dir)
    
    # Load data
    monitor.load_data(args.predictions, args.actuals)
    
    # Compute basic statistics
    monitor.compute_basic_stats(args.prediction_col)
    
    # Load reference stats if provided
    reference_stats = None
    if args.reference_stats:
        with open(args.reference_stats, 'r') as f:
            reference_data = json.load(f)
            reference_stats = reference_data.get('basic_stats')
    
    # Drift detection
    monitor.detect_data_drift(args.prediction_col, reference_stats)
    
    # Compute performance metrics if actuals provided
    if args.actuals and args.actual_col:
        monitor.compute_model_metrics(args.prediction_col, args.actual_col, args.task_type)
    
    # Generate visualizations
    monitor.generate_visualizations(args.prediction_col, args.actual_col, args.task_type)
    
    # Save outputs
    monitor.save_metrics()
    monitor.generate_summary_report()
    
    print("\n" + "="*60)
    print("MONITORING COMPLETED SUCCESSFULLY")
    print("="*60)


if __name__ == '__main__':
    main()
