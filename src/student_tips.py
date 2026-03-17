"""
Student-Facing Tips and Study Plans Module
Provides personalized, actionable guidance for students based on their performance predictions
"""

# Student-facing tips and actionable strategies
STUDENT_TIPS = {
    'low_attendance': {
        'tips': [
            "📅 Set daily attendance reminders on your phone",
            "🚌 Plan your commute the night before to avoid delays",
            "👥 Find an accountability partner who attends regularly",
            "💪 Aim for 95%+ attendance - missing even 1 day per week adds up!",
            "🏥 If health issues are causing absences, visit student health services"
        ],
        'quick_wins': [
            "Week 1: Don't miss a single day - build the habit",
            "Week 2: Arrive 10 minutes early to settle in",
            "Week 3: Track your attendance streak - celebrate milestones!"
        ]
    },
    'poor_internal': {
        'tips': [
            "📚 Review class notes within 24 hours of each lecture",
            "✍️ Practice past exam questions - focus on weak topics",
            "👨‍🏫 Attend office hours - ask specific questions",
            "📝 Create summary sheets for each chapter",
            "🎯 Study in 25-minute focused blocks (Pomodoro technique)"
        ],
        'quick_wins': [
            "This week: Identify your 3 weakest topics",
            "Next week: Master 1 weak topic completely",
            "Week 3: Take a practice test and track improvement"
        ]
    },
    'low_reading': {
        'tips': [
            "📖 Read for 20 minutes daily - start with topics you enjoy",
            "🔤 Use a vocabulary app to learn 5 new words daily",
            "👁️ Practice active reading: highlight, annotate, summarize",
            "🎧 Try audiobooks to improve comprehension",
            "📰 Read news articles and summarize main points"
        ],
        'quick_wins': [
            "Day 1-7: Read 1 short article daily, write 3-sentence summary",
            "Day 8-14: Increase to 2 articles, focus on unfamiliar topics",
            "Day 15-21: Take a reading comprehension practice test"
        ],
        'resources': [
            "Khan Academy - Reading comprehension",
            "ReadTheory.org - Free adaptive reading practice",
            "Your school library - Ask for reading level recommendations"
        ]
    },
    'low_writing': {
        'tips': [
            "✍️ Write something every day - even just 100 words",
            "📝 Use Grammarly or similar tools to catch errors",
            "👥 Join a writing group or find a study buddy for peer review",
            "📖 Read good writing to learn structure and style",
            "🎯 Practice different formats: essays, summaries, arguments"
        ],
        'quick_wins': [
            "Week 1: Write 1 paragraph daily on any topic",
            "Week 2: Write a 5-paragraph essay, get it reviewed",
            "Week 3: Rewrite the essay incorporating feedback"
        ],
        'resources': [
            "Purdue OWL - Writing resources and guides",
            "Hemingway Editor - Improve clarity and readability",
            "Your school's writing center - Free tutoring"
        ]
    },
    'insufficient_study': {
        'tips': [
            "⏰ Block out study time in your calendar like appointments",
            "📱 Use app blockers during study time (Forest, Freedom)",
            "🎯 Start with just 30 min/day and gradually increase",
            "📚 Study in a dedicated space - library, quiet room",
            "✅ Use a study planner to track what you accomplish"
        ],
        'quick_wins': [
            "This week: Study 30 minutes daily at the same time",
            "Next week: Increase to 45 minutes, add weekend sessions",
            "Week 3: Aim for 1 hour daily - track your progress!"
        ]
    },
    'no_test_prep': {
        'tips': [
            "📋 Enroll in test prep course ASAP - ask your counselor",
            "📱 Use free apps: Khan Academy, Quizlet, Coursera",
            "📝 Take practice tests weekly to identify weak areas",
            "👥 Form a study group with classmates",
            "🎯 Focus on test-taking strategies, not just content"
        ],
        'quick_wins': [
            "Today: Sign up for a test prep course or app",
            "This week: Take 1 practice test to establish baseline",
            "Next 2 weeks: Study weak areas, retake practice test"
        ]
    },
    'health_issues': {
        'tips': [
            "🏥 Visit student health services for support",
            "😴 Prioritize sleep - aim for 7-8 hours nightly",
            "🥗 Eat regular, nutritious meals",
            "🧘 Practice stress management: meditation, exercise, hobbies",
            "💬 Talk to counselor about academic accommodations if needed"
        ],
        'quick_wins': [
            "This week: Schedule health checkup if needed",
            "Daily: Get 7+ hours sleep, eat 3 meals",
            "Weekly: Exercise 3x, practice relaxation techniques"
        ]
    },
    'no_family_support': {
        'tips': [
            "👥 Build your support network: teachers, counselors, friends",
            "🎓 Join study groups and academic clubs",
            "💬 Talk to your counselor about mentorship programs",
            "📚 Use school resources - tutoring, library, computer lab",
            "💪 Remember: Your success is YOUR achievement!"
        ],
        'quick_wins': [
            "This week: Identify 2-3 supportive people at school",
            "Next week: Join 1 study group or academic club",
            "Ongoing: Check in with mentor/counselor weekly"
        ]
    },
    'no_academic_support': {
        'tips': [
            "📚 Visit the tutoring center - most schools offer free help",
            "👨‍🏫 Attend teacher office hours with specific questions",
            "👥 Form study groups with high-performing classmates",
            "💻 Use online resources: Khan Academy, YouTube tutorials",
            "📧 Email teachers when you're stuck - they want to help!"
        ],
        'quick_wins': [
            "Today: Find out tutoring center hours and location",
            "This week: Attend 1 tutoring session or office hours",
            "Ongoing: Schedule regular help sessions weekly"
        ]
    }
}


