import sys
import pandas as pd
import numpy as np
from src.utils import load_object
from src.exception import CustomException
from src.config import (
    MODEL_PATH, PREPROCESSOR_PATH, EXPLAINER_PATH,
    RISK_THRESHOLDS, RISK_LEVEL_DESCRIPTIONS, CONFIDENCE_PARAMS,
    ALL_FEATURES, CATEGORICAL_FEATURES, NUMERICAL_FEATURES
)
from src.database import db
from src.components.explainability import ExplainabilityEngine, calculate_feature_importance_simple
from src.student_tips import get_student_tips, generate_study_plan, MOTIVATIONAL_MESSAGES

class PredictPipeline:
    def __init__(self):
        """Initialize prediction pipeline with model, preprocessor, and explainer"""
        try:
            # Load model and preprocessor
            self.model = load_object(file_path=MODEL_PATH)
            self.preprocessor = load_object(file_path=PREPROCESSOR_PATH)
            
            # Try to load explainer
            self.explainer_engine = ExplainabilityEngine()
            explainer_loaded = self.explainer_engine.load_explainer(EXPLAINER_PATH)
            
            if not explainer_loaded:
                print("Warning: SHAP explainer not found. Explanations will be limited.")
                
        except Exception as e:
            raise CustomException(e, sys)
    
    def categorize_risk(self, predicted_score: float) -> str:
        """
        Categorize student into risk levels based on predicted score
        
        Args:
            predicted_score: Predicted math score
            
        Returns:
            Risk level: 'Low', 'Medium', or 'High'
        """
        if predicted_score >= RISK_THRESHOLDS['medium']:
            return 'Low'
        elif predicted_score >= RISK_THRESHOLDS['high']:
            return 'Medium'
        else:
            return 'High'
    
    def predict(self, features: pd.DataFrame, save_to_db: bool = True, user_id: int = None) -> dict:
        """
        Make prediction with risk categorization and explanations
        
        Args:
            features: Input features as DataFrame
            save_to_db: Whether to save prediction to database
            user_id: ID of the user making the prediction (optional)
            
        Returns:
            Dictionary containing prediction, risk level, and explanations
        """
        try:
            # Store original input for database and confidence calculation
            original_input = features.iloc[0].to_dict()
            
            # Transform features
            data_scaled = self.preprocessor.transform(features)
            
            # Make prediction
            prediction = self.model.predict(data_scaled)
            predicted_score = float(prediction[0])
            
            # Categorize risk
            risk_level = self.categorize_risk(predicted_score)
            
            # Calculate confidence score with original features
            confidence_score = self._calculate_confidence(data_scaled, original_input)
            
            # Get risk explanation
            risk_explanation = self.get_risk_explanation(risk_level, predicted_score, confidence_score)
            
            # Get feature importance (simple method)
            feature_importance = calculate_feature_importance_simple(
                self.model, 
                ALL_FEATURES
            )
            
            # Get SHAP explanations if available
            shap_explanation = {}
            if self.explainer_engine.explainer is not None:
                try:
                    shap_explanation = self.explainer_engine.explain_prediction(
                        data_scaled,
                        ALL_FEATURES
                    )
                except Exception as e:
                    print(f"Warning: Could not generate SHAP explanation: {str(e)}")
            
            # Generate failure reasons for student tips
            failure_reasons = self._identify_failure_reasons(original_input, predicted_score)
            
            # Get personalized student tips
            student_tips = get_student_tips(failure_reasons, risk_level, original_input)
            
            # Generate study plan
            study_plan = generate_study_plan(original_input, predicted_score, risk_level)
            
            # Prepare result
            result = {
                'predicted_math_score': round(predicted_score, 2),
                'risk_level': risk_level,
                'risk_explanation': risk_explanation,
                'confidence_score': round(confidence_score, 2),
                'feature_importance': feature_importance,
                'shap_explanation': shap_explanation,
                'recommendations': self._generate_recommendations(
                    risk_level, 
                    original_input,
                    feature_importance
                ),
                'student_tips': student_tips,
                'study_plan': study_plan,
                'failure_reasons': failure_reasons
            }
            
            # Save to database if requested
            if save_to_db:
                try:
                    prediction_data = {
                        **original_input,
                        'user_id': user_id,
                        'predicted_math_score': predicted_score,
                        'risk_level': risk_level,
                        'confidence_score': confidence_score,
                        'feature_importance': feature_importance,
                        'shap_values': shap_explanation.get('shap_values', {})
                    }
                    db.save_prediction(prediction_data)
                except Exception as e:
                    print(f"Warning: Could not save to database: {str(e)}")
            
            return result
            
        except Exception as e:
            raise CustomException(e, sys)
    
    def get_risk_explanation(self, risk_level: str, predicted_score: float, 
                            confidence_score: float) -> dict:
        """
        Generate human-readable explanation for risk level
        
        Args:
            risk_level: Risk level (Low/Medium/High)
            predicted_score: Predicted math score
            confidence_score: Confidence in prediction
            
        Returns:
            Dictionary with explanation details
        """
        try:
            risk_info = RISK_LEVEL_DESCRIPTIONS.get(risk_level, {})
            
            # Build explanation
            explanation = {
                'level': risk_level,
                'description': risk_info.get('description', 'Risk level assessment'),
                'recommended_action': risk_info.get('action', 'Monitor student progress'),
                'priority': risk_info.get('priority', 2),
                'predicted_score': round(predicted_score, 2),
                'confidence': round(confidence_score * 100, 1),
                'confidence_label': self._get_confidence_label(confidence_score),
                'detailed_explanation': self._build_detailed_explanation(
                    risk_level, predicted_score, confidence_score
                )
            }
            
            return explanation
            
        except Exception as e:
            print(f"Warning: Could not generate risk explanation: {str(e)}")
            return {
                'level': risk_level,
                'description': f'{risk_level} risk of failure',
                'recommended_action': 'Monitor student progress',
                'priority': 2
            }
    
    def _get_confidence_label(self, confidence_score: float) -> str:
        """Convert confidence score to human-readable label"""
        if confidence_score >= 0.85:
            return 'Very High'
        elif confidence_score >= 0.75:
            return 'High'
        elif confidence_score >= 0.65:
            return 'Moderate'
        else:
            return 'Low'
    
    def _build_detailed_explanation(self, risk_level: str, predicted_score: float,
                                   confidence_score: float) -> str:
        """Build detailed human-readable explanation"""
        confidence_label = self._get_confidence_label(confidence_score)
        
        if risk_level == 'High':
            return (f"The student is predicted to score {predicted_score:.1f} out of 100, "
                   f"which is significantly below the passing threshold of 50. "
                   f"Our model has {confidence_label.lower()} confidence ({confidence_score*100:.0f}%) "
                   f"in this prediction. Immediate intervention is strongly recommended.")
        elif risk_level == 'Medium':
            return (f"The student is predicted to score {predicted_score:.1f} out of 100, "
                   f"which is in the borderline range (40-60). "
                   f"Our model has {confidence_label.lower()} confidence ({confidence_score*100:.0f}%) "
                   f"in this prediction. Additional support should be provided to ensure success.")
        else:  # Low risk
            return (f"The student is predicted to score {predicted_score:.1f} out of 100, "
                   f"which indicates good performance. "
                   f"Our model has {confidence_label.lower()} confidence ({confidence_score*100:.0f}%) "
                   f"in this prediction. Continue current support and consider enrichment opportunities.")

    
    def _calculate_confidence(self, data_scaled: np.ndarray, original_features: dict = None) -> float:
        """
        Calculate confidence score for the prediction using multiple factors
        
        Args:
            data_scaled: Scaled input features
            original_features: Original unscaled features for quality assessment
            
        Returns:
            Confidence score between 0 and 1
        """
        try:
            confidence_components = []
            
            # Component 1: Ensemble variance (for tree-based models)
            if hasattr(self.model, 'estimators_'):
                # Get predictions from all trees
                tree_predictions = np.array([
                    tree.predict(data_scaled)[0] 
                    for tree in self.model.estimators_
                ])
                
                # Calculate coefficient of variation (inverse of confidence)
                std = np.std(tree_predictions)
                mean = np.mean(tree_predictions)
                
                if mean != 0:
                    cv = std / abs(mean)
                    # Convert to confidence (lower CV = higher confidence)
                    # Use configurable threshold
                    cv_confidence = max(0, min(1, 1 - (cv / CONFIDENCE_PARAMS['cv_threshold'])))
                else:
                    cv_confidence = 0.5
                
                confidence_components.append(
                    cv_confidence * CONFIDENCE_PARAMS['ensemble_weight']
                )
            else:
                # Default for non-ensemble models
                confidence_components.append(0.75 * CONFIDENCE_PARAMS['ensemble_weight'])
            
            # Component 2: Feature quality assessment
            if original_features:
                feature_quality = self._assess_feature_quality(original_features)
                confidence_components.append(
                    feature_quality * CONFIDENCE_PARAMS['feature_quality_weight']
                )
            else:
                confidence_components.append(0.75 * CONFIDENCE_PARAMS['feature_quality_weight'])
            
            # Combine components
            total_confidence = sum(confidence_components)
            
            # Clamp to configured range
            final_confidence = max(
                CONFIDENCE_PARAMS['min_confidence'],
                min(CONFIDENCE_PARAMS['max_confidence'], total_confidence)
            )
            
            return final_confidence
                
        except Exception as e:
            print(f"Warning: Could not calculate confidence: {str(e)}")
            return 0.75
    
    def _assess_feature_quality(self, features: dict) -> float:
        """
        Assess the quality of input features for confidence calculation
        
        Args:
            features: Dictionary of original feature values
            
        Returns:
            Quality score between 0 and 1
        """
        try:
            quality_score = 1.0
            
            # Check for critical features
            reading_score = features.get('reading_score', 0)
            writing_score = features.get('writting_score', 0)
            
            # Penalize if scores are at extremes (might be data quality issues)
            if reading_score <= 0 or reading_score >= 100:
                quality_score *= 0.9
            if writing_score <= 0 or writing_score >= 100:
                quality_score *= 0.9
            
            # Reward if we have complete information
            if features.get('test_preparation_course') and features.get('test_preparation_course') != 'unknown':
                quality_score *= 1.05
            
            # Ensure score is in valid range
            return max(0.5, min(1.0, quality_score))
            
        except Exception as e:
            print(f"Warning: Could not assess feature quality: {str(e)}")
            return 0.75
    
    def _generate_recommendations(self, risk_level: str, student_data: dict, 
                                 feature_importance: dict) -> list:
        """
        Generate personalized recommendations based on risk level and student data
        
        Args:
            risk_level: Student's risk level
            student_data: Student's input data
            feature_importance: Feature importance scores
            
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        if risk_level == 'High':
            recommendations.append("⚠️ Immediate intervention recommended - student is at high risk")
            recommendations.append("Schedule one-on-one tutoring sessions")
            recommendations.append("Consider peer mentoring program")
        elif risk_level == 'Medium':
            recommendations.append("⚡ Moderate support needed - monitor progress closely")
            recommendations.append("Recommend additional practice materials")
        else:
            recommendations.append("✅ Student is performing well - maintain current trajectory")
            recommendations.append("Consider advanced enrichment opportunities")
        
        # Specific recommendations based on scores
        reading_score = student_data.get('reading_score', 0)
        writing_score = student_data.get('writting_score', 0)
        
        if reading_score < 50:
            recommendations.append("📚 Focus on improving reading comprehension skills")
        
        if writing_score < 50:
            recommendations.append("✍️ Enhance writing skills through regular practice")
        
        # Recommendations based on other factors
        if student_data.get('test_preparation_course') == 'none':
            recommendations.append("📖 Strongly recommend enrolling in test preparation course")
        
        if student_data.get('lunch') == 'free/reduced':
            recommendations.append("🎯 Ensure access to additional academic support resources")
        
        return recommendations
    
    def _identify_failure_reasons(self, student_data: dict, predicted_score: float) -> list:
        """
        Identify specific failure reasons based on student data
        
        Args:
            student_data: Student's input data
            predicted_score: Predicted math score
            
        Returns:
            List of failure reason strings
        """
        reasons = []
        
        reading_score = student_data.get('reading_score', 0)
        writing_score = student_data.get('writting_score', 0)
        test_prep = student_data.get('test_preparation_course', 'completed')
        
        # Check reading score
        if reading_score < 50:
            reasons.append('low_reading')
        
        # Check writing score
        if writing_score < 50:
            reasons.append('low_writing')
        
        # Check test preparation
        if test_prep == 'none':
            reasons.append('no_test_prep')
        
        # Check lunch type (indicator of socioeconomic status)
        if student_data.get('lunch') == 'free/reduced':
            reasons.append('no_academic_support')
        
        # If predicted score is very low, add general reason
        if predicted_score < 40:
            reasons.append('insufficient_study')
        
        return reasons


class CustomData:
    def __init__(self,
        gender: str,
        race_ethnicity: str,
        parental_level_of_education: str,
        lunch: str,
        test_preparation_course: str,
        reading_score: float,
        writting_score: float):
        
        self.gender = gender
        self.race_ethnicity = race_ethnicity
        self.parental_level_of_education = parental_level_of_education
        self.lunch = lunch
        self.test_preparation_course = test_preparation_course
        self.reading_score = reading_score
        self.writting_score = writting_score

    def get_data_as_data_frame(self):
        try:
            custom_data_input_dict = {
                "gender": [self.gender],
                "race_ethnicity": [self.race_ethnicity],
                "parental_level_of_education": [self.parental_level_of_education],
                "lunch": [self.lunch],
                "test_preparation_course": [self.test_preparation_course],
                "reading_score": [self.reading_score],
                "writting_score": [self.writting_score],
            }
           
            return pd.DataFrame(custom_data_input_dict)
        except Exception as e:
            raise CustomException(e, sys)


def test_prediction():
    """Test the prediction pipeline"""
    print("Testing enhanced prediction pipeline...")
    
    # Create test data
    test_data = CustomData(
        gender='male',
        race_ethnicity='group A',
        parental_level_of_education="bachelor's degree",
        lunch='standard',
        test_preparation_course='completed',
        reading_score=75.0,
        writting_score=80.0
    )
    
    # Get DataFrame
    test_df = test_data.get_data_as_data_frame()
    
    # Make prediction
    pipeline = PredictPipeline()
    result = pipeline.predict(test_df, save_to_db=False)
    
    print(f"\n[OK] Prediction: {result['predicted_math_score']}")
    print(f"[OK] Risk Level: {result['risk_level']}")
    print(f"[OK] Confidence: {result['confidence_score']}")
    print(f"[OK] Top Features: {list(result['feature_importance'].keys())[:3]}")
    print(f"[OK] Recommendations: {len(result['recommendations'])} generated")
    
    print("\nPrediction pipeline test passed!")
    return result


if __name__ == '__main__':
    test_prediction()