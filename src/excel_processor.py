"""
Excel file processor for bulk student data upload
Handles file validation, parsing, and data transformation
"""
import pandas as pd
import os
from typing import Dict, List, Tuple
from werkzeug.utils import secure_filename
from src.config import FEATURE_MAPPING, ALLOWED_EXTENSIONS, MAX_FILE_SIZE, UPLOAD_FOLDER
from src.exception import CustomException
import sys


def allowed_file(filename: str) -> bool:
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def validate_file_size(file) -> bool:
    """Check if file size is within limits"""
    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)  # Reset file pointer
    return size <= MAX_FILE_SIZE


def save_uploaded_file(file, filename: str) -> str:
    """
    Save uploaded file securely
    
    Args:
        file: File object from request
        filename: Original filename
        
    Returns:
        Path to saved file
    """
    try:
        secure_name = secure_filename(filename)
        filepath = os.path.join(UPLOAD_FOLDER, secure_name)
        file.save(filepath)
        return filepath
    except Exception as e:
        raise CustomException(e, sys)


def validate_excel_columns(df: pd.DataFrame) -> Tuple[bool, List[str]]:
    """
    Validate that Excel has required columns
    
    Args:
        df: DataFrame from Excel
        
    Returns:
        (is_valid, missing_columns)
    """
    required_columns = [
        'Student ID', 'Department', 'Gender', 'Reading Score', 'Writing Score'
    ]
    
    missing = [col for col in required_columns if col not in df.columns]
    return len(missing) == 0, missing


def map_excel_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Map admin-friendly column names to model feature names
    
    Args:
        df: DataFrame with admin-friendly columns
        
    Returns:
        DataFrame with model feature names
    """
    try:
        # Create mapping for columns that exist
        column_mapping = {}
        for admin_name, model_name in FEATURE_MAPPING.items():
            if admin_name in df.columns:
                column_mapping[admin_name] = model_name
        
        # Rename columns
        df_mapped = df.rename(columns=column_mapping)
        
        return df_mapped
        
    except Exception as e:
        raise CustomException(e, sys)


def clean_excel_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and preprocess Excel data to match training data format exactly
    
    Args:
        df: Raw DataFrame
        
    Returns:
        Cleaned DataFrame
    """
    try:
        df_clean = df.copy()
        
        # Add missing required columns with default values (matching training data format)
        required_defaults = {
            'race_ethnicity': 'group C',  # Capital C as in training data
            'parental_level_of_education': "some college",
            'lunch': 'standard',
            'test_preparation_course': 'none'
        }
        
        for col, default_value in required_defaults.items():
            if col not in df_clean.columns:
                df_clean[col] = default_value
                print(f"[INFO] Added missing column '{col}' with default value '{default_value}'")
        
        # Standardize categorical values to match training data EXACTLY
        
        # Gender: male/female (lowercase)
        if 'gender' in df_clean.columns:
            df_clean['gender'] = df_clean['gender'].astype(str).str.lower().str.strip()
        
        # Race/Ethnicity: "group A", "group B", "group C", "group D", "group E" (lowercase 'group', capital letter)
        if 'race_ethnicity' in df_clean.columns:
            df_clean['race_ethnicity'] = df_clean['race_ethnicity'].astype(str).str.strip()
            # Standardize to "group X" format
            race_mapping = {
                'group a': 'group A',
                'group b': 'group B', 
                'group c': 'group C',
                'group d': 'group D',
                'group e': 'group E',
                'groupa': 'group A',
                'groupb': 'group B',
                'groupc': 'group C',
                'groupd': 'group D',
                'groupe': 'group E',
                'a': 'group A',
                'b': 'group B',
                'c': 'group C',
                'd': 'group D',
                'e': 'group E'
            }
            df_clean['race_ethnicity'] = df_clean['race_ethnicity'].str.lower().map(
                lambda x: race_mapping.get(x, 'group C')
            )
        
        # Parental education: lowercase
        if 'parental_level_of_education' in df_clean.columns:
            df_clean['parental_level_of_education'] = df_clean['parental_level_of_education'].astype(str).str.lower().str.strip()
            # Standardize variations
            edu_mapping = {
                "bachelor's degree": "bachelor's degree",
                "bachelors degree": "bachelor's degree",
                "bachelor": "bachelor's degree",
                "master's degree": "master's degree",
                "masters degree": "master's degree",
                "master": "master's degree",
                "associate's degree": "associate's degree",
                "associates degree": "associate's degree",
                "some college": "some college",
                "high school": "high school",
                "some high school": "some high school"
            }
            df_clean['parental_level_of_education'] = df_clean['parental_level_of_education'].map(
                lambda x: edu_mapping.get(x, "some college")
            )
        
        # Lunch: standard or free/reduced (lowercase)
        if 'lunch' in df_clean.columns:
            df_clean['lunch'] = df_clean['lunch'].astype(str).str.lower().str.strip()
            lunch_mapping = {
                'standard': 'standard',
                'free/reduced': 'free/reduced',
                'free': 'free/reduced',
                'reduced': 'free/reduced'
            }
            df_clean['lunch'] = df_clean['lunch'].map(lambda x: lunch_mapping.get(x, 'standard'))
        
        # Test prep course: completed or none (lowercase)
        if 'test_preparation_course' in df_clean.columns:
            df_clean['test_preparation_course'] = df_clean['test_preparation_course'].astype(str).str.lower().str.strip()
            test_mapping = {
                'completed': 'completed',
                'complete': 'completed',
                'yes': 'completed',
                'none': 'none',
                'no': 'none',
                'not completed': 'none'
            }
            df_clean['test_preparation_course'] = df_clean['test_preparation_course'].map(
                lambda x: test_mapping.get(x, 'none')
            )
        
        # Family/School support: yes or no (lowercase)
        yes_no_columns = ['famsup', 'schoolsup']
        for col in yes_no_columns:
            if col in df_clean.columns:
                df_clean[col] = df_clean[col].astype(str).str.lower().str.strip()
                df_clean[col] = df_clean[col].map(lambda x: 'yes' if x in ['yes', '1', 'true'] else 'no')
        
        # Handle missing values
        # Numerical columns - fill with median or 0
        numerical_cols = ['reading_score', 'writting_score', 'absences', 'studytime', 
                         'failures', 'G1', 'G2', 'health', 'age']
        for col in numerical_cols:
            if col in df_clean.columns:
                df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')
                median_val = df_clean[col].median()
                if pd.isna(median_val):
                    median_val = 0
                df_clean[col].fillna(median_val, inplace=True)
        
        # Categorical columns - fill with defaults
        categorical_defaults = {
            'gender': 'male',
            'race_ethnicity': 'group C',
            'parental_level_of_education': 'some college',
            'lunch': 'standard',
            'test_preparation_course': 'none',
            'famsup': 'yes',
            'schoolsup': 'yes',
            'department': 'General'
        }
        
        for col, default in categorical_defaults.items():
            if col in df_clean.columns:
                df_clean[col].fillna(default, inplace=True)
        
        # Ensure department column exists
        if 'department' not in df_clean.columns:
            df_clean['department'] = 'General'
        
        return df_clean
        
    except Exception as e:
        raise CustomException(e, sys)


