import os
import sys

# Try to import python-docx, if not available, print error
try:
    from docx import Document
    from docx.shared import Pt, Inches, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
except ImportError:
    print("Error: 'python-docx' library is not installed. Please install it using: pip install python-docx")
    sys.exit(1)

def create_document():
    doc = Document()

    # Title
    title = doc.add_heading('Project Progress Report', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    subtitle = doc.add_paragraph('Department-wise Student Performance Prediction System')
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.runs[0].bold = True
    subtitle.runs[0].font.size = Pt(14)

    doc.add_paragraph('\n')

    # Helper function for sections
    def add_section(heading, content, bullet_points=None):
        h = doc.add_heading(heading, level=1)
        h.runs[0].font.color.rgb = RGBColor(0, 51, 102)  # Dark Blue
        
        if content:
            p = doc.add_paragraph(content)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        
        if bullet_points:
            for point in bullet_points:
                doc.add_paragraph(point, style='List Bullet')
        
        doc.add_paragraph('') # Spacing

    # 1. Problem Statement
    add_section("1. Problem Statement", 
    "Educational institutions face significant challenges in identifying at-risk students before they fail. Traditional methods of performance monitoring are often reactive rather than proactive, relying on manual data analysis which is time-consuming and prone to human error. There is a lack of automated tools that can predict individual student performance based on historical data and provide actionable reasoning for these predictions to enable timely intervention.")

    # 2. Abstract
    add_section("2. Abstract",
    "The 'Department-wise Student Performance Prediction System' is an AI-powered early intervention platform designed to help educators identify students at risk of underperformance. The system features a dual-login interface for Students and Administrators. It leverages advanced Machine Learning models (Random Forest, XGBoost, CatBoost) to predict student scores and risk levels (High/Medium/Low). Key features include bulk Excel data processing for predicting entire departments in seconds, explainable AI to transparently show reasons for failure (e.g., low attendance, poor internal marks), and downloadable analytical reports. This solution aims to improve student success rates through evidence-based decision making.")

    # 3. Existing System
    add_section("3. Existing System",
    "Currently, most institutions rely on simplistic methods that lack depth:",
    [
        "Manual Excel Sheets: Faculty manually track marks and attendance, which is laborious.",
        "Reactive Measures: Interventions often happen after exams are failed, which is too late.",
        "Lack of Holistic Analysis: Data points like family support, health, and previous history are often not correlated with academic performance effectively.",
        "No Predictive Capability: There is no system to forecast future performance based on current trends."
    ])

    # 4. Proposed System
    add_section("4. Proposed System",
    "The proposed automated system introduces several key advancements:",
    [
        "Predictive Analytics: Uses ML algorithms to forecast scores and classify risk levels.",
        "Automated Bulk Processing: Architects an ability to upload large Excel files and get instant predictions for hundreds of students.",
        "Explainability: Provides specific reasons for 'High Risk' predictions (e.g., 'Reading score < 50').",
        "Role-Based Access: Dedicated dashboards for Students (personal view) and Admins (institutional view).",
        "Actionable Insights: Generates automated study plans, tips, and intervention strategies."
    ])

    # 5. Coding Progress
    add_section("5. Coding Progress",
    "The project development has reached a stable production-ready state. Key components implemented include:",
    [
        "Frontend: Responsive HTML templates (Dashboard, Login, Predict, Results) and dynamic JavaScript for interactions.",
        "Backend: Flask-based web server handling routing, HTTP requests, and robust session management.",
        "Authentication: Secure login system with role-based protection (Student vs Admin).",
        "Machine Learning Pipeline: Complete end-to-end pipeline from data preprocessing to real-time prediction using trained models (Random Forest, XGBoost).",
        "Bulk Prediction Engine: Optimized logic to process large Excel datasets efficiently.",
        "Reporting: Automated generation of multi-sheet Excel reports for department-wise analysis."
    ])

    # 6. Testing Details
    add_section("6. Testing Details",
    "Testing has been conducted at multiple levels to ensure reliability:",
    [
        "Unit Testing: The prediction pipeline includes internal test functions to verify model loading and input transformation.",
        "Integration Testing: Database operations (save/retrieve) have been tested alongside user authentication flows.",
        "Manual Testing: Verified 'Bulk Upload' with various Excel formats, tested security redirects, and validated error handling logic.",
        "Model Evaluation: Models were evaluated using R² Score and Recall validation strategies to ensure high accuracy."
    ])

    # 7. Screenshots
    doc.add_heading("7. Screenshots", level=1)
    doc.add_paragraph("[Please insert screenshots of the application here, such as Login Page, Dashboard, and Prediction Results]", style='Intense Quote')
    doc.add_paragraph("")

    # 8. References
    add_section("8. References",
    None,
    [
        "Scikit-learn Documentation: For Random Forest and Regression models.",
        "Flask Documentation: For backend web framework implementation.",
        "XGBoost/CatBoost: For high-performance gradient boosting models.",
        "Pandas/NumPy: For data manipulation and analysis.",
        "Student Performance Dataset: Used for training the initial models."
    ])

    # 9. Conclusion
    add_section("9. Conclusion",
    "The Department-wise Student Performance Prediction System successfully addresses the need for proactive academic intervention. By automating the identification of at-risk students and providing detailed, explainable insights, the system empowers educators to take timely action. The robust coding standards and comprehensive feature set make it a valuable tool for any educational institution.")

    # 10. Future Scope
    add_section("10. Future Scope",
    "Future enhancements planned for the system:",
    [
        "Mobile Application: Developing a React Native app for on-the-go access.",
        "LMS Integration: API integration with systems like Canvas/Moodle to fetch live data automatically.",
        "More Advanced Models: Experimenting with Deep Learning (LSTMs) for time-series performance tracking.",
        "Parent Portal: A dedicated view for parents to track their ward's progress."
    ])

    # Save
    import os
    # Save to the specific user path if possible, or current dir
    user_path = r"c:\Users\k NIKHIL KUMAR\Downloads\Student_Performance_Prediction-main\Student_Performance_Prediction-main"
    file_name = "Department_Wise_Student_Performance_Report.docx"
    full_path = os.path.join(user_path, file_name)
    
    try:
        doc.save(full_path)
        print(f"Document saved successfully to: {full_path}")
    except Exception as e:
        print(f"Failed to save to user dir, saving to current dir: {e}")
        doc.save(file_name)
        print(f"Document saved successfully to: {os.path.abspath(file_name)}")

if __name__ == "__main__":
    create_document()
