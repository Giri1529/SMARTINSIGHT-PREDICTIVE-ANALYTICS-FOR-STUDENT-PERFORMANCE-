import os
import sys
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK

def create_full_documentation():
    doc = Document()
    
    # --- Title Page ---
    for i in range(5): doc.add_paragraph("")
    
    title = doc.add_heading('PROJECT DOCUMENTATION', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    subtitle = doc.add_heading('Department-wise Student Performance Prediction System', 1)
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    for i in range(3): doc.add_paragraph("")
    
    submitted_by = doc.add_paragraph('Submitted by:')
    submitted_by.alignment = WD_ALIGN_PARAGRAPH.CENTER
    name = doc.add_paragraph('K Nikhil Kumar')
    name.alignment = WD_ALIGN_PARAGRAPH.CENTER
    name.runs[0].bold = True
    
    doc.add_page_break()

    # --- Content ---

    def add_section_header(text):
        h = doc.add_heading(text, level=1)
        h.runs[0].font.color.rgb = RGBColor(0, 51, 102)
        h.runs[0].font.size = Pt(16)
        h.alignment = WD_ALIGN_PARAGRAPH.LEFT

    def add_para(text):
        p = doc.add_paragraph(text)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        
    def add_bullet(text):
        doc.add_paragraph(text, style='List Bullet')

    # 1. Problem Statement
    add_section_header("1. Problem Statement")
    add_para("Educational institutions face significant challenges in identifying at-risk students before they fail. Traditional methods of performance monitoring are often reactive rather than proactive, relying on manual data analysis which is time-consuming and prone to human error. There is a lack of automated tools that can predict individual student performance based on historical data and provide actionable reasoning for these predictions to enable timely intervention.")
    doc.add_paragraph("")

    # 2. Abstract
    add_section_header("2. Abstract")
    add_para("The 'Department-wise Student Performance Prediction System' is an AI-powered early intervention platform designed to help educators identify students at risk of underperformance. The system features a dual-login interface for Students and Administrators. It leverages advanced Machine Learning models (Random Forest, XGBoost, CatBoost) to predict student scores and risk levels (High/Medium/Low). Key features include bulk Excel data processing for predicting entire departments in seconds, explainable AI to transparently show reasons for failure (e.g., low attendance, poor internal marks), and downloadable analytical reports. This solution aims to improve student success rates through evidence-based decision making.")
    doc.add_paragraph("")

    # 3. Existing System
    add_section_header("3. Existing System")
    add_para("Currently, most institutions rely on simplistic methods that lack depth:")
    add_bullet("Manual Excel Sheets: Faculty manually track marks and attendance, which is laborious.")
    add_bullet("Reactive Measures: Interventions often happen after exams are failed, which is too late.")
    add_bullet("Lack of Holistic Analysis: Data points like family support, health, and previous history are often not correlated with academic performance effectively.")
    add_bullet("No Predictive Capability: There is no system to forecast future performance based on current trends.")
    doc.add_paragraph("")

    # 4. Proposed System
    add_section_header("4. Proposed System")
    add_para("The proposed automated system introduces several key advancements:")
    add_bullet("Predictive Analytics: Uses ML algorithms to forecast scores and classify risk levels.")
    add_bullet("Automated Bulk Processing: Architects an ability to upload large Excel files and get instant predictions for hundreds of students.")
    add_bullet("Explainability: Provides specific reasons for 'High Risk' predictions (e.g., 'Reading score < 50').")
    add_bullet("Role-Based Access: Dedicated dashboards for Students (personal view) and Admins (institutional view).")
    add_bullet("Actionable Insights: Generates automated study plans, tips, and intervention strategies.")
    doc.add_paragraph("")

    # 5. Coding Progress
    add_section_header("5. Coding Progress")
    add_para("The project development has reached a stable production-ready state. Key components implemented include:")
    add_bullet("Frontend: Responsive HTML templates (Dashboard, Login, Predict, Results) and dynamic JavaScript for interactions.")
    add_bullet("Backend: Flask-based web server handling routing, HTTP requests, and robust session management.")
    add_bullet("Authentication: Secure login system with role-based protection (Student vs Admin).")
    add_bullet("Machine Learning Pipeline: Complete end-to-end pipeline from data preprocessing to real-time prediction using trained models (Random Forest, XGBoost).")
    add_bullet("Bulk Prediction Engine: Optimized logic to process large Excel datasets efficiently.")
    add_bullet("Reporting: Automated generation of multi-sheet Excel reports for department-wise analysis.")
    doc.add_paragraph("")

    # 6. Testing Details
    add_section_header("6. Testing Details")
    add_para("Testing has been conducted at multiple levels to ensure reliability:")
    add_bullet("Unit Testing: The prediction pipeline includes internal test functions to verify model loading and input transformation.")
    add_bullet("Integration Testing: Database operations (save/retrieve) have been tested alongside user authentication flows.")
    add_bullet("Manual Testing: Verified 'Bulk Upload' with various Excel formats, tested security redirects, and validated error handling logic.")
    add_bullet("Model Evaluation: Models were evaluated using R² Score and Recall validation strategies to ensure high accuracy in detecting at-risk students.")
    doc.add_paragraph("")

    # 7. Screenshots
    add_section_header("7. Screenshots")
    add_para("This section documents the user interface of the application.")
    
    doc.add_heading("7.1 Login Page", level=2)
    doc.add_paragraph("[Paste Screenshot of Login Page Here]", style='Intense Quote')
    doc.add_paragraph("The login interface allows users to select between Student and Admin portals.")
    doc.add_paragraph("")

    doc.add_heading("7.2 Dashboard", level=2)
    doc.add_paragraph("[Paste Screenshot of Dashboard Here]", style='Intense Quote')
    doc.add_paragraph("The dashboard provides an overview of performance metrics.")
    doc.add_paragraph("")

    doc.add_heading("7.3 Prediction Page", level=2)
    doc.add_paragraph("[Paste Screenshot of Prediction Page Here]", style='Intense Quote')
    doc.add_paragraph("Users enter their data to receive an instant performance prediction and risk assessment.")
    doc.add_paragraph("")
    
    doc.add_heading("7.4 Bulk Upload (Admin)", level=2)
    doc.add_paragraph("[Paste Screenshot of Bulk Upload Here]", style='Intense Quote')
    doc.add_paragraph("Admins can upload Excel files for batch processing.")
    doc.add_paragraph("")

    # 8. References
    add_section_header("8. References")
    add_bullet("Scikit-learn Documentation: For Random Forest and Regression models.")
    add_bullet("Flask Documentation: For backend web framework implementation.")
    add_bullet("XGBoost/CatBoost: For high-performance gradient boosting models.")
    add_bullet("Pandas/NumPy: For data manipulation and analysis.")
    add_bullet("Student Performance Dataset: Used for training the initial models.")
    doc.add_paragraph("")

    # 9. Conclusion
    add_section_header("9. Conclusion")
    add_para("The Department-wise Student Performance Prediction System successfully addresses the need for proactive academic intervention. By automating the identification of at-risk students and providing detailed, explainable insights, the system empowers educators to take timely action. The robust coding standards and comprehensive feature set make it a valuable tool for any educational institution.")
    doc.add_paragraph("")

    # 10. Future Scope
    add_section_header("10. Future Scope")
    add_para("Future enhancements planned for the system:")
    add_bullet("Mobile Application: Developing a React Native app for on-the-go access.")
    add_bullet("LMS Integration: API integration with systems like Canvas/Moodle to fetch live data automatically.")
    add_bullet("More Advanced Models: Experimenting with Deep Learning (LSTMs) for time-series performance tracking.")
    add_bullet("Parent Portal: A dedicated view for parents to track their ward's progress.")

    # Save
    import os
    user_path = r"c:\Users\k NIKHIL KUMAR\Downloads\Student_Performance_Prediction-main\Student_Performance_Prediction-main"
    file_name = "Project_Documentation.docx"
    full_path = os.path.join(user_path, file_name)
    
    try:
        doc.save(full_path)
        print(f"Document saved successfully to: {full_path}")
    except Exception as e:
        print(f"Failed to save to user dir, saving to current dir: {e}")
        doc.save(file_name)
        print(f"Document saved successfully to: {os.path.abspath(file_name)}")

if __name__ == "__main__":
    create_full_documentation()