# Motivational messages for different scenarios
MOTIVATIONAL_MESSAGES = {
    'high_risk_encouragement': [
        "💪 You can turn this around! Many successful students started exactly where you are.",
        "🎯 Focus on one improvement at a time - small wins build momentum.",
        "🌟 Your current situation doesn't define your potential - take action today!",
        "📈 Every expert was once a beginner. Start your improvement journey now.",
        "🔥 The fact that you're checking this shows you care - that's the first step!"
    ],
    'medium_risk_encouragement': [
        "📊 You're on the borderline - a little extra effort can make a big difference!",
        "🎯 You have the foundation - now build on it with focused practice.",
        "💡 Small, consistent improvements will push you into the success zone.",
        "🌱 You're growing! Keep the momentum going with daily practice.",
        "⚡ You're closer to success than you think - don't give up now!"
    ],
    'low_risk_celebration': [
        "🌟 Excellent work! You're on track for success - keep it up!",
        "🏆 Your hard work is paying off - maintain this momentum!",
        "🎓 You're performing well - consider helping peers who are struggling.",
        "🚀 Great job! Challenge yourself with advanced materials.",
        "💯 You're doing amazing! Your dedication shows in your results."
    ]
}


def generate_study_plan(student_data: dict, predicted_score: float, risk_level: str) -> dict:
    """
    Generate a personalized weekly study plan based on student's specific needs
    
    Args:
        student_data: Dictionary with student information
        predicted_score: Predicted math score
        risk_level: Risk level (Low/Medium/High)
        
    Returns:
        Dictionary with weekly study plan and milestones
    """
    reading_score = student_data.get('reading_score', 0)
    writing_score = student_data.get('writting_score', 0)
    
    plan = {
        'duration': '4 weeks',
        'weekly_hours': 0,
        'focus_areas': [],
        'weekly_schedule': {},
        'milestones': []
    }
    
    # Determine study time based on risk level
    if risk_level == 'High':
        plan['weekly_hours'] = 10
        plan['intensity'] = 'Intensive'
    elif risk_level == 'Medium':
        plan['weekly_hours'] = 7
        plan['intensity'] = 'Moderate'
    else:
        plan['weekly_hours'] = 5
        plan['intensity'] = 'Maintenance'
    
    # Identify focus areas
    if reading_score < 50:
        plan['focus_areas'].append('Reading Comprehension (HIGH PRIORITY)')
    if writing_score < 50:
        plan['focus_areas'].append('Writing Skills (HIGH PRIORITY)')
    if predicted_score < 50:
        plan['focus_areas'].append('Math Fundamentals (HIGH PRIORITY)')
    
    # Build weekly schedule
    if risk_level == 'High':
        plan['weekly_schedule'] = {
            'Week 1': {
                'focus': 'Assessment & Foundation Building',
                'tasks': [
                    'Take diagnostic tests in weak subjects',
                    'Identify top 5 topics needing improvement',
                    'Set up study space and schedule',
                    'Meet with tutor or teacher for guidance',
                    f'Study {plan["weekly_hours"]} hours: 2 hours reading, 2 hours writing, 3 hours math, 3 hours review'
                ]
            },
            'Week 2': {
                'focus': 'Intensive Practice on Weakest Areas',
                'tasks': [
                    'Master 2-3 weak topics completely',
                    'Complete 50+ practice problems',
                    'Attend all tutoring sessions',
                    'Daily reading (30 min) and writing (30 min)',
                    'Take mid-point practice test'
                ]
            },
            'Week 3': {
                'focus': 'Skill Application & Test Strategies',
                'tasks': [
                    'Practice mixed problem sets',
                    'Learn test-taking strategies',
                    'Complete 2 full practice tests',
                    'Review mistakes thoroughly',
                    'Join study group for peer learning'
                ]
            },
            'Week 4': {
                'focus': 'Consolidation & Confidence Building',
                'tasks': [
                    'Review all improved areas',
                    'Take final practice test',
                    'Focus on speed and accuracy',
                    'Prepare mentally for success',
                    'Celebrate your progress!'
                ]
            }
        }
        plan['milestones'] = [
            '✅ Week 1: Complete diagnostic assessment',
            '✅ Week 2: Show 15% improvement in weak areas',
            '✅ Week 3: Score 50+ on practice test',
            '✅ Week 4: Achieve target score and confidence'
        ]
    
    elif risk_level == 'Medium':
        plan['weekly_schedule'] = {
            'Week 1-2': {
                'focus': 'Strengthen Weak Areas',
                'tasks': [
                    'Identify 3-4 topics needing work',
                    'Complete practice exercises daily',
                    'Attend office hours or tutoring',
                    f'Study {plan["weekly_hours"]} hours/week consistently'
                ]
            },
            'Week 3-4': {
                'focus': 'Practice & Refinement',
                'tasks': [
                    'Take practice tests weekly',
                    'Review and learn from mistakes',
                    'Build test-taking confidence',
                    'Maintain consistent study routine'
                ]
            }
        }
        plan['milestones'] = [
            '✅ Week 2: 10% improvement in weak subjects',
            '✅ Week 4: Consistent scores above 60'
        ]
    
    else:  # Low risk
        plan['weekly_schedule'] = {
            'Ongoing': {
                'focus': 'Maintain Excellence & Challenge Yourself',
                'tasks': [
                    'Continue current study habits',
                    'Explore advanced topics',
                    'Help peers who are struggling',
                    'Prepare for advanced courses',
                    f'Study {plan["weekly_hours"]} hours/week for enrichment'
                ]
            }
        }
        plan['milestones'] = [
            '✅ Maintain current performance level',
            '✅ Explore 2-3 advanced topics',
            '✅ Mentor 1-2 struggling peers'
        ]
    
    return plan


