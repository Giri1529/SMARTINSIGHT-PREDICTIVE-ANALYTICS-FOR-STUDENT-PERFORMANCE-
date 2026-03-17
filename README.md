# Department-wise Student Performance Prediction System 📊

An AI-powered early intervention platform for educational institutions with dual login portals (Student & Admin), bulk Excel upload, department-wise analytics, and explainable predictions with failure reasons.

## 🎯 Project Overview

This comprehensive system helps educational institutions identify at-risk students early through machine learning predictions, providing:
- **Dual Login System**: Separate portals for students and administrators
- **Individual Predictions**: Students can check their performance risk
- **Bulk Excel Upload**: Admins can process 100+ students simultaneously
- **Department Analytics**: Compare performance across departments
- **Explainable AI**: Detailed failure reasons for each prediction
- **Downloadable Reports**: Excel reports with intervention recommendations

## ✨ Key Features

### For Students 🎓
- Personal performance predictions
- Risk level assessment (Low/Medium/High)
- Prediction history and analytics
- Personalized recommendations

### For Administrators 🏛️
- **Bulk Excel Upload**: Upload student data via Excel files
- **Department-wise Analytics**: Pass/fail statistics by department
- **Failure Reports**: Download Excel reports with at-risk students
- **Risk Monitoring**: Track high/medium risk students
- **Smart Data Processing**: Handles any case format in Excel data

## 🚀 Quick Start

### Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd Student_Performance_Prediction-main
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python app.py
   ```

4. **Access the application:**
   - Open browser: `http://localhost:5001`
   - Default admin: `admin` / `admin123`

## 📊 Usage

### Student Portal
1. Visit `http://localhost:5001`
2. Click **"Student Login"** or **"Create Account"**
3. Enter your details for prediction
4. View risk level and recommendations

### Admin Portal
1. Visit `http://localhost:5001`
2. Click **"Admin Login"**
3. Login with admin credentials
4. Navigate to **"Bulk Upload"**
5. Upload Excel file with student data
6. View department analytics
7. Download failure reports

## 📁 Excel File Format

### Required Columns
- **Student ID**: Unique identifier
- **Department**: Student's department (CS, EE, ME, etc.)
- **Gender**: Male/Female
- **Reading Score**: 0-100
- **Writing Score**: 0-100

### Optional Columns
Age, Study Time, Attendance, Previous Failures, Internal Marks, Health Status, Family Support, Academic Support, Test Prep Course, Race/Ethnicity, Parental Education, Lunch Type

**Note**: Missing columns are automatically filled with sensible defaults!

### Download Sample Template
Click "Download Sample Template" on the Bulk Upload page for the correct format.

## 🏗️ System Architecture

### Backend Components
- **Flask Application** (`app.py`): Main web server with dual login routes
- **Authentication** (`src/auth.py`): User management with Flask-Login
- **Excel Processor** (`src/excel_processor.py`): Smart file upload with case-insensitive data handling
- **Bulk Predictor** (`src/bulk_predictor.py`): Batch predictions with failure reason generation
- **Report Generator** (`src/report_generator.py`): Multi-sheet Excel report creation
- **Database** (`src/database.py`): SQLite for predictions and user data

### Machine Learning Models
- Random Forest
- XGBoost
- CatBoost
- Linear Regression
- Support Vector Regression
- Decision Trees

Models optimized using GridSearchCV with recall-focused evaluation.

## 🔐 Authentication

### Student Registration
- Username (min 3 characters)
- Password (min 6 characters)
- Automatic student role assignment

### Admin Registration
- Requires admin code: `ADMIN2024`
- Username and password validation
- Admin role with full access

## 📈 Features in Detail

### Bulk Prediction Engine
- Processes 100+ students in seconds
- Generates 9 types of failure reasons:
  - Low attendance
  - Poor internal marks
  - Previous failures
  - Insufficient study time
  - Health issues
  - No family support
  - No academic support
  - Low reading scores
  - Low writing scores

