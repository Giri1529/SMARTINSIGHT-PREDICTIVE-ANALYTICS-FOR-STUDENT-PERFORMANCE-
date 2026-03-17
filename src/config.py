"""
Configuration file for Student Performance Risk Prediction System
"""
import os

# Base paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTIFACTS_DIR = os.path.join(BASE_DIR, 'artifacts')
DATABASE_DIR = os.path.join(BASE_DIR, 'data')

# Database configuration
DATABASE_PATH = os.path.join(DATABASE_DIR, 'predictions.db')

# Model paths
MODEL_PATH = os.path.join(ARTIFACTS_DIR, 'model.pkl')
PREPROCESSOR_PATH = os.path.join(ARTIFACTS_DIR, 'preprocessor.pkl')
EXPLAINER_PATH = os.path.join(ARTIFACTS_DIR, 'explainer.pkl')
MODEL_METADATA_PATH = os.path.join(ARTIFACTS_DIR, 'model_metadata.json')

# Risk thresholds (based on predicted math score)
RISK_THRESHOLDS = {
    'high': 40,      # Score < 40: High risk of failure
    'medium': 60     # Score 40-59: Medium risk, >= 60: Low risk
}

# Risk level descriptions for administrators
RISK_LEVEL_DESCRIPTIONS = {
    'Low': {
        'description': 'Student is performing well and likely to pass',
        'action': 'Continue monitoring, provide enrichment opportunities',
        'priority': 1
    },
    'Medium': {
        'description': 'Student shows borderline performance, needs attention',
        'action': 'Provide additional support, monitor closely',
        'priority': 2
    },
    'High': {
        'description': 'Student is at serious risk of failure, immediate intervention required',
        'action': 'Urgent intervention: tutoring, counseling, academic support',
        'priority': 3
    }
}

# Risk confidence calculation parameters
CONFIDENCE_PARAMS = {
    'min_confidence': 0.5,      # Minimum confidence score
    'max_confidence': 0.95,     # Maximum confidence score
    'cv_threshold': 0.3,        # Coefficient of variation threshold for ensemble models
    'feature_quality_weight': 0.3,  # Weight for feature quality in confidence
    'ensemble_weight': 0.7      # Weight for ensemble variance in confidence
}

# Risk level colors for UI
RISK_COLORS = {
    'Low': '#10b981',      # Green
    'Medium': '#f59e0b',   # Orange
    'High': '#ef4444'      # Red
}

# Feature definitions
CATEGORICAL_FEATURES = [
    'gender',
    'race_ethnicity',
    'parental_level_of_education',
    'lunch',
    'test_preparation_course'
]

NUMERICAL_FEATURES = [
    'reading_score',
    'writting_score'
]

ALL_FEATURES = CATEGORICAL_FEATURES + NUMERICAL_FEATURES

# Feature display names for UI
FEATURE_DISPLAY_NAMES = {
    'gender': 'Gender',
    'race_ethnicity': 'Race/Ethnicity',
    'parental_level_of_education': 'Parental Education',
    'lunch': 'Lunch Type',
    'test_preparation_course': 'Test Prep Course',
    'reading_score': 'Reading Score',
    'writting_score': 'Writing Score'
}

# Model training configuration
MODEL_CONFIG = {
    'test_size': 0.2,
    'random_state': 42,
    'cv_folds': 5
}

# Evaluation metrics priority
PRIORITY_METRIC = 'recall'  # Prioritize recall to catch at-risk students

# Flask configuration
FLASK_CONFIG = {
    'host': os.environ.get('HOST', '0.0.0.0'),
    'port': int(os.environ.get('PORT', 5001)),
    'debug': os.environ.get('DEBUG', 'True') == 'True'
}

# Pagination
ITEMS_PER_PAGE = 20

# Chart colors
CHART_COLORS = {
    'primary': '#667eea',
    'secondary': '#764ba2',
    'success': '#10b981',
    'warning': '#f59e0b',
    'danger': '#ef4444',
    'info': '#3b82f6'
}

# Admin-friendly to model feature mapping for Excel uploads
FEATURE_MAPPING = {
    'Student ID': 'student_id',
    'Department': 'department',
    'Gender': 'gender',
    'Age': 'age',
    'Study Time': 'studytime',
    'Attendance': 'absences',
    'Previous Failures': 'failures',
    'Internal Marks 1': 'G1',
    'Internal Marks 2': 'G2',
    'Health Status': 'health',
    'Family Support': 'famsup',
    'Academic Support': 'schoolsup',
    'Race/Ethnicity': 'race_ethnicity',
    'Parental Education': 'parental_level_of_education',
    'Lunch Type': 'lunch',
    'Test Prep Course': 'test_preparation_course',
    'Reading Score': 'reading_score',
    'Writing Score': 'writting_score'
}

# Reverse mapping for display
DISPLAY_MAPPING = {v: k for k, v in FEATURE_MAPPING.items()}

# Failure reason templates
FAILURE_REASONS = {
    'low_attendance': 'Low attendance ({value} days absent)',
    'poor_internal': 'Poor internal marks (G1: {g1}, G2: {g2})',
    'previous_failures': '{count} previous failure(s)',
    'insufficient_study': 'Insufficient study time ({hours} hrs/week)',
    'health_issues': 'Health concerns (rating: {rating}/5)',
    'no_family_support': 'Lack of family support',
    'no_academic_support': 'No academic support',
    'low_reading': 'Low reading score ({score})',
    'low_writing': 'Low writing score ({score})'
}

# Upload configuration
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
ALLOWED_EXTENSIONS = {'xlsx', 'xls'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