def get_student_tips(failure_reasons: list, risk_level: str, student_data: dict = None) -> dict:
    """
    Get personalized tips for students based on their failure reasons
    
    Args:
        failure_reasons: List of failure reason keys
        risk_level: Student's risk level
        student_data: Optional student data for more personalized tips
        
    Returns:
        Dictionary with tips, quick wins, resources, and motivation
    """
    all_tips = []
    all_quick_wins = []
    all_resources = []
    
    # Map failure reasons to tip keys
    reason_mapping = {
        'low_attendance': 'low_attendance',
        'poor_internal': 'poor_internal',
        'low_reading': 'low_reading',
        'low_writing': 'low_writing',
        'insufficient_study': 'insufficient_study',
        'no_test_prep': 'no_test_prep',
        'health_issues': 'health_issues',
        'no_family_support': 'no_family_support',
        'no_academic_support': 'no_academic_support'
    }
    
    # Collect tips from all failure reasons
    for reason in failure_reasons:
        # Extract key from reason string if it's a formatted message
        tip_key = None
        for key in reason_mapping:
            if key in reason.lower():
                tip_key = reason_mapping[key]
                break
        
        if tip_key:
            reason_tips = STUDENT_TIPS.get(tip_key, {})
            if reason_tips:
                all_tips.extend(reason_tips.get('tips', []))
                all_quick_wins.extend(reason_tips.get('quick_wins', []))
                all_resources.extend(reason_tips.get('resources', []))
    
    # Add tips based on student data if available
    if student_data:
        reading_score = student_data.get('reading_score', 100)
        writing_score = student_data.get('writting_score', 100)
        test_prep = student_data.get('test_preparation_course', 'completed')
        
        if reading_score < 50 and 'low_reading' not in [r for r in failure_reasons]:
            reading_tips = STUDENT_TIPS.get('low_reading', {})
            all_tips.extend(reading_tips.get('tips', [])[:3])
            all_quick_wins.extend(reading_tips.get('quick_wins', [])[:2])
            all_resources.extend(reading_tips.get('resources', []))
        
        if writing_score < 50 and 'low_writing' not in [r for r in failure_reasons]:
            writing_tips = STUDENT_TIPS.get('low_writing', {})
            all_tips.extend(writing_tips.get('tips', [])[:3])
            all_quick_wins.extend(writing_tips.get('quick_wins', [])[:2])
            all_resources.extend(writing_tips.get('resources', []))
        
        if test_prep == 'none':
            test_prep_tips = STUDENT_TIPS.get('no_test_prep', {})
            all_tips.extend(test_prep_tips.get('tips', [])[:2])
            all_quick_wins.extend(test_prep_tips.get('quick_wins', [])[:1])
    
    # Add general tips if no specific ones
    if not all_tips:
        all_tips = [
            "📚 Create a consistent study schedule",
            "👥 Form or join a study group",
            "🎯 Set specific, achievable goals",
            "💬 Communicate with teachers when you need help",
            "📝 Review notes regularly, not just before exams",
            "⏰ Break study sessions into focused 25-minute blocks"
        ]
        all_quick_wins = [
            "This week: Set up a dedicated study space",
            "Next week: Join or form a study group",
            "Ongoing: Track your progress weekly"
        ]
    
    # Get motivational message
    if risk_level == 'High':
        motivation = MOTIVATIONAL_MESSAGES['high_risk_encouragement']
    elif risk_level == 'Medium':
        motivation = MOTIVATIONAL_MESSAGES['medium_risk_encouragement']
    else:
        motivation = MOTIVATIONAL_MESSAGES['low_risk_celebration']
    
    return {
        'tips': all_tips[:8],  # Limit to top 8 tips
        'quick_wins': all_quick_wins[:6],  # Top 6 quick wins
        'resources': list(set(all_resources)),  # Unique resources
        'motivation': motivation[0] if motivation else "You can do this! 💪",
        'all_motivations': motivation
    }


if __name__ == '__main__':
    # Test the module
    print("Testing Student Tips Module...")
    
    # Test high-risk student
    print("\n1. High Risk Student:")
    test_data = {
        'reading_score': 35,
        'writting_score': 40,
        'test_preparation_course': 'none'
    }
    tips = get_student_tips(['low_reading', 'low_writing'], 'High', test_data)
    print(f"   Tips: {len(tips['tips'])} tips")
    print(f"   Quick Wins: {len(tips['quick_wins'])} quick wins")
    print(f"   Motivation: {tips['motivation']}")
    
    # Test study plan
    print("\n2. Study Plan Generation:")
    plan = generate_study_plan(test_data, 38.5, 'High')
    print(f"   Duration: {plan['duration']}")
    print(f"   Weekly Hours: {plan['weekly_hours']}")
    print(f"   Focus Areas: {len(plan['focus_areas'])}")
    print(f"   Milestones: {len(plan['milestones'])}")
    
    print("\n✓ Student tips module ready")
