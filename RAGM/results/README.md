# Results Directory

This directory contains all model evaluation and analysis results.

## Files

- **`evaluate_model.py`** - Main evaluation script that computes model accuracy metrics
- **`analyze_results.py`** - Detailed analysis tool for evaluation results
- **`generate_report.py`** - Generates comprehensive markdown reports
- **`evaluation_results.json`** - Raw evaluation data in JSON format
- **`EVALUATION_REPORT.md`** - Full evaluation report with detailed metrics
- **`MODEL_ACCURACY_SUMMARY.md`** - Summary of model accuracy and recommendations

## Usage

```bash
# Run evaluation
python evaluate_model.py

# Analyze results
python analyze_results.py

# Generate report
python generate_report.py
```

## Metrics Computed

- Precision@K (K=1,3,5)
- Recall@K (K=1,3,5)
- Mean Reciprocal Rank (MRR)
- F1 Score
- Platform Accuracy
- Response Latency
- Category-wise Performance
