"""
Explanation Templates for Student Performance Risk Prediction System
Provides human-readable, stakeholder-specific explanation templates
"""

# Severity levels for failure reasons
SEVERITY_LEVELS = {
    'critical': {'level': 3, 'label': 'Critical', 'color': '#ef4444'},
    'high': {'level': 2, 'label': 'High', 'color': '#f59e0b'},
    'moderate': {'level': 1, 'label': 'Moderate', 'color': '#eab308'}
}

# Enhanced failure reason templates with severity and interventions
FAILURE_REASON_TEMPLATES = {
    'low_attendance': {
        'template': 'Low attendance: {value} days absent this semester',
        'severity': 'critical',
        'intervention': 'Schedule attendance counseling session; identify barriers to attendance',
        'stakeholder_messages': {
            'admin': 'Student has missed {value} days - immediate attendance intervention required',
            'faculty': 'Frequent absences ({value} days) impacting learning - recommend counseling',
            'counselor': 'Attendance issue: {value} absences - investigate underlying causes (health, family, transportation)'
        }
    },
    'poor_internal': {
        'template': 'Poor internal assessment scores (G1: {g1}/20, G2: {g2}/20)',
        'severity': 'critical',
        'intervention': 'Provide intensive tutoring; review study methods; consider remedial classes',
        'stakeholder_messages': {
            'admin': 'Failing internal assessments (G1:{g1}, G2:{g2}) - urgent academic support needed',
            'faculty': 'Weak performance in continuous assessments - recommend extra help sessions',
            'counselor': 'Struggling with coursework (G1:{g1}, G2:{g2}) - assess learning difficulties and study habits'
        }
    },
    'previous_failures': {
        'template': 'History of {count} previous course failure(s)',
        'severity': 'high',
        'intervention': 'Enroll in remedial program; assign academic mentor; develop personalized study plan',
        'stakeholder_messages': {
            'admin': '{count} previous failure(s) - student needs structured support program',
            'faculty': 'Repeat student with {count} failure(s) - may need alternative teaching approach',
            'counselor': 'Pattern of failure ({count} times) - explore learning barriers and motivation'
        }
    },
    'insufficient_study': {
        'template': 'Insufficient study time: only {hours} hours per week',
        'severity': 'high',
        'intervention': 'Create structured study schedule; teach time management; provide study skills workshop',
        'stakeholder_messages': {
            'admin': 'Inadequate study time ({hours} hrs/week) - recommend study skills program',
            'faculty': 'Limited study effort ({hours} hrs/week) - discuss expectations and time management',
            'counselor': 'Low study commitment ({hours} hrs/week) - address time management and motivation'
        }
    },
    'health_issues': {
        'template': 'Health concerns affecting performance (health rating: {rating}/5)',
        'severity': 'moderate',
        'intervention': 'Refer to student health services; consider accommodations; monitor wellbeing',
        'stakeholder_messages': {
            'admin': 'Health issues reported (rating:{rating}/5) - coordinate with health services',
            'faculty': 'Student health concerns (rating:{rating}/5) - be flexible with deadlines if needed',
            'counselor': 'Health impacting studies (rating:{rating}/5) - connect with health services and discuss accommodations'
        }
    },
    'no_family_support': {
        'template': 'Lack of family support for education',
        'severity': 'moderate',
        'intervention': 'Provide peer mentoring; connect with student support groups; offer counseling',
        'stakeholder_messages': {
            'admin': 'No family support - ensure access to institutional support systems',
            'faculty': 'Limited family support - provide extra encouragement and resources',
            'counselor': 'Lacking family support - build alternative support network through peers and mentors'
        }
    },
    'no_academic_support': {
        'template': 'No access to academic support resources',
        'severity': 'high',
        'intervention': 'Enroll in tutoring program; provide study materials; assign peer tutor',
        'stakeholder_messages': {
            'admin': 'Not utilizing academic support - proactively enroll in support programs',
            'faculty': 'Student needs academic support - direct to tutoring center and office hours',
            'counselor': 'Requires academic support - connect with tutoring services and study groups'
        }
    },
    'low_reading': {
        'template': 'Low reading comprehension score: {score}/100',
        'severity': 'high',
        'intervention': 'Reading skills workshop; provide reading materials; one-on-one literacy support',
        'stakeholder_messages': {
            'admin': 'Reading deficiency ({score}/100) - literacy intervention needed',
            'faculty': 'Weak reading skills ({score}/100) - provide supplementary materials and support',
            'counselor': 'Reading challenges ({score}/100) - assess for learning disabilities; provide literacy resources'
        }
    },
    'low_writing': {
        'template': 'Low writing skills score: {score}/100',
        'severity': 'high',
        'intervention': 'Writing center referral; grammar workshops; regular writing practice',
        'stakeholder_messages': {
            'admin': 'Writing deficiency ({score}/100) - writing support program recommended',
            'faculty': 'Weak writing skills ({score}/100) - encourage writing center visits',
            'counselor': 'Writing challenges ({score}/100) - connect with writing tutors and workshops'
        }
    },
    'overall_risk': {
        'template': 'Multiple performance indicators suggest risk (predicted score: {score:.1f}/100)',
        'severity': 'critical',
        'intervention': 'Comprehensive support plan; regular monitoring; multi-disciplinary intervention team',
        'stakeholder_messages': {
            'admin': 'Overall at-risk profile (score:{score:.1f}) - activate comprehensive support protocol',
            'faculty': 'General performance concerns (score:{score:.1f}) - close monitoring needed',
            'counselor': 'Multiple risk factors (score:{score:.1f}) - develop holistic intervention plan'
        }
    }
}

