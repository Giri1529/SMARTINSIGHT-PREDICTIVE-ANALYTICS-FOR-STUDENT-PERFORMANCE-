"""
Excel report generator for bulk predictions
Creates downloadable Excel files with predictions and analytics
"""
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils.dataframe import dataframe_to_rows
from typing import Dict, List
from src.config import DISPLAY_MAPPING
from src.exception import CustomException
import sys


class ReportGenerator:
    """Generates Excel reports for bulk predictions"""
    
    def __init__(self):
        self.risk_colors = {
            'Low': '92D050',      # Green
            'Medium': 'FFC000',   # Orange
            'High': 'FF0000'      # Red
        }
    
    def create_bulk_report(self, results_data: Dict, output_path: str):
        """
        Create comprehensive Excel report with multiple sheets
        
        Args:
            results_data: Dictionary with predictions and analytics
            output_path: Path to save Excel file
        """
        try:
            wb = Workbook()
            
            # Remove default sheet
            wb.remove(wb.active)
            
            # Create sheets
            self._create_summary_sheet(wb, results_data)
            self._create_predictions_sheet(wb, results_data['predictions'])
            self._create_at_risk_sheet(wb, results_data['predictions'])
            self._create_department_sheet(wb, results_data['department_analytics'])
            
            # Save workbook
            wb.save(output_path)
            
        except Exception as e:
            raise CustomException(e, sys)
    
    def _create_summary_sheet(self, wb: Workbook, data: Dict):
        """Create summary statistics sheet"""
        ws = wb.create_sheet("Summary")
        
        stats = data['overall_statistics']
        
        # Title
        ws['A1'] = "Bulk Prediction Summary Report"
        ws['A1'].font = Font(size=16, bold=True)
        
        # Overall statistics
        ws['A3'] = "Overall Statistics"
        ws['A3'].font = Font(size=14, bold=True)
        
        row = 4
        summary_data = [
            ['Total Students', stats['total_students']],
            ['Predicted to Pass', stats['predicted_pass']],
            ['Predicted to Fail', stats['predicted_fail']],
            ['Pass Percentage', f"{stats['pass_percentage']:.1f}%"],
            ['Fail Percentage', f"{stats['fail_percentage']:.1f}%"],
            ['Average Predicted Score', f"{stats['average_predicted_score']:.2f}"],
            ['', ''],
            ['Low Risk Students', stats['low_risk_count']],
            ['Medium Risk Students', stats['medium_risk_count']],
            ['High Risk Students', stats['high_risk_count']]
        ]
        
        for item in summary_data:
            ws[f'A{row}'] = item[0]
            ws[f'B{row}'] = item[1]
            if item[0]:
                ws[f'A{row}'].font = Font(bold=True)
            row += 1
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 20
    
    def _create_predictions_sheet(self, wb: Workbook, predictions: List[Dict]):
        """Create detailed predictions sheet with interventions"""
        ws = wb.create_sheet("Student Predictions")
        
        # Headers
        headers = [
            'Student ID', 'Department', 'Predicted Score', 'Pass/Fail', 
            'Risk Level', 'Severity', 'Confidence', 'Priority', 
            'Failure Reasons', 'Recommended Interventions',
            'Gender', 'Age', 'Reading Score', 'Writing Score',
            'Attendance (Days Absent)', 'Study Time', 'Previous Failures'
        ]
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True, color='FFFFFF')
            cell.fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        
        # Data rows
        for row_idx, pred in enumerate(predictions, 2):
            ws.cell(row=row_idx, column=1, value=pred['student_id'])
            ws.cell(row=row_idx, column=2, value=pred['department'])
            ws.cell(row=row_idx, column=3, value=round(pred['predicted_score'], 2))
            
            # Pass/Fail with color
            pass_fail_cell = ws.cell(row=row_idx, column=4, value=pred['pass_fail'])
            if pred['pass_fail'] == 'Fail':
                pass_fail_cell.fill = PatternFill(start_color='FFE6E6', end_color='FFE6E6', fill_type='solid')
            
            # Risk level with color
            risk_cell = ws.cell(row=row_idx, column=5, value=pred['risk_level'])
            risk_cell.fill = PatternFill(
                start_color=self.risk_colors[pred['risk_level']],
                end_color=self.risk_colors[pred['risk_level']],
                fill_type='solid'
            )
            if pred['risk_level'] in ['High', 'Medium']:
                risk_cell.font = Font(bold=True, color='FFFFFF')
            
            # Severity
            severity = pred.get('severity', 'none')
            severity_cell = ws.cell(row=row_idx, column=6, value=severity.title())
            if severity == 'critical':
                severity_cell.fill = PatternFill(start_color='FF0000', end_color='FF0000', fill_type='solid')
                severity_cell.font = Font(bold=True, color='FFFFFF')
            elif severity == 'high':
                severity_cell.fill = PatternFill(start_color='FFC000', end_color='FFC000', fill_type='solid')
            
            # Confidence
            ws.cell(row=row_idx, column=7, value=f"{pred['confidence']*100:.0f}%")
            
            # Priority (based on intervention plan)
            intervention_plan = pred.get('intervention_plan', {})
            priority = intervention_plan.get('timeframe', 'Monitor')
            ws.cell(row=row_idx, column=8, value=priority)
            
            # Failure reasons
            reasons_text = '; '.join(pred['failure_reasons'])
            ws.cell(row=row_idx, column=9, value=reasons_text)
            
            # Recommended interventions
            interventions = intervention_plan.get('specific_interventions', [])
            interventions_text = '; '.join(interventions) if interventions else 'Continue monitoring'
            ws.cell(row=row_idx, column=10, value=interventions_text)
            
            # Additional details
            ws.cell(row=row_idx, column=11, value=pred.get('gender', 'N/A'))
            ws.cell(row=row_idx, column=12, value=pred.get('age', 'N/A'))
            ws.cell(row=row_idx, column=13, value=pred.get('reading_score', 'N/A'))
            ws.cell(row=row_idx, column=14, value=pred.get('writting_score', 'N/A'))
            ws.cell(row=row_idx, column=15, value=pred.get('absences', 'N/A'))
            ws.cell(row=row_idx, column=16, value=pred.get('studytime', 'N/A'))
            ws.cell(row=row_idx, column=17, value=pred.get('failures', 'N/A'))
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 15  # Student ID
        ws.column_dimensions['B'].width = 20  # Department
        ws.column_dimensions['C'].width = 15  # Predicted Score
        ws.column_dimensions['D'].width = 12  # Pass/Fail
        ws.column_dimensions['E'].width = 12  # Risk Level
        ws.column_dimensions['F'].width = 12  # Severity
        ws.column_dimensions['G'].width = 12  # Confidence
        ws.column_dimensions['H'].width = 25  # Priority
        ws.column_dimensions['I'].width = 50  # Failure Reasons
        ws.column_dimensions['J'].width = 60  # Interventions
        for col in ['K', 'L', 'M', 'N', 'O', 'P', 'Q']:
            ws.column_dimensions[col].width = 15
        
        # Freeze header row
        ws.freeze_panes = 'A2'
    
    def _create_at_risk_sheet(self, wb: Workbook, predictions: List[Dict]):
        """Create at-risk students sheet with intervention details"""
        ws = wb.create_sheet("At-Risk Students")
        
        # Filter high and medium risk
        at_risk = [p for p in predictions if p['risk_level'] in ['High', 'Medium']]
        
        # Sort by severity and risk level
        severity_order = {'critical': 0, 'high': 1, 'moderate': 2, 'none': 3}
        at_risk.sort(key=lambda x: (
            severity_order.get(x.get('severity', 'none'), 3),
            0 if x['risk_level'] == 'High' else 1
        ))
        
        # Headers
        headers = [
            'Priority', 'Student ID', 'Department', 'Risk Level', 'Severity',
            'Predicted Score', 'Confidence', 'Key Failure Reasons', 
            'Intervention Timeframe', 'Recommended Actions'
        ]
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True, color='FFFFFF')
            cell.fill = PatternFill(start_color='FF6B6B', end_color='FF6B6B', fill_type='solid')
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        
        # Data rows
        for row_idx, pred in enumerate(at_risk, 2):
            # Priority number
            priority_cell = ws.cell(row=row_idx, column=1, value=row_idx - 1)
            priority_cell.font = Font(bold=True, size=12)
            priority_cell.alignment = Alignment(horizontal='center')
            
            ws.cell(row=row_idx, column=2, value=pred['student_id'])
            ws.cell(row=row_idx, column=3, value=pred['department'])
            
            # Risk level with color
            risk_cell = ws.cell(row=row_idx, column=4, value=pred['risk_level'])
            risk_cell.fill = PatternFill(
                start_color=self.risk_colors[pred['risk_level']],
                end_color=self.risk_colors[pred['risk_level']],
                fill_type='solid'
            )
            risk_cell.font = Font(bold=True, color='FFFFFF')
            
            # Severity
            severity = pred.get('severity', 'none')
            severity_cell = ws.cell(row=row_idx, column=5, value=severity.title())
            if severity == 'critical':
                severity_cell.fill = PatternFill(start_color='8B0000', end_color='8B0000', fill_type='solid')
                severity_cell.font = Font(bold=True, color='FFFFFF')
            elif severity == 'high':
                severity_cell.fill = PatternFill(start_color='FF8C00', end_color='FF8C00', fill_type='solid')
                severity_cell.font = Font(bold=True)
            
            ws.cell(row=row_idx, column=6, value=round(pred['predicted_score'], 2))
            ws.cell(row=row_idx, column=7, value=f"{pred['confidence']*100:.0f}%")
            
            # Key failure reasons (top 3)
            reasons = pred['failure_reasons'][:3] if len(pred['failure_reasons']) > 3 else pred['failure_reasons']
            ws.cell(row=row_idx, column=8, value='; '.join(reasons))
            
            # Intervention plan
            intervention_plan = pred.get('intervention_plan', {})
            timeframe = intervention_plan.get('timeframe', 'As soon as possible')
            ws.cell(row=row_idx, column=9, value=timeframe)
            
            # Priority actions
            priority_actions = intervention_plan.get('priority_actions', [])
            specific_interventions = intervention_plan.get('specific_interventions', [])
            all_actions = priority_actions + specific_interventions
            actions_text = '; '.join(all_actions[:5]) if all_actions else 'Contact student advisor'
            ws.cell(row=row_idx, column=10, value=actions_text)
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 10   # Priority
        ws.column_dimensions['B'].width = 15   # Student ID
        ws.column_dimensions['C'].width = 20   # Department
        ws.column_dimensions['D'].width = 12   # Risk Level
        ws.column_dimensions['E'].width = 12   # Severity
        ws.column_dimensions['F'].width = 15   # Predicted Score
        ws.column_dimensions['G'].width = 12   # Confidence
        ws.column_dimensions['H'].width = 50   # Failure Reasons
        ws.column_dimensions['I'].width = 25   # Timeframe
        ws.column_dimensions['J'].width = 60   # Actions
        
        # Freeze header row
        ws.freeze_panes = 'A2'
        
        # Add note at the top
        ws.insert_rows(1)
        note_cell = ws.cell(row=1, column=1, value=f"⚠️ URGENT: {len(at_risk)} students require intervention - Sorted by priority (Critical first)")
        note_cell.font = Font(bold=True, size=12, color='FF0000')
        ws.merge_cells('A1:J1')
    
    def _create_department_sheet(self, wb: Workbook, dept_analytics: Dict):
        """Create comprehensive department analytics sheet"""
        ws = wb.create_sheet("Department Analysis")
        
        # Extract department data
        departments = dept_analytics.get('departments', dept_analytics)
        rankings = dept_analytics.get('rankings', [])
        
        # Headers
        headers = [
            'Rank', 'Department', 'Total Students', 'Pass Count', 'Fail Count',
            'Pass %', 'Fail %', 'Avg Score', 'Low Risk', 'Medium Risk', 'High Risk',
            'Top Failure Reason', 'Performance Label'
        ]
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True, color='FFFFFF')
            cell.fill = PatternFill(start_color='70AD47', end_color='70AD47', fill_type='solid')
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        
        # Data rows - use rankings order
        if rankings:
            sorted_depts = [(r['department'], departments[r['department']]) for r in rankings]
        else:
            sorted_depts = list(departments.items())
        
        for row_idx, (dept, stats) in enumerate(sorted_depts, 2):
            rank = stats.get('performance_rank', row_idx - 1)
            rank_label = stats.get('rank_label', '')
            
            # Rank with color
            rank_cell = ws.cell(row=row_idx, column=1, value=rank)
            rank_cell.font = Font(bold=True, size=12)
            rank_cell.alignment = Alignment(horizontal='center')
            if rank == 1:
                rank_cell.fill = PatternFill(start_color='FFD700', end_color='FFD700', fill_type='solid')
            
            ws.cell(row=row_idx, column=2, value=dept)
            ws.cell(row=row_idx, column=3, value=stats['total'])
            ws.cell(row=row_idx, column=4, value=stats['pass'])
            ws.cell(row=row_idx, column=5, value=stats['fail'])
            
            # Pass percentage with conditional formatting
            pass_pct = stats['pass_percentage']
            pass_cell = ws.cell(row=row_idx, column=6, value=f"{pass_pct:.1f}%")
            if pass_pct >= 80:
                pass_cell.fill = PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid')
            elif pass_pct < 60:
                pass_cell.fill = PatternFill(start_color='FFC7CE', end_color='FFC7CE', fill_type='solid')
            
            ws.cell(row=row_idx, column=7, value=f"{stats['fail_percentage']:.1f}%")
            ws.cell(row=row_idx, column=8, value=round(stats['avg_predicted_score'], 2))
            ws.cell(row=row_idx, column=9, value=stats['low_risk'])
            ws.cell(row=row_idx, column=10, value=stats['medium_risk'])
            
            # High risk with warning color
            high_risk_cell = ws.cell(row=row_idx, column=11, value=stats['high_risk'])
            if stats['high_risk'] > 0:
                high_risk_cell.fill = PatternFill(start_color='FFE6E6', end_color='FFE6E6', fill_type='solid')
                high_risk_cell.font = Font(bold=True, color='FF0000')
            
            # Top failure reason
            top_reasons = stats.get('top_failure_reasons', [])
            if top_reasons:
                top_reason = top_reasons[0]
                reason_text = f"{top_reason['reason']} ({top_reason['count']} students, {top_reason['percentage']:.0f}%)"
                ws.cell(row=row_idx, column=12, value=reason_text)
            else:
                ws.cell(row=row_idx, column=12, value='N/A')
            
            # Performance label
            label_cell = ws.cell(row=row_idx, column=13, value=rank_label)
            if 'Top' in rank_label:
                label_cell.font = Font(bold=True, color='006100')
            elif 'Needs Most Support' in rank_label:
                label_cell.font = Font(bold=True, color='9C0006')
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 8    # Rank
        ws.column_dimensions['B'].width = 25   # Department
        ws.column_dimensions['C'].width = 15   # Total
        ws.column_dimensions['D'].width = 12   # Pass
        ws.column_dimensions['E'].width = 12   # Fail
        ws.column_dimensions['F'].width = 10   # Pass %
        ws.column_dimensions['G'].width = 10   # Fail %
        ws.column_dimensions['H'].width = 12   # Avg Score
        ws.column_dimensions['I'].width = 10   # Low Risk
        ws.column_dimensions['J'].width = 12   # Medium Risk
        ws.column_dimensions['K'].width = 12   # High Risk
        ws.column_dimensions['L'].width = 40   # Top Reason
        ws.column_dimensions['M'].width = 20   # Label
        
        # Freeze header row
        ws.freeze_panes = 'A2'
    
    def _generate_recommendations(self, prediction: Dict) -> List[str]:
        """Generate intervention recommendations based on failure reasons"""
        recommendations = []
        
        reasons = prediction['failure_reasons']
        
        for reason in reasons:
            if 'attendance' in reason.lower():
                recommendations.append('Schedule counseling for attendance improvement')
            elif 'internal marks' in reason.lower():
                recommendations.append('Provide additional tutoring and practice materials')
            elif 'previous failure' in reason.lower():
                recommendations.append('Enroll in remedial classes')
            elif 'study time' in reason.lower():
                recommendations.append('Create structured study schedule with mentor')
            elif 'health' in reason.lower():
                recommendations.append('Refer to student health services')
            elif 'support' in reason.lower():
                recommendations.append('Arrange peer mentoring and academic support')
            elif 'reading' in reason.lower() or 'writing' in reason.lower():
                recommendations.append('Focus on language skills development')
        
        if not recommendations:
            recommendations.append('General academic monitoring and support recommended')
        
        return recommendations


if __name__ == '__main__':
    print("Report generator module initialized")
