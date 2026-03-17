from flask import Flask, request, render_template, jsonify, redirect, url_for, flash, send_file, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
import numpy as np
import pandas as pd
import os
import uuid
from functools import wraps
from werkzeug.utils import secure_filename
from src.pipeline.predict_pipeline import CustomData, PredictPipeline
from src.database import db
from src.config import FLASK_CONFIG, ITEMS_PER_PAGE, RISK_COLORS, UPLOAD_FOLDER, ALLOWED_EXTENSIONS
from src.auth import verify_user, get_user_by_id, setup_default_admin
from src.excel_processor import process_excel_file, allowed_file, validate_file_size, save_uploaded_file, save_sample_template
from src.bulk_predictor import BulkPredictor
from src.report_generator import ReportGenerator
from src.audit_logger import log_action, AuditActions
from datetime import datetime, timedelta

application = Flask(__name__)
app = application
app.secret_key = 'your-secret-key-change-in-production'  # Change this in production!

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return get_user_by_id(int(user_id))

# Initialize prediction pipeline
try:
    prediction_pipeline = PredictPipeline()
    print("[OK] Prediction pipeline initialized successfully")
except Exception as e:
    print(f"Warning: Could not initialize prediction pipeline: {str(e)}")
    prediction_pipeline = None


# Admin-only decorator
def admin_required(f):
    """Decorator to restrict access to admin users only"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in to access this page', 'warning')
            return redirect(url_for('admin_login'))
        if current_user.role != 'admin':
            flash('Access denied. Admin privileges required.', 'danger')
            # Log unauthorized access attempt
            log_action(
                user_id=current_user.id,
                username=current_user.username,
                user_role=current_user.role,
                action_type='unauthorized_access',
                action_description=f'Attempted to access admin-only route: {request.path}',
                ip_address=request.remote_addr,
                status='failure'
            )
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function


# Authentication routes
@app.route('/student-login', methods=['GET', 'POST'])
def student_login():
    """Student login page"""
    if current_user.is_authenticated:
        if current_user.role == 'student':
            return redirect(url_for('predict_datapoint'))
        else:
            return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = verify_user(username, password)
        if user and user.role == 'student':
            login_user(user)
            flash('Welcome back!', 'success')
            return redirect(url_for('predict_datapoint'))
        else:
            flash('Invalid credentials or not a student account', 'danger')
    
    return render_template('student_login.html')


@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page"""
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('dashboard'))
        else:
            return redirect(url_for('predict_datapoint'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = verify_user(username, password)
        if user and user.role == 'admin':
            login_user(user)
            flash('Admin login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials or not an admin account', 'danger')
    
    return render_template('admin_login.html')


@app.route('/student-register', methods=['GET', 'POST'])
def student_register():
    """Student registration page"""
    if current_user.is_authenticated:
        return redirect(url_for('predict_datapoint'))
    
    if request.method == 'POST':
        from src.auth import register_user
        
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return render_template('student_register.html')
        
        success, message = register_user(username, password, 'student')
        if success:
            flash(message, 'success')
            return redirect(url_for('student_login'))
        else:
            flash(message, 'danger')
    
    return render_template('student_register.html')


@app.route('/admin-register', methods=['GET', 'POST'])
def admin_register():
    """Admin registration page"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        from src.auth import register_user
        
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        admin_code = request.form.get('admin_code')
        
        # Simple admin code verification (change in production!)
        if admin_code != 'ADMIN2024':
            flash('Invalid admin registration code', 'danger')
            return render_template('admin_register.html')
        
        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return render_template('admin_register.html')
        
        success, message = register_user(username, password, 'admin')
        if success:
            flash(message, 'success')
            return redirect(url_for('admin_login'))
        else:
            flash(message, 'danger')
    
    return render_template('admin_register.html')


@app.route('/logout')
@login_required
def logout():
    """Logout user"""
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))


@app.route('/')
def index():
    """Landing page - always shows home page with information"""
    return render_template('index.html')


@app.route('/dashboard')
def dashboard():
    """Main dashboard with statistics and visualizations"""
    try:
        # Get statistics
        stats = db.get_statistics()
        
        # Get recent predictions
        recent_predictions = db.get_predictions(limit=10)
        
        # Get model metadata
        model_metadata = db.get_latest_model_metadata()
        
        return render_template('dashboard.html',
                             stats=stats,
                             recent_predictions=recent_predictions,
                             model_metadata=model_metadata,
                             risk_colors=RISK_COLORS)
    except Exception as e:
        print(f"Error in dashboard: {str(e)}")
        return render_template('dashboard.html',
                             stats={'total_predictions': 0, 'risk_distribution': {}},
                             recent_predictions=[],
                             model_metadata=None,
                             risk_colors=RISK_COLORS)


@app.route('/predict', methods=['GET', 'POST'])
def predict_datapoint():
    """Prediction page with form"""
    if request.method == 'GET':
        return render_template('predict.html')
    else:
        try:
            # Extract form data
            data = CustomData(
                gender=request.form.get('gender'),
                race_ethnicity=request.form.get('ethnicity'),
                parental_level_of_education=request.form.get('parental_level_of_education'),
                lunch=request.form.get('lunch'),
                test_preparation_course=request.form.get('test_preparation_course'),
                reading_score=float(request.form.get('reading_score', 0)),
                writting_score=float(request.form.get('writting_score', 0))
            )
            
            # Get DataFrame
            pred_df = data.get_data_as_data_frame()
            
            # Make prediction
            if prediction_pipeline is None:
                return render_template('predict.html',
                                     error="Prediction system not available")
            
            # Determine user ID for saving
            user_id = current_user.id if current_user.is_authenticated else None
            
            result = prediction_pipeline.predict(pred_df, save_to_db=True, user_id=user_id)
            
            # --- EMAIL ALERT INTEGRATION ---
            student_email = request.form.get('student_email')
            if student_email and result.get('risk_level') == 'High':
                try:
                    from src.notification import send_high_risk_alert
                    email_sent, message = send_high_risk_alert(student_email, result)
                    if email_sent:
                        flash(f"⚠️ High Risk Alert sent to {student_email}", "warning")
                    else:
                        flash(f"⚠️ Email Alert Failed: {message}", "danger")
                except Exception as e:
                    print(f"Email notification error: {e}")
                    flash(f"⚠️ Email Notification System Error: {str(e)}", "danger")
            # -------------------------------

            # Render result
            return render_template('predict.html',
                                 result=result,
                                 input_data=data,
                                 risk_colors=RISK_COLORS)
            
        except Exception as e:
            print(f"Error in prediction: {str(e)}")
            return render_template('predict.html',
                                 error=f"Error making prediction: {str(e)}")


@app.route('/history')
def history():
    """View prediction history"""
    try:
        # Get pagination parameters
        page = request.args.get('page', 1, type=int)
        risk_filter = request.args.get('risk_level', None)
        
        # Calculate offset
        offset = (page - 1) * ITEMS_PER_PAGE
        
        # Get predictions (filtered by user if student)
        user_filter = None
        if current_user.is_authenticated and current_user.role == 'student':
            user_filter = current_user.id
            
        predictions = db.get_predictions(
            limit=ITEMS_PER_PAGE,
            offset=offset,
            risk_level=risk_filter,
            user_id=user_filter
        )
        
        # Get total count for pagination
        stats = db.get_statistics()
        total_predictions = stats['total_predictions']
        total_pages = (total_predictions + ITEMS_PER_PAGE - 1) // ITEMS_PER_PAGE
        
        return render_template('history.html',
                             predictions=predictions,
                             page=page,
                             total_pages=total_pages,
                             risk_filter=risk_filter,
                             risk_colors=RISK_COLORS)
    except Exception as e:
        print(f"Error in history: {str(e)}")
        return render_template('history.html',
                             predictions=[],
                             page=1,
                             total_pages=1,
                             risk_filter=None,
                             risk_colors=RISK_COLORS)


@app.route('/analytics')
def analytics():
    """Analytics and insights page"""
    try:
        # Get overall statistics
        stats = db.get_statistics()
        
        # Get all predictions for analysis
        all_predictions = db.get_predictions(limit=1000)
        
        # Calculate additional analytics
        analytics_data = {
            'stats': stats,
            'total_predictions': len(all_predictions),
            'predictions': all_predictions
        }
        
        return render_template('analytics.html',
                             analytics=analytics_data,
                             risk_colors=RISK_COLORS)
    except Exception as e:
        print(f"Error in analytics: {str(e)}")
        return render_template('analytics.html',
                             analytics={'stats': {}, 'total_predictions': 0, 'predictions': []},
                             risk_colors=RISK_COLORS)


@app.route('/prediction/<int:prediction_id>')
def prediction_detail(prediction_id):
    """View detailed prediction information"""
    try:
        prediction = db.get_prediction_by_id(prediction_id)
        
        if prediction is None:
            return "Prediction not found", 404
        
        return render_template('prediction_detail.html',
                             prediction=prediction,
                             risk_colors=RISK_COLORS)
    except Exception as e:
        print(f"Error getting prediction detail: {str(e)}")
        return f"Error: {str(e)}", 500


# API Endpoints
@app.route('/api/predict', methods=['POST'])
def api_predict():
    """API endpoint for predictions"""
    try:
        data = request.get_json()
        
        # Create CustomData object
        custom_data = CustomData(
            gender=data.get('gender'),
            race_ethnicity=data.get('race_ethnicity'),
            parental_level_of_education=data.get('parental_level_of_education'),
            lunch=data.get('lunch'),
            test_preparation_course=data.get('test_preparation_course'),
            reading_score=float(data.get('reading_score', 0)),
            writting_score=float(data.get('writting_score', 0))
        )
        
        # Get DataFrame
        pred_df = custom_data.get_data_as_data_frame()
        
        # Make prediction
        if prediction_pipeline is None:
            return jsonify({'error': 'Prediction system not available'}), 500
        
        result = prediction_pipeline.predict(pred_df, save_to_db=True)
        
        return jsonify({
            'success': True,
            'prediction': result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/api/statistics')
def api_statistics():
    """API endpoint for statistics"""
    try:
        stats = db.get_statistics()
        return jsonify({
            'success': True,
            'statistics': stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/predictions')
def api_predictions():
    """API endpoint for prediction history"""
    try:
        limit = request.args.get('limit', 100, type=int)
        offset = request.args.get('offset', 0, type=int)
        risk_level = request.args.get('risk_level', None)
        
        predictions = db.get_predictions(
            limit=limit,
            offset=offset,
            risk_level=risk_level
        )
        
        return jsonify({
            'success': True,
            'predictions': predictions,
            'count': len(predictions)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# Legacy route for compatibility
@app.route('/predictdata', methods=['GET', 'POST'])
def predict_datapoint_legacy():
    """Legacy prediction endpoint - redirects to new /predict route"""
    return redirect(url_for('predict_datapoint'), code=301)


# Bulk Prediction Routes
@app.route('/bulk-upload', methods=['GET', 'POST'])
@login_required
@admin_required
def bulk_upload():
    """Excel file upload for bulk predictions (Admin only)"""
    if request.method == 'POST':
        # Check if file was uploaded
        if 'file' not in request.files:
            flash('No file uploaded', 'danger')
            return redirect(request.url)
        
        file = request.files['file']
        
        if file.filename == '':
            flash('No file selected', 'danger')
            return redirect(request.url)
        
        if file and allowed_file(file.filename):
            # Validate file size
            if not validate_file_size(file):
                flash('File size exceeds 10MB limit', 'danger')
                # Log failed upload
                log_action(
                    user_id=current_user.id,
                    username=current_user.username,
                    user_role=current_user.role,
                    action_type=AuditActions.BULK_UPLOAD,
                    action_description=f'Failed bulk upload: File size exceeds limit',
                    resource_type='excel_file',
                    resource_id=file.filename,
                    ip_address=request.remote_addr,
                    status='failure',
                    error_message='File size exceeds 10MB limit'
                )
                return redirect(request.url)
            
            try:
                # Save file
                filepath = save_uploaded_file(file, file.filename)
                
                # Process Excel
                df, metadata = process_excel_file(filepath)
                
                # Store in session for processing
                batch_id = str(uuid.uuid4())
                session['batch_id'] = batch_id
                session['filepath'] = filepath
                session['metadata'] = metadata
                
                # Log successful upload
                log_action(
                    user_id=current_user.id,
                    username=current_user.username,
                    user_role=current_user.role,
                    action_type=AuditActions.BULK_UPLOAD,
                    action_description=f'Uploaded student data file: {file.filename}',
                    resource_type='excel_file',
                    resource_id=batch_id,
                    ip_address=request.remote_addr,
                    metadata={
                        'filename': file.filename,
                        'total_students': metadata['total_students'],
                        'departments': metadata.get('departments', [])
                    }
                )
                
                flash(f'File uploaded successfully! {metadata["total_students"]} students found.', 'success')
                return redirect(url_for('bulk_predict'))
                
            except Exception as e:
                # Log failed processing
                log_action(
                    user_id=current_user.id,
                    username=current_user.username,
                    user_role=current_user.role,
                    action_type=AuditActions.BULK_UPLOAD,
                    action_description=f'Failed to process file: {file.filename}',
                    resource_type='excel_file',
                    resource_id=file.filename,
                    ip_address=request.remote_addr,
                    status='failure',
                    error_message=str(e)
                )
                flash(f'Error processing file: {str(e)}', 'danger')
                return redirect(request.url)
        else:
            flash('Invalid file type. Please upload .xlsx or .xls file', 'danger')
            return redirect(request.url)
    
    return render_template('bulk_upload.html')


@app.route('/bulk-predict')
@login_required
def bulk_predict():
    """Process bulk predictions"""
    try:
        # Get session data
        batch_id = session.get('batch_id')
        filepath = session.get('filepath')
        metadata = session.get('metadata')
        
        if not all([batch_id, filepath, metadata]):
            flash('No file to process. Please upload a file first.', 'warning')
            return redirect(url_for('bulk_upload'))
        
        # Re-process Excel
        df, _ = process_excel_file(filepath)
        
        # Make bulk predictions
        bulk_predictor = BulkPredictor()
        results = bulk_predictor.predict_bulk(
            df,
            metadata['student_ids'],
            metadata['original_departments']
        )
        
        # Generate report
        report_generator = ReportGenerator()
        report_filename = f'prediction_report_{batch_id}.xlsx'
        report_path = os.path.join(UPLOAD_FOLDER, report_filename)
        report_generator.create_bulk_report(results, report_path)
        
        # Store report path in session
        session['report_path'] = report_path
        session['report_filename'] = report_filename
        
        return render_template('bulk_results.html',
                             results=results,
                             batch_id=batch_id,
                             report_filename=report_filename)
        
    except Exception as e:
        flash(f'Error during prediction: {str(e)}', 'danger')
        return redirect(url_for('bulk_upload'))


@app.route('/download-report')
@login_required
@admin_required
def download_report():
    """Download Excel report (Admin only)"""
    try:
        report_path = session.get('report_path')
        report_filename = session.get('report_filename')
        
        if not report_path or not os.path.exists(report_path):
            flash('Report not found', 'danger')
            return redirect(url_for('dashboard'))
        
        # Log report download
        log_action(
            user_id=current_user.id,
            username=current_user.username,
            user_role=current_user.role,
            action_type=AuditActions.REPORT_DOWNLOAD,
            action_description=f'Downloaded prediction report: {report_filename}',
            resource_type='report',
            resource_id=report_filename,
            ip_address=request.remote_addr
        )
        
        return send_file(
            report_path,
            as_attachment=True,
            download_name=report_filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        
    except Exception as e:
        flash(f'Error downloading report: {str(e)}', 'danger')
        return redirect(url_for('dashboard'))


@app.route('/download-template')
def download_template():
    """Download sample Excel template"""
    try:
        template_path = os.path.join(UPLOAD_FOLDER, 'sample_template.xlsx')
        
        # Create template if it doesn't exist
        if not os.path.exists(template_path):
            save_sample_template(template_path)
        
        return send_file(
            template_path,
            as_attachment=True,
            download_name='student_data_template.xlsx',
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/download-failure-students')
@login_required
def download_failure_students():
    """Download Excel file with failure students and reasons (Admin only)"""
    try:
        # Check if user is admin
        if current_user.role != 'admin':
            flash('Access denied. Admin privileges required.', 'danger')
            return redirect(url_for('index'))
        
        # Get all high and medium risk students
        predictions = db.get_predictions(limit=1000)
        failure_students = [p for p in predictions if p.get('risk_level') in ['High', 'Medium'] or p.get('predicted_math_score', 100) < 50]
        
        if not failure_students:
            flash('No failure students found', 'warning')
            return redirect(url_for('dashboard'))
        
        # Create Excel file
        import pandas as pd
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
        
        wb = Workbook()
        ws = wb.active
        ws.title = "Failure Students"
        
        # Headers
        headers = ['ID', 'Date', 'Student ID', 'Department', 'Gender', 'Reading', 'Writing', 
                   'Predicted Math', 'Risk Level', 'Pass/Fail', 'Failure Reasons']
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True, color='FFFFFF')
            cell.fill = PatternFill(start_color='FF0000', end_color='FF0000', fill_type='solid')
        
        # Data rows
        for row_idx, student in enumerate(failure_students, 2):
            ws.cell(row=row_idx, column=1, value=student.get('id'))
            ws.cell(row=row_idx, column=2, value=student.get('timestamp', '')[:19])
            ws.cell(row=row_idx, column=3, value=student.get('student_id', f"STU{student.get('id')}"))
            ws.cell(row=row_idx, column=4, value=student.get('department', 'N/A'))
            ws.cell(row=row_idx, column=5, value=student.get('gender', 'N/A'))
            ws.cell(row=row_idx, column=6, value=student.get('reading_score', 'N/A'))
            ws.cell(row=row_idx, column=7, value=student.get('writting_score', 'N/A'))
            ws.cell(row=row_idx, column=8, value=round(student.get('predicted_math_score', 0), 2))
            ws.cell(row=row_idx, column=9, value=student.get('risk_level', 'N/A'))
            ws.cell(row=row_idx, column=10, value='Fail' if student.get('predicted_math_score', 100) < 50 else 'Pass')
            
            # Generate failure reasons if not present
            reasons = student.get('failure_reasons', '')
            if not reasons:
                reason_list = []
                if student.get('predicted_math_score', 100) < 40:
                    reason_list.append('Very low predicted score')
                if student.get('reading_score', 100) < 50:
                    reason_list.append(f"Low reading ({student.get('reading_score')})")
                if student.get('writting_score', 100) < 50:
                    reason_list.append(f"Low writing ({student.get('writting_score')})")
                reasons = '; '.join(reason_list) if reason_list else 'At-risk based on prediction'
            
            ws.cell(row=row_idx, column=11, value=reasons)
        
        # Adjust column widths
        for col in range(1, len(headers) + 1):
            ws.column_dimensions[chr(64 + col)].width = 18
        ws.column_dimensions['K'].width = 50
        
        # Save to file
        filename = f'failure_students_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        wb.save(filepath)
        
        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        
    except Exception as e:
        flash(f'Error generating report: {str(e)}', 'danger')
        return redirect(url_for('dashboard'))


@app.route('/at-risk-students')
@login_required
def at_risk_students():
    """View at-risk students from latest batch"""
    try:
        # Get recent predictions with high/medium risk
        predictions = db.get_predictions(limit=100)
        at_risk = [p for p in predictions if p.get('risk_level') in ['High', 'Medium']]
        
        return render_template('at_risk_students.html', students=at_risk)
        
    except Exception as e:
        flash(f'Error loading at-risk students: {str(e)}', 'danger')
        return redirect(url_for('dashboard'))


if __name__ == '__main__':
    # Setup default admin user
    setup_default_admin()
    
    # Initialize database
    print("Initializing database...")
    db.init_db()
    print("[OK] Database initialized")
    
    # Run application
    app.run(
        host=FLASK_CONFIG['host'],
        port=FLASK_CONFIG['port'],
        debug=FLASK_CONFIG['debug']
    )