# Intervention priority mapping
INTERVENTION_PRIORITIES = {
    'critical': {
        'timeframe': 'Immediate (within 1 week)',
        'actions': [
            'Schedule emergency meeting with student',
            'Notify academic advisor and department head',
            'Activate intensive support protocols',
            'Create personalized intervention plan'
        ]
    },
    'high': {
        'timeframe': 'Urgent (within 2 weeks)',
        'actions': [
            'Schedule counseling session',
            'Assign academic mentor or tutor',
            'Enroll in support programs',
            'Monitor progress weekly'
        ]
    },
    'moderate': {
        'timeframe': 'Important (within 1 month)',
        'actions': [
            'Provide resources and guidance',
            'Recommend support services',
            'Monitor progress bi-weekly',
            'Follow up on resource utilization'
        ]
    }
}

# Success story templates (for low-risk students)
SUCCESS_TEMPLATES = {
    'performing_well': {
        'message': 'Student is performing well with strong indicators across all metrics',
        'recommendations': [
            'Continue current support and encouragement',
            'Consider advanced or enrichment opportunities',
            'Recognize and celebrate achievements',
            'Maintain regular check-ins'
        ]
    },
    'strong_foundation': {
        'message': 'Solid academic foundation with good study habits and support systems',
        'recommendations': [
            'Encourage leadership and peer mentoring roles',
            'Provide challenging supplementary materials',
            'Support extracurricular involvement',
            'Foster continued growth mindset'
        ]
    }
}


def get_explanation_for_stakeholder(reason_key: str, stakeholder_type: str, **kwargs) -> str:
    """
    Get stakeholder-specific explanation for a failure reason
    
    Args:
        reason_key: Key identifying the failure reason
        stakeholder_type: Type of stakeholder ('admin', 'faculty', 'counselor')
        **kwargs: Values to format into the template
        
    Returns:
        Formatted explanation string
    """
    template_data = FAILURE_REASON_TEMPLATES.get(reason_key, {})
    stakeholder_messages = template_data.get('stakeholder_messages', {})
    
    message_template = stakeholder_messages.get(
        stakeholder_type,
        template_data.get('template', 'Performance concern identified')
    )
    
    try:
        return message_template.format(**kwargs)
    except KeyError:
        return message_template


def get_intervention_plan(failure_reasons: list) -> dict:
    """
    Generate comprehensive intervention plan based on failure reasons
    
    Args:
        failure_reasons: List of failure reason keys
        
    Returns:
        Dictionary with intervention plan details
    """
    # Determine highest severity
    max_severity = 'moderate'
    interventions = []
    
    for reason in failure_reasons:
        template_data = FAILURE_REASON_TEMPLATES.get(reason, {})
        severity = template_data.get('severity', 'moderate')
        intervention = template_data.get('intervention', '')
        
        if intervention:
            interventions.append(intervention)
        
        # Update max severity
        if SEVERITY_LEVELS.get(severity, {}).get('level', 0) > SEVERITY_LEVELS.get(max_severity, {}).get('level', 0):
            max_severity = severity
    
    priority_info = INTERVENTION_PRIORITIES.get(max_severity, {})
    
    return {
        'severity': max_severity,
        'severity_label': SEVERITY_LEVELS.get(max_severity, {}).get('label', 'Moderate'),
        'timeframe': priority_info.get('timeframe', 'As soon as possible'),
        'priority_actions': priority_info.get('actions', []),
        'specific_interventions': interventions
    }


def format_explanation_for_report(risk_level: str, failure_reasons: list, 
                                  predicted_score: float, confidence: float) -> str:
    """
    Format a comprehensive explanation suitable for Excel reports
    
    Args:
        risk_level: Risk level (Low/Medium/High)
        failure_reasons: List of failure reason strings
        predicted_score: Predicted score
        confidence: Confidence score
        
    Returns:
        Formatted explanation string
    """
    if risk_level == 'Low':
        return f"Student performing well (predicted: {predicted_score:.1f}/100, confidence: {confidence*100:.0f}%). Continue current support."
    
    reasons_text = '; '.join(failure_reasons) if failure_reasons else 'General performance concerns'
    
    return (f"Risk Level: {risk_level} | Predicted Score: {predicted_score:.1f}/100 | "
           f"Confidence: {confidence*100:.0f}% | Key Issues: {reasons_text}")


if __name__ == '__main__':
    # Test the templates
    print("Testing Explanation Templates...")
    
    # Test stakeholder-specific messages
    print("\n1. Low Attendance - Different Stakeholders:")
    for stakeholder in ['admin', 'faculty', 'counselor']:
        msg = get_explanation_for_stakeholder('low_attendance', stakeholder, value=15)
        print(f"  {stakeholder.title()}: {msg}")
    
    # Test intervention plan
    print("\n2. Intervention Plan:")
    reasons = ['low_attendance', 'poor_internal', 'insufficient_study']
    plan = get_intervention_plan(reasons)
    print(f"  Severity: {plan['severity_label']}")
    print(f"  Timeframe: {plan['timeframe']}")
    print(f"  Actions: {len(plan['priority_actions'])} priority actions")
    
    print("\n✓ Explanation templates module ready")
