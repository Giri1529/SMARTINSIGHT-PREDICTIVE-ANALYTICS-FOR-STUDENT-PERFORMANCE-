"""
Bulk prediction engine for processing multiple students
Generates department-wise analytics and failure reasons
"""
import pandas as pd
import numpy as np
from typing import Dict, List
from src.pipeline.predict_pipeline import PredictPipeline
from src.config import FAILURE_REASONS, RISK_THRESHOLDS
from src.exception import CustomException
import sys


class BulkPredictor:
    """Handles bulk predictions for multiple students"""
    
    def __init__(self):
        """Initialize with prediction pipeline"""
        self.pipeline = PredictPipeline()
    
    def generate_failure_reasons(self, student_data: Dict, predicted_score: float, 
                                risk_level: str) -> Dict:
        """
        Generate human-readable failure reasons with severity and interventions
        
        Args:
            student_data: Student's input features
            predicted_score: Predicted math score
            risk_level: Risk level (Low/Medium/High)
            
        Returns:
            Dictionary with reasons, severity, and interventions
        """
        from src.explanation_templates import (
            FAILURE_REASON_TEMPLATES, get_intervention_plan, SEVERITY_LEVELS
        )
        
        # Only generate detailed reasons for Medium and High risk students
        if risk_level == 'Low':
            return {
                'reasons': ['Student performing well'],
                'reason_details': [],
                'severity': 'none',
                'intervention_plan': {
                    'timeframe': 'Routine monitoring',
                    'actions': ['Continue current support', 'Provide enrichment opportunities']
                }
            }
        
        reason_keys = []
        reason_details = []
        
        # Check attendance
        absences = student_data.get('absences', 0)
        if absences > 10:
            reason_keys.append('low_attendance')
            template = FAILURE_REASON_TEMPLATES['low_attendance']['template']
            reason_details.append({
                'key': 'low_attendance',
                'message': template.format(value=absences),
                'severity': FAILURE_REASON_TEMPLATES['low_attendance']['severity'],
                'intervention': FAILURE_REASON_TEMPLATES['low_attendance']['intervention']
            })
        
        # Check internal marks
        g1 = student_data.get('G1', 0)
        g2 = student_data.get('G2', 0)
        if g1 < 10 or g2 < 10:
            reason_keys.append('poor_internal')
            template = FAILURE_REASON_TEMPLATES['poor_internal']['template']
            reason_details.append({
                'key': 'poor_internal',
                'message': template.format(g1=g1, g2=g2),
                'severity': FAILURE_REASON_TEMPLATES['poor_internal']['severity'],
                'intervention': FAILURE_REASON_TEMPLATES['poor_internal']['intervention']
            })
        
        # Check previous failures
        failures = student_data.get('failures', 0)
        if failures > 0:
            reason_keys.append('previous_failures')
            template = FAILURE_REASON_TEMPLATES['previous_failures']['template']
            reason_details.append({
                'key': 'previous_failures',
                'message': template.format(count=failures),
                'severity': FAILURE_REASON_TEMPLATES['previous_failures']['severity'],
                'intervention': FAILURE_REASON_TEMPLATES['previous_failures']['intervention']
            })
        
        # Check study time
        studytime = student_data.get('studytime', 0)
        if studytime < 2:
            reason_keys.append('insufficient_study')
            template = FAILURE_REASON_TEMPLATES['insufficient_study']['template']
            reason_details.append({
                'key': 'insufficient_study',
                'message': template.format(hours=studytime),
                'severity': FAILURE_REASON_TEMPLATES['insufficient_study']['severity'],
                'intervention': FAILURE_REASON_TEMPLATES['insufficient_study']['intervention']
            })
        
        # Check health
        health = student_data.get('health', 5)
        if health < 3:
            reason_keys.append('health_issues')
            template = FAILURE_REASON_TEMPLATES['health_issues']['template']
            reason_details.append({
                'key': 'health_issues',
                'message': template.format(rating=health),
                'severity': FAILURE_REASON_TEMPLATES['health_issues']['severity'],
                'intervention': FAILURE_REASON_TEMPLATES['health_issues']['intervention']
            })
        
        # Check support
        if student_data.get('famsup') == 'no':
            reason_keys.append('no_family_support')
            template = FAILURE_REASON_TEMPLATES['no_family_support']['template']
            reason_details.append({
                'key': 'no_family_support',
                'message': template,
                'severity': FAILURE_REASON_TEMPLATES['no_family_support']['severity'],
                'intervention': FAILURE_REASON_TEMPLATES['no_family_support']['intervention']
            })
        
        if student_data.get('schoolsup') == 'no':
            reason_keys.append('no_academic_support')
            template = FAILURE_REASON_TEMPLATES['no_academic_support']['template']
            reason_details.append({
                'key': 'no_academic_support',
                'message': template,
                'severity': FAILURE_REASON_TEMPLATES['no_academic_support']['severity'],
                'intervention': FAILURE_REASON_TEMPLATES['no_academic_support']['intervention']
            })
        
        # Check reading/writing scores
        reading = student_data.get('reading_score', 0)
        writing = student_data.get('writting_score', 0)
        
        if reading < 50:
            reason_keys.append('low_reading')
            template = FAILURE_REASON_TEMPLATES['low_reading']['template']
            reason_details.append({
                'key': 'low_reading',
                'message': template.format(score=reading),
                'severity': FAILURE_REASON_TEMPLATES['low_reading']['severity'],
                'intervention': FAILURE_REASON_TEMPLATES['low_reading']['intervention']
            })
        
        if writing < 50:
            reason_keys.append('low_writing')
            template = FAILURE_REASON_TEMPLATES['low_writing']['template']
            reason_details.append({
                'key': 'low_writing',
                'message': template.format(score=writing),
                'severity': FAILURE_REASON_TEMPLATES['low_writing']['severity'],
                'intervention': FAILURE_REASON_TEMPLATES['low_writing']['intervention']
            })
        
        # If no specific reasons found but student is at risk
        if len(reason_details) == 0:
            reason_keys.append('overall_risk')
            template = FAILURE_REASON_TEMPLATES['overall_risk']['template']
            reason_details.append({
                'key': 'overall_risk',
                'message': template.format(score=predicted_score),
                'severity': FAILURE_REASON_TEMPLATES['overall_risk']['severity'],
                'intervention': FAILURE_REASON_TEMPLATES['overall_risk']['intervention']
            })
        
        # Sort by severity (critical first)
        severity_order = {'critical': 0, 'high': 1, 'moderate': 2}
        reason_details.sort(key=lambda x: severity_order.get(x['severity'], 3))
        
        # Get intervention plan
        intervention_plan = get_intervention_plan(reason_keys)
        
        return {
            'reasons': [r['message'] for r in reason_details],
            'reason_details': reason_details,
            'severity': intervention_plan['severity'],
            'intervention_plan': intervention_plan
        }
    
    def predict_bulk(self, df: pd.DataFrame, student_ids: List, 
                    departments: List) -> Dict:
        """
        Make predictions for multiple students
        
        Args:
            df: DataFrame with student data
            student_ids: List of student IDs
            departments: List of departments
            
        Returns:
            Dictionary with predictions and analytics
        """
        try:
            results = []
            
            # Process each student
            for idx, row in df.iterrows():
                # Prepare data for prediction
                student_df = pd.DataFrame([row])
                
                # Make prediction (without saving to DB for bulk)
                prediction = self.pipeline.predict(student_df, save_to_db=False)
                
                # Generate failure reasons with enhanced details
                student_dict = row.to_dict()
                failure_data = self.generate_failure_reasons(
                    student_dict,
                    prediction['predicted_math_score'],
                    prediction['risk_level']
                )
                
                # Compile result
                result = {
                    'student_id': student_ids[idx] if idx < len(student_ids) else f'STU{idx+1}',
                    'department': departments[idx] if idx < len(departments) else 'Unknown',
                    'predicted_score': prediction['predicted_math_score'],
                    'risk_level': prediction['risk_level'],
                    'confidence': prediction['confidence_score'],
                    'failure_reasons': failure_data['reasons'],
                    'failure_reason_details': failure_data['reason_details'],
                    'severity': failure_data['severity'],
                    'intervention_plan': failure_data['intervention_plan'],
                    'pass_fail': 'Pass' if prediction['predicted_math_score'] >= 50 else 'Fail',
                    **student_dict  # Include all input features
                }
                
                results.append(result)
            
            # Generate department-wise analytics
            dept_analytics = self.calculate_department_analytics(results)
            
            # Generate overall statistics
            overall_stats = self.calculate_overall_statistics(results)
            
            return {
                'predictions': results,
                'department_analytics': dept_analytics,
                'overall_statistics': overall_stats,
                'total_students': len(results)
            }
            
        except Exception as e:
            raise CustomException(e, sys)
    
    def calculate_department_analytics(self, results: List[Dict]) -> Dict:
        """
        Calculate comprehensive department-wise statistics
        
        Args:
            results: List of prediction results
            
        Returns:
            Department analytics dictionary with detailed metrics
        """
        from collections import Counter
        
        dept_stats = {}
        
        # Group by department
        for result in results:
            dept = result['department']
            
            if dept not in dept_stats:
                dept_stats[dept] = {
                    'total': 0,
                    'pass': 0,
                    'fail': 0,
                    'low_risk': 0,
                    'medium_risk': 0,
                    'high_risk': 0,
                    'avg_score': [],
                    'failure_reasons': [],  # Track all failure reasons
                    'severity_counts': {'critical': 0, 'high': 0, 'moderate': 0, 'none': 0}
                }
            
            dept_stats[dept]['total'] += 1
            dept_stats[dept]['avg_score'].append(result['predicted_score'])
            
            # Track pass/fail
            if result['pass_fail'] == 'Pass':
                dept_stats[dept]['pass'] += 1
            else:
                dept_stats[dept]['fail'] += 1
            
            # Track risk levels
            risk = result['risk_level']
            if risk == 'Low':
                dept_stats[dept]['low_risk'] += 1
            elif risk == 'Medium':
                dept_stats[dept]['medium_risk'] += 1
            else:
                dept_stats[dept]['high_risk'] += 1
            
            # Track failure reasons
            if 'failure_reason_details' in result and result['failure_reason_details']:
                for reason_detail in result['failure_reason_details']:
                    dept_stats[dept]['failure_reasons'].append(reason_detail['key'])
            
            # Track severity
            severity = result.get('severity', 'none')
            if severity in dept_stats[dept]['severity_counts']:
                dept_stats[dept]['severity_counts'][severity] += 1
        
        # Calculate aggregates and rankings
        dept_rankings = []
        
        for dept in dept_stats:
            total = dept_stats[dept]['total']
            
            # Calculate percentages
            dept_stats[dept]['pass_percentage'] = (dept_stats[dept]['pass'] / total * 100) if total > 0 else 0
            dept_stats[dept]['fail_percentage'] = (dept_stats[dept]['fail'] / total * 100) if total > 0 else 0
            dept_stats[dept]['avg_predicted_score'] = np.mean(dept_stats[dept]['avg_score']) if dept_stats[dept]['avg_score'] else 0
            
            # Calculate risk percentages
            dept_stats[dept]['high_risk_percentage'] = (dept_stats[dept]['high_risk'] / total * 100) if total > 0 else 0
            dept_stats[dept]['medium_risk_percentage'] = (dept_stats[dept]['medium_risk'] / total * 100) if total > 0 else 0
            
            # Get most common failure reasons
            if dept_stats[dept]['failure_reasons']:
                reason_counts = Counter(dept_stats[dept]['failure_reasons'])
                dept_stats[dept]['top_failure_reasons'] = [
                    {'reason': reason, 'count': count, 'percentage': (count / total * 100)}
                    for reason, count in reason_counts.most_common(5)
                ]
            else:
                dept_stats[dept]['top_failure_reasons'] = []
            
            # Remove raw data
            del dept_stats[dept]['avg_score']
            del dept_stats[dept]['failure_reasons']
            
            # Add to rankings
            dept_rankings.append({
                'department': dept,
                'pass_percentage': dept_stats[dept]['pass_percentage'],
                'avg_score': dept_stats[dept]['avg_predicted_score'],
                'high_risk_count': dept_stats[dept]['high_risk']
            })
        
        # Sort rankings by pass percentage (descending)
        dept_rankings.sort(key=lambda x: x['pass_percentage'], reverse=True)
        
        # Add rank to each department
        for idx, ranking in enumerate(dept_rankings, 1):
            dept = ranking['department']
            dept_stats[dept]['performance_rank'] = idx
            dept_stats[dept]['rank_label'] = self._get_rank_label(idx, len(dept_rankings))
        
        return {
            'departments': dept_stats,
            'rankings': dept_rankings,
            'total_departments': len(dept_stats)
        }
    
    def _get_rank_label(self, rank: int, total: int) -> str:
        """Get human-readable rank label"""
        if rank == 1:
            return 'Top Performer'
        elif rank == total:
            return 'Needs Most Support'
        elif rank <= total * 0.33:
            return 'Above Average'
        elif rank <= total * 0.67:
            return 'Average'
        else:
            return 'Below Average'
    
    def calculate_overall_statistics(self, results: List[Dict]) -> Dict:
        """
        Calculate overall statistics across all students
        
        Args:
            results: List of prediction results
            
        Returns:
            Overall statistics dictionary
        """
        total = len(results)
        pass_count = sum(1 for r in results if r['pass_fail'] == 'Pass')
        fail_count = total - pass_count
        
        low_risk = sum(1 for r in results if r['risk_level'] == 'Low')
        medium_risk = sum(1 for r in results if r['risk_level'] == 'Medium')
        high_risk = sum(1 for r in results if r['risk_level'] == 'High')
        
        avg_score = np.mean([r['predicted_score'] for r in results]) if results else 0
        
        return {
            'total_students': total,
            'predicted_pass': pass_count,
            'predicted_fail': fail_count,
            'pass_percentage': (pass_count / total * 100) if total > 0 else 0,
            'fail_percentage': (fail_count / total * 100) if total > 0 else 0,
            'low_risk_count': low_risk,
            'medium_risk_count': medium_risk,
            'high_risk_count': high_risk,
            'average_predicted_score': avg_score
        }
    
    def get_at_risk_students(self, results: List[Dict], 
                            risk_levels: List[str] = ['High', 'Medium']) -> List[Dict]:
        """
        Filter students by risk level
        
        Args:
            results: List of prediction results
            risk_levels: Risk levels to include
            
        Returns:
            Filtered list of at-risk students
        """
        return [r for r in results if r['risk_level'] in risk_levels]


if __name__ == '__main__':
    print("Bulk predictor module initialized")