### Department Analytics
- Pass/fail counts per department
- Risk distribution (Low/Medium/High)
- Average predicted scores
- Comparative performance analysis

### Excel Reports (4 Sheets)
1. **Summary**: Overall statistics
2. **Student Predictions**: All students with scores and risks
3. **At-Risk Students**: High/Medium risk with interventions
4. **Department Analysis**: Department-wise breakdown

## 🎨 User Interface

### Improved Navigation
- **Role-aware menus**: Different navigation for students vs admins
- **Quick access cards**: One-click navigation to key features
- **Responsive design**: Works on all devices
- **Hover effects**: Interactive and engaging

### Pages
- **Home**: Role selection or quick access (if logged in)
- **Dashboard**: Statistics and recent predictions
- **Predict**: Individual prediction form
- **Bulk Upload**: Excel file upload (admin only)
- **At-Risk Students**: Monitor high-risk students (admin only)
- **Analytics**: Charts and insights
- **History**: Prediction history

## 🛡️ Security Features

- Password hashing with bcrypt
- Session management with Flask-Login
- Role-based access control
- File validation (type, size)
- Protected admin routes
- Secure file handling

## 📦 Dependencies

```
Flask==3.0.0
pandas==2.1.4
numpy==1.26.2
scikit-learn==1.3.2
xgboost==2.0.3
catboost==1.2.2
Flask-Login==0.6.3
openpyxl==3.1.2
werkzeug==3.0.1
```

## 🔧 Configuration

### Upload Settings
- Max file size: 10MB
- Allowed formats: .xlsx, .xls
- Upload folder: `uploads/`

### Database
- Type: SQLite
- Location: `artifacts/predictions.db`
- Tables: users, predictions, bulk_predictions, departments

## 📊 Model Performance

- **Evaluation Metric**: R² Score, Recall
- **Optimization**: GridSearchCV with cross-validation
- **Risk Thresholds**:
  - High Risk: Predicted score < 40
  - Medium Risk: 40 ≤ score < 50
  - Low Risk: score ≥ 50

## 🎯 Use Cases

1. **Early Intervention**: Identify struggling students before exams
2. **Resource Allocation**: Focus support on high-risk departments
3. **Performance Monitoring**: Track trends over time
4. **Evidence-Based Decisions**: Data-driven academic planning
5. **Institutional Reporting**: Generate reports for stakeholders

## 🚀 Deployment

### Local Development
```bash
python app.py
```
Access at `http://localhost:5001`

### Production Deployment
1. Set `debug=False` in config
2. Change `app.secret_key`
3. Use production WSGI server (Gunicorn)
4. Configure HTTPS/SSL
5. Set up database backups
6. Change default admin password

## 📝 Project Structure

```
Student_Performance_Prediction-main/
├── app.py                      # Main Flask application
├── src/
│   ├── auth.py                 # Authentication module
│   ├── excel_processor.py      # Excel file handling
│   ├── bulk_predictor.py       # Batch predictions
│   ├── report_generator.py     # Excel report creation
│   ├── database.py             # Database operations
│   ├── config.py               # Configuration
│   ├── components/             # ML pipeline components
│   └── pipeline/               # Prediction pipeline
├── templates/                  # HTML templates
├── static/                     # CSS, JS, images
├── artifacts/                  # Models and database
├── uploads/                    # Uploaded Excel files
└── requirements.txt            # Python dependencies
```

## 👥 Contributors

- **K Nikhil Kumar** - Full Stack Development & ML Implementation
- Email: kunuturunikhil313@gmail.com

## 📄 License

This project is developed for educational purposes.

## 🙏 Acknowledgments

- Original ML pipeline concept
- Flask framework
- scikit-learn and XGBoost communities
- Educational institutions for use case insights

---

**Version**: 1.0.0  
**Last Updated**: December 2024  
**Status**: Production Ready ✅
