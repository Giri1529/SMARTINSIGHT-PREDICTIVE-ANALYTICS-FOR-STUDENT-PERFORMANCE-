"""
Explainability module for Student Performance Risk Prediction System
Provides SHAP-based explanations and feature importance analysis
"""
import numpy as np
import pandas as pd
import shap
import pickle
import os
from typing import Dict, List, Tuple
from src.config import EXPLAINER_PATH, FEATURE_DISPLAY_NAMES
from src.exception import CustomException
import sys


class ExplainabilityEngine:
    """Handles model explainability using SHAP"""
    
    def __init__(self, model=None, X_train=None):
        """
        Initialize explainability engine
        
        Args:
            model: Trained model
            X_train: Training data for SHAP background
        """
        self.model = model
        self.explainer = None
        
        if model is not None and X_train is not None:
            self.create_explainer(model, X_train)
    
    def create_explainer(self, model, X_train):
        """
        Create SHAP explainer for the model
        
        Args:
            model: Trained model
            X_train: Training data (numpy array or DataFrame)
        """
        try:
            # Use TreeExplainer for tree-based models, KernelExplainer for others
            model_type = type(model).__name__
            
            if 'Forest' in model_type or 'XGB' in model_type or 'CatBoost' in model_type:
                # Tree-based models
                self.explainer = shap.TreeExplainer(model)
            else:
                # Use KernelExplainer with a sample of training data
                background = shap.sample(X_train, min(100, len(X_train)))
                self.explainer = shap.KernelExplainer(model.predict, background)
            
            self.model = model
            
        except Exception as e:
            raise CustomException(e, sys)
    
    def explain_prediction(self, X: np.ndarray, feature_names: List[str] = None) -> Dict:
        """
        Generate SHAP explanation for a single prediction
        
        Args:
            X: Input features (single sample)
            feature_names: List of feature names
            
        Returns:
            Dictionary containing SHAP values and explanation data
        """
        try:
            if self.explainer is None:
                return {
                    'shap_values': {},
                    'base_value': 0,
                    'explanation': 'Explainer not initialized'
                }
            
            # Calculate SHAP values
            shap_values = self.explainer.shap_values(X)
            
            # Handle different SHAP value formats
            if isinstance(shap_values, list):
                # For multi-class, take the first class
                shap_values = shap_values[0]
            
            # Get base value
            if hasattr(self.explainer, 'expected_value'):
                base_value = self.explainer.expected_value
                if isinstance(base_value, np.ndarray):
                    base_value = float(base_value[0])
                else:
                    base_value = float(base_value)
            else:
                base_value = 0.0
            
            # Create feature importance dictionary
            if feature_names is None:
                feature_names = [f'feature_{i}' for i in range(len(shap_values[0]))]
            
            # Get SHAP values for the single prediction
            if len(shap_values.shape) > 1:
                shap_vals = shap_values[0]
            else:
                shap_vals = shap_values
            
            # Create sorted feature importance
            feature_importance = {}
            for i, (name, value) in enumerate(zip(feature_names, shap_vals)):
                display_name = FEATURE_DISPLAY_NAMES.get(name, name)
                feature_importance[display_name] = float(value)
            
            # Sort by absolute importance
            sorted_importance = dict(sorted(
                feature_importance.items(),
                key=lambda x: abs(x[1]),
                reverse=True
            ))
            
            return {
                'shap_values': sorted_importance,
                'base_value': base_value,
                'feature_values': {
                    FEATURE_DISPLAY_NAMES.get(name, name): float(val) 
                    for name, val in zip(feature_names, X[0])
                },
                'top_factors': list(sorted_importance.keys())[:5]
            }
            
        except Exception as e:
            print(f"Error in explain_prediction: {str(e)}")
            return {
                'shap_values': {},
                'base_value': 0,
                'explanation': f'Error generating explanation: {str(e)}'
            }
    
    def get_feature_importance(self, X: np.ndarray, feature_names: List[str] = None) -> Dict:
        """
        Calculate global feature importance
        
        Args:
            X: Input features (multiple samples)
            feature_names: List of feature names
            
        Returns:
            Dictionary of feature importance scores
        """
        try:
            if self.explainer is None:
                return {}
            
            # Calculate SHAP values for all samples
            shap_values = self.explainer.shap_values(X)
            
            if isinstance(shap_values, list):
                shap_values = shap_values[0]
            
            # Calculate mean absolute SHAP values
            mean_abs_shap = np.abs(shap_values).mean(axis=0)
            
            if feature_names is None:
                feature_names = [f'feature_{i}' for i in range(len(mean_abs_shap))]
            
            # Create importance dictionary
            importance = {}
            for name, value in zip(feature_names, mean_abs_shap):
                display_name = FEATURE_DISPLAY_NAMES.get(name, name)
                importance[display_name] = float(value)
            
            # Sort by importance
            sorted_importance = dict(sorted(
                importance.items(),
                key=lambda x: x[1],
                reverse=True
            ))
            
            return sorted_importance
            
        except Exception as e:
            print(f"Error in get_feature_importance: {str(e)}")
            return {}
    
    def save_explainer(self, filepath: str = EXPLAINER_PATH):
        """Save explainer to file"""
        try:
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            with open(filepath, 'wb') as f:
                pickle.dump(self.explainer, f)
        except Exception as e:
            raise CustomException(e, sys)
    
    def load_explainer(self, filepath: str = EXPLAINER_PATH):
        """Load explainer from file"""
        try:
            if os.path.exists(filepath):
                with open(filepath, 'rb') as f:
                    self.explainer = pickle.load(f)
                return True
            return False
        except Exception as e:
            print(f"Warning: Could not load explainer: {str(e)}")
            return False


def calculate_feature_importance_simple(model, feature_names: List[str]) -> Dict:
    """
    Calculate simple feature importance for models that support it
    
    Args:
        model: Trained model with feature_importances_ attribute
        feature_names: List of feature names
        
    Returns:
        Dictionary of feature importance scores
    """
    try:
        if hasattr(model, 'feature_importances_'):
            importances = model.feature_importances_
            
            importance_dict = {}
            for name, value in zip(feature_names, importances):
                display_name = FEATURE_DISPLAY_NAMES.get(name, name)
                importance_dict[display_name] = float(value)
            
            # Sort by importance
            sorted_importance = dict(sorted(
                importance_dict.items(),
                key=lambda x: x[1],
                reverse=True
            ))
            
            return sorted_importance
        else:
            return {}
            
    except Exception as e:
        print(f"Error calculating feature importance: {str(e)}")
        return {}