def process_excel_file(filepath: str) -> Tuple[pd.DataFrame, Dict]:
    """
    Process uploaded Excel file
    
    Args:
        filepath: Path to Excel file
        
    Returns:
        (processed_dataframe, metadata)
    """
    try:
        # Read Excel file
        df = pd.read_excel(filepath)
        
        # Validate columns
        is_valid, missing_cols = validate_excel_columns(df)
        if not is_valid:
            raise ValueError(f"Missing required columns: {', '.join(missing_cols)}")
        
        # Store original student IDs
        student_ids = df['Student ID'].tolist() if 'Student ID' in df.columns else list(range(len(df)))
        departments = df['Department'].tolist() if 'Department' in df.columns else ['Unknown'] * len(df)
        
        # Map columns to model features
        df_mapped = map_excel_columns(df)
        
        # Clean data
        df_clean = clean_excel_data(df_mapped)
        
        # Create metadata
        metadata = {
            'total_students': len(df_clean),
            'departments': list(set(departments)),
            'student_ids': student_ids,
            'original_departments': departments,
            'columns_mapped': list(df_mapped.columns)
        }
        
        return df_clean, metadata
        
    except Exception as e:
        raise CustomException(e, sys)


def create_sample_template() -> pd.DataFrame:
    """
    Create sample Excel template for download
    
    Returns:
        DataFrame with sample data
    """
    sample_data = {
        'Student ID': ['STU001', 'STU002', 'STU003'],
        'Department': ['Computer Science', 'Electrical Engineering', 'Mechanical Engineering'],
        'Gender': ['Male', 'Female', 'Male'],
        'Age': [18, 19, 18],
        'Study Time': [3, 4, 2],
        'Attendance': [5, 2, 10],
        'Previous Failures': [0, 0, 1],
        'Internal Marks 1': [15, 18, 12],
        'Internal Marks 2': [16, 19, 13],
        'Health Status': [4, 5, 3],
        'Family Support': ['Yes', 'Yes', 'No'],
        'Academic Support': ['Yes', 'No', 'Yes'],
        'Race/Ethnicity': ['group A', 'group B', 'group C'],
        'Parental Education': ["bachelor's degree", "master's degree", 'high school'],
        'Lunch Type': ['standard', 'standard', 'free/reduced'],
        'Test Prep Course': ['completed', 'none', 'completed'],
        'Reading Score': [75, 82, 65],
        'Writing Score': [78, 85, 68]
    }
    
    return pd.DataFrame(sample_data)


def save_sample_template(filepath: str):
    """Save sample template to file"""
    try:
        df = create_sample_template()
        df.to_excel(filepath, index=False, engine='openpyxl')
    except Exception as e:
        raise CustomException(e, sys)


if __name__ == '__main__':
    # Create sample template
    template_path = os.path.join(UPLOAD_FOLDER, 'sample_template.xlsx')
    save_sample_template(template_path)
    print(f"Sample template created: {template_path}")
