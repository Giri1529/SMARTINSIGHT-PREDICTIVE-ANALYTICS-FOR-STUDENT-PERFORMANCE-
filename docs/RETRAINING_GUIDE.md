# Model Retraining Guide

## Overview

This guide explains when and how to retrain the Student Performance Prediction model to maintain accuracy and adapt to changing student populations.

## When to Retrain

### Automatic Triggers
- **Performance Degradation**: If prediction accuracy drops below 75% on validation data
- **Data Drift**: When student demographics or academic patterns change significantly
- **Scheduled Updates**: Every semester (recommended) or annually (minimum)

### Manual Triggers
- New academic programs or departments added
- Significant changes in curriculum or grading system
- Feedback indicates predictions are consistently inaccurate
- After collecting 500+ new student records with actual outcomes

## Prerequisites

### Data Requirements
- **Minimum**: 1,000 student records with actual outcomes (pass/fail)
- **Recommended**: 2,000+ records for robust training
- **Features**: All standard features (reading score, writing score, demographics, etc.)
- **Labels**: Actual math scores or pass/fail outcomes

### Technical Requirements
- Python 3.8+
- All dependencies from `requirements.txt` installed
- Access to training data in Excel or CSV format
- Sufficient disk space (500MB+) for model artifacts

## Retraining Procedure

### Step 1: Prepare Training Data

Create an Excel file with these columns:
- `student_id`: Unique identifier
- `gender`: Male/Female
- `race_ethnicity`: Group A/B/C/D/E
- `parental_level_of_education`: Education level
- `lunch`: Standard/Free or Reduced
- `test_preparation_course`: None/Completed
- `reading_score`: 0-100
- `writing_score`: 0-100
- `math_score`: **Actual outcome** (0-100) - This is the target variable

**Important**: Ensure data quality:
- No missing values in critical columns
- Scores are in valid ranges (0-100)
- Categorical values match expected formats

### Step 2: Run Training Script

```bash
# Navigate to project directory
cd Student_Performance_Prediction-main

# Activate virtual environment (if using)
# Windows:
venv\\Scripts\\activate
# Linux/Mac:
source venv/bin/activate

# Run training with your data file
python src/components/model_trainer.py --data path/to/training_data.xlsx
```

### Step 3: Evaluate Model Performance

The training script will output:
- **R² Score**: Should be > 0.75 (higher is better)
- **Mean Absolute Error (MAE)**: Should be < 10 points
- **Cross-Validation Scores**: Check consistency across folds

**Decision Criteria**:
- ✅ **Deploy**: R² > 0.75, MAE < 10
- ⚠️ **Review**: R² 0.65-0.75, investigate further
- ❌ **Do Not Deploy**: R² < 0.65, collect more data

### Step 4: Backup Current Model

```bash
# Create backup directory
mkdir -p artifacts/backups

# Backup current model with timestamp
cp artifacts/model.pkl artifacts/backups/model_backup_$(date +%Y%m%d_%H%M%S).pkl
cp artifacts/preprocessor.pkl artifacts/backups/preprocessor_backup_$(date +%Y%m%d_%H%M%S).pkl
```

### Step 5: Deploy New Model

If evaluation is satisfactory:

```bash
# The new model is automatically saved to artifacts/model.pkl
# Restart the application to load the new model
python app.py
```

### Step 6: Monitor Performance

After deployment, monitor for 1-2 weeks:
- Compare predictions with actual outcomes (when available)
- Check for any unusual patterns or errors
- Gather feedback from administrators and faculty

## Model Versioning

### Version Naming Convention
Format: `v{major}.{minor}.{patch}_{date}`

Example: `v2.1.0_20241226`

- **Major**: Significant algorithm changes or new features
- **Minor**: Retraining with new data
- **Patch**: Bug fixes or minor adjustments

### Storing Model Metadata

Update `artifacts/model_metadata.json` after each retraining:

```json
{
  "version": "v2.1.0_20241226",
  "training_date": "2024-12-26",
  "training_samples": 2500,
  "r2_score": 0.82,
  "mae": 8.5,
  "features_used": ["gender", "reading_score", "writing_score", ...],
  "hyperparameters": {
    "n_estimators": 100,
    "max_depth": 10,
    ...
  },
  "notes": "Retrained with Fall 2024 semester data"
}
```

## Rollback Procedure

If the new model performs poorly:

```bash
# Restore from backup
cp artifacts/backups/model_backup_YYYYMMDD_HHMMSS.pkl artifacts/model.pkl
cp artifacts/backups/preprocessor_backup_YYYYMMDD_HHMMSS.pkl artifacts/preprocessor.pkl

# Restart application
python app.py
```

## Continuous Improvement

### Collect Feedback
- Create a feedback form for administrators
- Track prediction accuracy vs. actual outcomes
- Document edge cases and errors

### Data Collection Strategy
1. **Semester End**: Collect actual outcomes for all predictions
2. **Data Cleaning**: Validate and clean collected data
3. **Incremental Training**: Add new data to training set
4. **Retrain**: Follow this guide to retrain model

### Performance Tracking

Maintain a log of model performance over time:

| Version | Date | R² Score | MAE | Training Samples | Notes |
|---------|------|----------|-----|------------------|-------|
| v1.0.0 | 2024-01-15 | 0.78 | 9.2 | 1500 | Initial model |
| v1.1.0 | 2024-06-20 | 0.80 | 8.8 | 2000 | Spring data added |
| v2.0.0 | 2024-12-26 | 0.82 | 8.5 | 2500 | Algorithm update |

## Troubleshooting

### Issue: Low R² Score After Retraining

**Possible Causes**:
- Insufficient training data
- Poor data quality (missing values, outliers)
- Data distribution has changed significantly

**Solutions**:
1. Collect more training data (aim for 2000+ samples)
2. Clean data thoroughly
3. Check for data entry errors
4. Consider feature engineering

### Issue: Model Overfitting

**Symptoms**: High training score but poor validation score

**Solutions**:
1. Increase regularization
2. Reduce model complexity
3. Add more training data
4. Use cross-validation

### Issue: Predictions Seem Biased

**Symptoms**: Consistently over/under-predicting for certain groups

**Solutions**:
1. Check for class imbalance in training data
2. Ensure diverse representation across all demographic groups
3. Review feature importance for bias indicators
4. Consider fairness constraints in training

## Best Practices

1. **Never skip evaluation**: Always validate before deploying
2. **Keep backups**: Maintain at least 3 previous model versions
3. **Document changes**: Record all modifications in metadata
4. **Test thoroughly**: Run predictions on known cases before full deployment
5. **Communicate**: Inform stakeholders about model updates
6. **Monitor continuously**: Track performance post-deployment

## Support

For technical issues or questions:
- Review error logs in `logs/` directory
- Check model training output for diagnostic information
- Consult the main README.md for general troubleshooting

---

**Last Updated**: December 2024  
**Version**: 1.0
