import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- EMAIL CONFIGURATION ---
# In a real production environment, use environment variables.
# For this demo, we can set default placeholders or ask the user.
EMAIL_SENDER = os.environ.get('EMAIL_USER', 'your-email@gmail.com')
EMAIL_PASSWORD = os.environ.get('EMAIL_PASS', 'your-app-password') 
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

def send_high_risk_alert(student_email, risk_details):
    """
    Sends a high-risk alert email to the student.
    
    Args:
        student_email (str): Recipient email address
        risk_details (dict): Dictionary containing risk info (score, level, reasons)
        
    Returns:
        bool: True if sent successfully, False otherwise
    """
    if not student_email:
        return False, "No email provided."
        
    if EMAIL_SENDER == 'your-email@gmail.com':
        return False, "Email credentials not configured in src/notification.py"

    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_SENDER
        msg['To'] = student_email
        msg['Subject'] = f"⚠️ CRITICAL: Academic Performance Alert - Risk Level: {risk_details.get('risk_level', 'High')}"

        body = f"""
        <html>
          <body style="font-family: Arial, sans-serif; color: #333;">
            <div style="background-color: #f8d7da; padding: 20px; border-radius: 5px; border: 1px solid #f5c6cb;">
                <h2 style="color: #721c24;">Academic Warning Alert</h2>
                <p>Dear Student,</p>
                <p>Our automated Student Performance Prediction System has analyzed your recent academic data and flagged a potential risk.</p>
                
                <div style="background-color: white; padding: 15px; margin: 15px 0; border-radius: 5px;">
                    <p><strong>Predicted Score:</strong> {risk_details.get('predicted_math_score', 0)}/100</p>
                    <p><strong>Risk Level:</strong> <span style="color: red; font-weight: bold;">{risk_details.get('risk_level')}</span></p>
                    <p><strong>Primary Concerns:</strong><br>
                    {', '.join(risk_details.get('failure_reasons', ['General poor performance indicators']))}
                    </p>
                </div>
                
                <h3>Recommended Actions:</h3>
                <ul>
                    <li>Schedule an appointment with your academic advisor immediately.</li>
                    <li>Review potential study plans focusing on your weak areas.</li>
                    <li>Check the system dashboard for personalized tips.</li>
                </ul>
                
                <p>This is an automated message. Please do not reply directly to this email.</p>
            </div>
          </body>
        </html>
        """
        
        msg.attach(MIMEText(body, 'html'))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        text = msg.as_string()
        server.sendmail(EMAIL_SENDER, student_email, text)
        server.quit()
        
        print(f"Alert email sent successfully to {student_email}")
        return True, "Email sent successfully"
        
    except Exception as e:
        print(f"Failed to send email: {str(e)}")
        return False, f"Failed to send email: {str(e)}"
