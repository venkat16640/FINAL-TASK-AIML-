"""
AI-Powered Resume Ranker
Flask application for ranking resumes against job descriptions using NLP
"""
import os
import uuid
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename

from utils.pdf_extractor import extract_resume_text
from utils.scorer import rank_resumes
from utils.report_generator import generate_pdf_report, generate_csv_report

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
app.config['REPORTS_FOLDER'] = os.path.join(os.path.dirname(__file__), 'reports')
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc', 'txt'}

# Ensure folders exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['REPORTS_FOLDER'], exist_ok=True)

# Store session data
sessions = {}


def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Serve the main UI page."""
    return render_template('index.html')


@app.route('/api/upload', methods=['POST'])
def upload_files():
    """Handle resume file uploads."""
    if 'files' not in request.files:
        return jsonify({'error': 'No files provided'}), 400
    
    files = request.files.getlist('files')
    
    if not files or all(f.filename == '' for f in files):
        return jsonify({'error': 'No files selected'}), 400
    
    # Create session ID
    session_id = str(uuid.uuid4())
    session_folder = os.path.join(app.config['UPLOAD_FOLDER'], session_id)
    os.makedirs(session_folder, exist_ok=True)
    
    uploaded_files = []
    errors = []
    
    for file in files:
        if file and file.filename:
            if allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filepath = os.path.join(session_folder, filename)
                file.save(filepath)
                uploaded_files.append({
                    'filename': filename,
                    'path': filepath
                })
            else:
                errors.append(f"'{file.filename}' - Invalid file type")
    
    if not uploaded_files:
        return jsonify({'error': 'No valid files uploaded', 'details': errors}), 400
    
    # Store in session
    sessions[session_id] = {
        'files': uploaded_files,
        'created_at': datetime.now().isoformat()
    }
    
    return jsonify({
        'success': True,
        'session_id': session_id,
        'uploaded': len(uploaded_files),
        'files': [f['filename'] for f in uploaded_files],
        'errors': errors if errors else None
    })


@app.route('/api/rank', methods=['POST'])
def rank():
    """Process and rank uploaded resumes against job description."""
    data = request.json
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    session_id = data.get('session_id')
    job_description = data.get('job_description', '').strip()
    job_title = data.get('job_title', 'Job Position').strip()
    
    if not session_id:
        return jsonify({'error': 'Session ID required'}), 400
    
    if session_id not in sessions:
        return jsonify({'error': 'Invalid session ID'}), 404
    
    if not job_description:
        return jsonify({'error': 'Job description is required'}), 400
    
    if len(job_description) < 50:
        return jsonify({'error': 'Job description too short. Please provide more details.'}), 400
    
    session = sessions[session_id]
    
    # Extract text from all resumes
    resumes_data = []
    for file_info in session['files']:
        text = extract_resume_text(file_info['path'])
        if text:
            resumes_data.append({
                'filename': file_info['filename'],
                'text': text
            })
    
    if not resumes_data:
        return jsonify({'error': 'Could not extract text from any resume'}), 400
    
    # Rank resumes
    try:
        rankings = rank_resumes(resumes_data, job_description)
    except Exception as e:
        return jsonify({'error': f'Ranking failed: {str(e)}'}), 500
    
    # Generate reports
    report_id = str(uuid.uuid4())
    pdf_path = os.path.join(app.config['REPORTS_FOLDER'], f'{report_id}.pdf')
    csv_path = os.path.join(app.config['REPORTS_FOLDER'], f'{report_id}.csv')
    
    try:
        generate_pdf_report(rankings, job_title, pdf_path)
        generate_csv_report(rankings, csv_path)
    except Exception as e:
        print(f"Report generation error: {e}")
    
    # Store report info in session
    session['rankings'] = rankings
    session['report_id'] = report_id
    session['job_title'] = job_title
    
    return jsonify({
        'success': True,
        'rankings': rankings,
        'report_id': report_id,
        'total_resumes': len(rankings)
    })


@app.route('/api/download/<report_id>/<report_type>')
def download_report(report_id, report_type):
    """Download generated report."""
    if report_type not in ['pdf', 'csv']:
        return jsonify({'error': 'Invalid report type'}), 400
    
    ext = 'pdf' if report_type == 'pdf' else 'csv'
    filename = f'{report_id}.{ext}'
    filepath = os.path.join(app.config['REPORTS_FOLDER'], filename)
    
    if not os.path.exists(filepath):
        return jsonify({'error': 'Report not found'}), 404
    
    download_name = f'resume_rankings.{ext}'
    mimetype = 'application/pdf' if ext == 'pdf' else 'text/csv'
    
    return send_file(
        filepath,
        mimetype=mimetype,
        as_attachment=True,
        download_name=download_name
    )


@app.route('/api/clear/<session_id>', methods=['DELETE'])
def clear_session(session_id):
    """Clear session data and uploaded files."""
    if session_id in sessions:
        session = sessions[session_id]
        
        # Remove uploaded files
        for file_info in session.get('files', []):
            try:
                os.remove(file_info['path'])
            except:
                pass
        
        # Remove session folder
        session_folder = os.path.join(app.config['UPLOAD_FOLDER'], session_id)
        try:
            os.rmdir(session_folder)
        except:
            pass
        
        del sessions[session_id]
    
    return jsonify({'success': True})


if __name__ == '__main__':
    print("=" * 50)
    print("AI-Powered Resume Ranker")
    print("=" * 50)
    print("Starting server at http://localhost:5000")
    print("Press Ctrl+C to stop")
    print("=" * 50)
    app.run(debug=True, port=5000)
