import os

template_dir = r'c:\Users\k NIKHIL KUMAR\Downloads\Student_Performance_Prediction-main\Student_Performance_Prediction-main\templates'

footer_html = '''
    <!-- Footer -->
    <div style="background: var(--gray-800); color: white; padding: 2rem 0; text-align: center; margin-top: auto;">
        <div class="container">
            <p style="margin: 0; color: var(--gray-300);">
                © 2026 Student Performance Predictor
            </p>
        </div>
    </div>
'''

# List of all template files
templates = [
    'admin_login.html', 'admin_register.html', 'analytics.html', 'at_risk_students.html',
    'bulk_results.html', 'bulk_upload.html', 'dashboard.html', 'history.html',
    'home.html', 'login.html', 'predict.html',
    'student_login.html', 'student_register.html'
]

updated_count = 0
for template in templates:
    filepath = os.path.join(template_dir, template)
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check if footer already exists
        if '© 2026 Student Performance Predictor' not in content:
            # Add footer before </body>
            content = content.replace('</body>', footer_html + '\n</body>')
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            updated_count += 1
            print(f'Added footer to {template}')
        else:
            print(f'Footer already exists in {template}')

print(f'\nTotal files updated: {updated_count}')
