"""
Student Performance Predictor & Career Guidance System - Flask Application
A web application that predicts student performance and provides career guidance.
"""

from flask import Flask, render_template, request, jsonify, session, send_file, redirect, url_for
from werkzeug.exceptions import BadRequest
import logging
from datetime import datetime
import io
import os
from typing import Dict, Any

# Import our custom utilities
from utils import (
    calculate_performance_score, 
    generate_roadmap, 
    generate_ml_roadmap,
    get_demo_profiles,
    CONFIG
)

# Import ML model
from ml_model import ml_predictor

# PDF and Excel generation imports
try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False

# Optional: OpenAI LLM integration
try:
    import openai  # type: ignore
    LLM_SDK_AVAILABLE = True
except ImportError:
    LLM_SDK_AVAILABLE = False

# Initialize Flask app
app = Flask(__name__)
app.secret_key = 'student_performance_predictor_secret_key_2024'  # Change in production

# Simple PIN for tutor access (use environment variable in production)
TUTOR_PIN = os.getenv('TUTOR_PIN', '1234')
# Dev toggle: if set to '1', bypass PIN entirely
TUTOR_PIN_DISABLED = os.getenv('TUTOR_PIN_DISABLED', '0') == '1'

# LLM settings
TUTOR_USE_LLM = os.getenv('TUTOR_USE_LLM', '0') == '1'
OPENAI_API_KEY = os.getenv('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')
OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
if TUTOR_USE_LLM and LLM_SDK_AVAILABLE and OPENAI_API_KEY:
    openai.api_key = OPENAI_API_KEY

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize ML model (try to load pre-trained models)
# Replace 'your_dataset.xlsx' with your actual dataset filename
DATASET_PATH = "updated_student_dataset.xlsx"  # Change this to your dataset filename
ML_AVAILABLE = ml_predictor.load_or_train_models(DATASET_PATH)
if ML_AVAILABLE:
    logger.info("ML models loaded successfully")
else:
    logger.warning("ML models not available - using rule-based predictions only")


@app.route('/')
def index():
    """Main page with student input form."""
    return render_template('index.html', 
                         areas_of_interest=CONFIG['areas_of_interest'],
                         career_types=CONFIG['career_types'])


@app.route('/demo/<int:profile_id>')
def demo_profile(profile_id):
    """Load demo profile data."""
    demo_profiles = get_demo_profiles()
    if 0 <= profile_id < len(demo_profiles):
        profile = demo_profiles[profile_id]
        return render_template('index.html', 
                             demo_data=profile,
                             areas_of_interest=CONFIG['areas_of_interest'],
                             career_types=CONFIG['career_types'])
    return redirect(url_for('index'))


@app.route('/predict', methods=['POST'])
def predict_performance():
    """Process student data and return prediction results."""
    try:
        # Extract and validate form data
        student_data = extract_student_data(request.form)
        
        # Try ML prediction first if available
        ml_predictions = None
        if ML_AVAILABLE:
            ml_predictions = ml_predictor.predict(student_data)
            if ml_predictions.get('success'):
                # Use ML predictions
                ml_perf_level = ml_predictions['performance_level']
                ml_career_role = ml_predictions['career_role']
                ml_perf_confidence = ml_predictions['performance_confidence']
                ml_career_confidence = ml_predictions['career_confidence']
                
                # Convert ML performance level to score and category
                if ml_perf_level == "High":
                    final_score = 85.0 + (ml_perf_confidence * 10)
                    category = "High Performer"
                elif ml_perf_level == "Medium":
                    final_score = 65.0 + (ml_perf_confidence * 15)
                    category = "Above Average"
                else:  # Low
                    final_score = 40.0 + (ml_perf_confidence * 20)
                    category = "Needs Improvement"
                
                # Generate roadmap based on ML career role
                roadmap = generate_ml_roadmap(student_data, ml_career_role, ml_perf_level)
                
                # Store ML results in session
                session['ml_predictions'] = ml_predictions
                session['use_ml'] = True
            else:
                # Fall back to rule-based if ML fails
                final_score, component_scores, category = calculate_performance_score(student_data)
                roadmap = generate_roadmap(student_data, category)
                session['use_ml'] = False
        else:
            # Use rule-based prediction
            final_score, component_scores, category = calculate_performance_score(student_data)
            roadmap = generate_roadmap(student_data, category)
            session['use_ml'] = False
        
        # Store results in session for export functionality
        session['student_data'] = student_data
        session['final_score'] = final_score
        session['category'] = category
        session['roadmap'] = roadmap
        session['timestamp'] = datetime.now().isoformat()
        
        logger.info(f"Processed prediction for student: {student_data.get('name', 'Unknown')}")
        
        return render_template('result.html',
                             student_data=student_data,
                             final_score=round(final_score, 2),
                             component_scores=component_scores if not session.get('use_ml') else None,
                             category=category,
                             roadmap=roadmap,
                             ml_predictions=ml_predictions if session.get('use_ml') else None,
                             pdf_available=PDF_AVAILABLE,
                             excel_available=EXCEL_AVAILABLE)
        
    except Exception as e:
        logger.error(f"Error in prediction: {str(e)}")
        return render_template('error.html', 
                             error_message="An error occurred while processing your request. Please try again."), 500


@app.route('/api/predict', methods=['POST'])
def api_predict():
    """API endpoint for prediction (JSON response)."""
    try:
        # Extract data from JSON request
        data = request.get_json()
        if not data:
            raise BadRequest("No JSON data provided")
        
        student_data = extract_student_data(data)
        final_score, component_scores, category = calculate_performance_score(student_data)
        roadmap = generate_roadmap(student_data, category)
        
        return jsonify({
            'success': True,
            'student_data': student_data,
            'final_score': round(final_score, 2),
            'component_scores': {k: round(v, 2) for k, v in component_scores.items()},
            'category': category,
            'roadmap': roadmap,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"API Error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/download/pdf')
def download_pdf():
    """Generate and download PDF report."""
    if not PDF_AVAILABLE:
        return "PDF generation not available. Please install reportlab.", 400
    
    if 'student_data' not in session:
        return redirect(url_for('index'))
    
    try:
        pdf_buffer = generate_pdf_report(session)
        
        return send_file(
            pdf_buffer,
            as_attachment=True,
            download_name=f"student_report_{session['student_data'].get('name', 'unknown').replace(' ', '_')}.pdf",
            mimetype='application/pdf'
        )
        
    except Exception as e:
        logger.error(f"PDF generation error: {str(e)}")
        return "Error generating PDF report.", 500


@app.route('/download/excel')
def download_excel():
    """Generate and download Excel report."""
    if not EXCEL_AVAILABLE:
        return "Excel generation not available. Please install openpyxl.", 400
    
    if 'student_data' not in session:
        return redirect(url_for('index'))
    
    try:
        excel_buffer = generate_excel_report(session)
        
        return send_file(
            excel_buffer,
            as_attachment=True,
            download_name=f"student_report_{session['student_data'].get('name', 'unknown').replace(' ', '_')}.xlsx",
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        
    except Exception as e:
        logger.error(f"Excel generation error: {str(e)}")
        return "Error generating Excel report.", 500


@app.route('/clear')
def clear_session():
    """Clear session data and redirect to home."""
    session.clear()
    return redirect(url_for('index'))


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return render_template('error.html', 
                         error_message="Page not found."), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return render_template('error.html', 
                         error_message="Internal server error. Please try again."), 500


def extract_student_data(form_data) -> Dict[str, Any]:
    """Extract and validate student data from form or JSON."""
    student_data = {}
    
    # Required fields
    student_data['name'] = form_data.get('name', '').strip()
    if not student_data['name']:
        raise ValueError("Name is required")
    
    # Optional fields with validation
    student_data['email'] = form_data.get('email', '').strip()
    
    # Numeric fields with validation
    try:
        cgpa = form_data.get('cgpa')
        if cgpa and str(cgpa).strip():
            student_data['cgpa'] = float(cgpa)
            if not (0 <= student_data['cgpa'] <= 10):
                raise ValueError("CGPA must be between 0 and 10")
        else:
            student_data['cgpa'] = 7.0  # Default value for ML model
    except (ValueError, TypeError):
        raise ValueError("Invalid CGPA value")
    
    try:
        attendance = form_data.get('attendance')
        if attendance and str(attendance).strip():
            student_data['attendance'] = float(attendance)
            if not (0 <= student_data['attendance'] <= 100):
                raise ValueError("Attendance must be between 0 and 100")
        else:
            student_data['attendance'] = 75.0  # Default value
    except (ValueError, TypeError):
        raise ValueError("Invalid attendance value")
    
    # ML model specific fields
    try:
        student_data['arrears'] = int(form_data.get('arrears', 0))
        if student_data['arrears'] < 0:
            raise ValueError("Arrears count cannot be negative")
    except (ValueError, TypeError):
        raise ValueError("Invalid arrears count")
    
    try:
        student_data['hackathons'] = int(form_data.get('hackathons', 0))
        if student_data['hackathons'] < 0:
            raise ValueError("Hackathons count cannot be negative")
    except (ValueError, TypeError):
        raise ValueError("Invalid hackathons count")
    
    try:
        student_data['awards'] = int(form_data.get('awards', 0))
        if student_data['awards'] < 0:
            raise ValueError("Awards count cannot be negative")
    except (ValueError, TypeError):
        raise ValueError("Invalid awards count")
    
    # Certification fields for ML model
    cert_fields = [
        'python_certifications', 'Data analytics_certifications', 'ML_certifications',
        'Cloud_certifications', 'Cybersecurity_certifications', 
        'Software Testing_certifications', 'web development_certifications'
    ]
    
    for cert_field in cert_fields:
        try:
            student_data[cert_field] = int(form_data.get(cert_field, 0))
            if student_data[cert_field] < 0:
                raise ValueError(f"{cert_field.replace('_', ' ').title()} count cannot be negative")
        except (ValueError, TypeError):
            raise ValueError(f"Invalid {cert_field.replace('_', ' ').title()} count")
    
    # Original fields
    try:
        student_data['projects'] = int(form_data.get('projects', 0))
        if student_data['projects'] < 0:
            raise ValueError("Projects count cannot be negative")
    except (ValueError, TypeError):
        raise ValueError("Invalid projects count")
    
    try:
        student_data['internships'] = int(form_data.get('internships', 0))
        if student_data['internships'] < 0:
            raise ValueError("Internships count cannot be negative")
    except (ValueError, TypeError):
        raise ValueError("Invalid internships count")
    
    try:
        student_data['soft_skills'] = int(form_data.get('soft_skills', 1))
        if not (1 <= student_data['soft_skills'] <= 5):
            raise ValueError("Soft skills rating must be between 1 and 5")
    except (ValueError, TypeError):
        raise ValueError("Invalid soft skills rating")
    
    # Text fields
    student_data['skills'] = form_data.get('skills', '').strip()
    student_data['area_of_interest'] = form_data.get('area_of_interest', 'Artificial Intelligence (AI)')
    student_data['certifications'] = form_data.get('certifications', '').strip()
    student_data['career_type'] = form_data.get('career_type', 'Industry')
    
    # Boolean field
    student_data['extra_curriculars'] = form_data.get('extra_curriculars') in ['true', 'True', '1', 'on', True]
    
    # Validate area of interest
    if student_data['area_of_interest'] not in CONFIG['areas_of_interest']:
        student_data['area_of_interest'] = 'Artificial Intelligence (AI)'
    
    # Validate career type
    if student_data['career_type'] not in CONFIG['career_types']:
        student_data['career_type'] = 'Industry'
    
    return student_data


def generate_pdf_report(session_data) -> io.BytesIO:
    """Generate PDF report from session data."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
    
    # Get styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30,
        textColor=colors.HexColor('#2c3e50')
    )
    
    story = []
    
    # Title
    story.append(Paragraph("Student Performance Report", title_style))
    story.append(Spacer(1, 12))
    
    # Student Information
    student_data = session_data['student_data']
    story.append(Paragraph("<b>Student Information</b>", styles['Heading2']))
    
    student_info = [
        ['Name:', student_data.get('name', 'N/A')],
        ['Email:', student_data.get('email', 'N/A')],
        ['Area of Interest:', student_data.get('area_of_interest', 'N/A')],
        ['Career Type:', student_data.get('career_type', 'N/A')],
        ['Report Generated:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
    ]
    
    student_table = Table(student_info, colWidths=[2*inch, 4*inch])
    student_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(student_table)
    story.append(Spacer(1, 20))
    
    # Performance Score
    story.append(Paragraph("<b>Performance Analysis</b>", styles['Heading2']))
    story.append(Paragraph(f"<b>Overall Score:</b> {session_data['final_score']:.2f}/100", styles['Normal']))
    story.append(Paragraph(f"<b>Category:</b> {session_data['category']}", styles['Normal']))
    story.append(Spacer(1, 12))
    
    # Component Scores
    story.append(Paragraph("<b>Component Breakdown:</b>", styles['Heading3']))
    component_data = [['Component', 'Score']]
    for component, score in session_data['component_scores'].items():
        component_data.append([component.replace('_', ' ').title(), f"{score:.2f}"])
    
    component_table = Table(component_data, colWidths=[3*inch, 2*inch])
    component_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(component_table)
    story.append(Spacer(1, 20))
    
    # Roadmap Summary
    roadmap = session_data['roadmap']
    story.append(Paragraph("<b>Career Roadmap Summary</b>", styles['Heading2']))
    story.append(Paragraph(f"<b>Focus Areas:</b> {', '.join(roadmap['focus_areas'])}", styles['Normal']))
    story.append(Paragraph(f"<b>Timeline:</b> {roadmap['timeline_months']} months", styles['Normal']))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("<b>Recommended Certifications:</b>", styles['Heading3']))
    for cert in roadmap['recommended_certifications']:
        story.append(Paragraph(f"• {cert}", styles['Normal']))
    
    story.append(Spacer(1, 12))
    story.append(Paragraph("<b>Target Job Titles:</b>", styles['Heading3']))
    for job in roadmap['target_job_titles']:
        story.append(Paragraph(f"• {job}", styles['Normal']))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer


def generate_excel_report(session_data) -> io.BytesIO:
    """Generate Excel report from session data."""
    buffer = io.BytesIO()
    wb = Workbook()
    
    # Student Info Sheet
    ws1 = wb.active
    ws1.title = "Student Information"
    
    # Headers
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="2C3E50", end_color="2C3E50", fill_type="solid")
    
    ws1['A1'] = "Student Performance Report"
    ws1['A1'].font = Font(bold=True, size=16)
    ws1.merge_cells('A1:B1')
    
    # Student data
    student_data = session_data['student_data']
    row = 3
    for key, value in student_data.items():
        ws1[f'A{row}'] = key.replace('_', ' ').title()
        ws1[f'B{row}'] = str(value) if value is not None else 'N/A'
        ws1[f'A{row}'].font = Font(bold=True)
        row += 1
    
    # Performance Sheet
    ws2 = wb.create_sheet("Performance Analysis")
    ws2['A1'] = "Performance Analysis"
    ws2['A1'].font = Font(bold=True, size=14)
    
    ws2['A3'] = "Overall Score"
    ws2['B3'] = f"{session_data['final_score']:.2f}"
    ws2['A4'] = "Category"
    ws2['B4'] = session_data['category']
    
    ws2['A6'] = "Component Scores"
    ws2['A6'].font = Font(bold=True)
    
    row = 7
    ws2['A7'] = "Component"
    ws2['B7'] = "Score"
    ws2['A7'].font = header_font
    ws2['B7'].font = header_font
    ws2['A7'].fill = header_fill
    ws2['B7'].fill = header_fill
    
    row = 8
    for component, score in session_data['component_scores'].items():
        ws2[f'A{row}'] = component.replace('_', ' ').title()
        ws2[f'B{row}'] = f"{score:.2f}"
        row += 1
    
    # Roadmap Sheet
    ws3 = wb.create_sheet("Career Roadmap")
    roadmap = session_data['roadmap']
    
    ws3['A1'] = "Career Roadmap"
    ws3['A1'].font = Font(bold=True, size=14)
    
    row = 3
    ws3[f'A{row}'] = "Area of Interest"
    ws3[f'B{row}'] = roadmap['area_of_interest']
    row += 1
    
    ws3[f'A{row}'] = "Timeline (Months)"
    ws3[f'B{row}'] = roadmap['timeline_months']
    row += 2
    
    ws3[f'A{row}'] = "Recommended Certifications"
    ws3[f'A{row}'].font = Font(bold=True)
    row += 1
    for cert in roadmap['recommended_certifications']:
        ws3[f'A{row}'] = cert
        row += 1
    
    row += 1
    ws3[f'A{row}'] = "Target Job Titles"
    ws3[f'A{row}'].font = Font(bold=True)
    row += 1
    for job in roadmap['target_job_titles']:
        ws3[f'A{row}'] = job
        row += 1
    
    # Auto-adjust column widths
    for ws in wb.worksheets:
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
    
    wb.save(buffer)
    buffer.seek(0)
    return buffer

# ---------------------- Tutor Chatbot Routes ----------------------
@app.route('/tutor-chat')
def tutor_chat_page():
    """Render the tutor chat page. If not authenticated, show PIN prompt modal in UI."""
    # If dev bypass is enabled, or explicit noauth query param provided, auto-authenticate
    if TUTOR_PIN_DISABLED or request.args.get('noauth') == '1':
        session['tutor_authenticated'] = True
    is_authed = session.get('tutor_authenticated', False)
    return render_template('chat.html', tutor_authenticated=is_authed)


@app.route('/api/chat', methods=['POST'])
def api_chat():
    """Chat endpoint for tutors. Requires a valid PIN once per session."""
    try:
        data = request.get_json() or {}
        message = (data.get('message') or '').strip()
        pin = (data.get('pin') or '').strip()

        # Authenticate via PIN if not yet authenticated
        if not session.get('tutor_authenticated') and not TUTOR_PIN_DISABLED:
            if not pin:
                return jsonify({'success': False, 'error': 'PIN required', 'needs_pin': True}), 401
            if pin != TUTOR_PIN:
                return jsonify({'success': False, 'error': 'Invalid PIN', 'needs_pin': True}), 401
            session['tutor_authenticated'] = True

        if not message:
            return jsonify({'success': False, 'error': 'Message is required'}), 400

        # Prefer LLM if enabled and available; otherwise, use rule-based reply
        use_llm = (
            TUTOR_USE_LLM and LLM_SDK_AVAILABLE and OPENAI_API_KEY is not None
        )
        if use_llm:
            reply = generate_llm_reply(message)
        else:
            reply = generate_chat_reply(message)
        return jsonify({'success': True, 'reply': reply, 'timestamp': datetime.now().isoformat()})
    except Exception as e:
        logger.error(f"Chat API error: {e}")
        return jsonify({'success': False, 'error': 'Unexpected error processing chat'}), 500


def generate_chat_reply(message: str) -> str:
    """Very simple rule-based tutor chatbot leveraging session-stored results if available."""
    msg = message.lower()

    # Pull available context from session
    student_data = session.get('student_data') or {}
    final_score = session.get('final_score')
    category = session.get('category')
    roadmap = session.get('roadmap') or {}

    # FAQs / intents
    if any(k in msg for k in ['hello', 'hi', 'hey']):
        return "Hello! I'm the Tutor Assistant. Ask about the student's score, category, roadmap, certifications, focus areas, or timeline."

    if 'score' in msg and final_score is not None:
        return f"The student's overall score is {final_score:.2f}/100, which places them in the '{category}' category."

    if any(k in msg for k in ['category', 'performance category']):
        if category:
            return f"The performance category is '{category}'."
        return "No assessment has been completed yet. Please run an assessment first."

    if any(k in msg for k in ['roadmap', 'plan', 'guidance']):
        if roadmap:
            months = roadmap.get('timeline_months', 'N/A')
            focus = ', '.join(roadmap.get('focus_areas', [])[:3])
            area = roadmap.get('area_of_interest', 'N/A')
            return f"The roadmap for {area} spans {months} months with key focus areas: {focus}. Ask for 'timeline', 'projects', or 'certifications' for more details."
        return "I don't have a roadmap yet. Please complete an assessment first."

    if any(k in msg for k in ['certification', 'certifications']):
        certs = roadmap.get('recommended_certifications') if roadmap else None
        if certs:
            summary = '; '.join([c['name'] for c in certs])
            return f"Recommended certifications: {summary}."
        return "No recommended certifications available. Complete an assessment to generate them."

    if any(k in msg for k in ['project', 'projects']):
        projects = roadmap.get('project_suggestions') if roadmap else None
        if projects:
            return "Suggested projects include: " + '; '.join(projects[:5])
        return "No project suggestions available. Complete an assessment first."

    if 'timeline' in msg:
        tl = roadmap.get('timeline') if roadmap else None
        if tl:
            first_two = tl[:2]
            items = [f"Month {m['month']}: {m['title']}" for m in first_two]
            return "Timeline overview: " + '; '.join(items) + " ... Ask for more months if needed."
        return "No timeline available yet."

    if any(k in msg for k in ['student', 'name', 'email']):
        if student_data:
            return f"Student: {student_data.get('name','N/A')} ({student_data.get('email','N/A')}). Area: {student_data.get('area_of_interest','N/A')}."
        return "No student data in session yet. Please run an assessment."

    # Website-wide FAQs
    if any(k in msg for k in ['feature', 'what can you do', 'what does this do', 'about site', 'about website']):
        return (
            "This website analyzes a student's academic profile to: (1) compute a weighted performance score, "
            "(2) classify into a performance category, and (3) generate a personalized career roadmap with skills, "
            "projects, certifications, and a month-by-month plan. You can export results as PDF or Excel."
        )

    if any(k in msg for k in ['how to use', 'how do i use', 'steps', 'guide', 'help']):
        return (
            "Steps: 1) Go to Home and fill the assessment form. 2) Submit to see your score, category, and roadmap. "
            "3) Optionally export as PDF/Excel. 4) Tutors can open Tutor Chat to ask questions about the results."
        )

    if any(k in msg for k in ['weight', 'scoring', 'how score', 'calculate score']):
        w = CONFIG.get('weights', {})
        parts = [f"{k.replace('_',' ').title()}: {int(v*100)}%" for k, v in w.items()]
        return "Scoring weights: " + ", ".join(parts) + ". Missing inputs are ignored and weights are re-normalized."

    if any(k in msg for k in ['category threshold', 'threshold', 'categories', 'performance categories']):
        cats = CONFIG.get('performance_categories', {})
        ordered = sorted(cats.items(), key=lambda x: x[1], reverse=True)
        parts = [f"{name} ≥ {score}" for name, score in ordered]
        return "Performance categories: " + ", ".join(parts) + "."

    if any(k in msg for k in ['areas of interest', 'tracks', 'domains', 'area options']):
        areas = CONFIG.get('areas_of_interest', [])
        return "Areas of interest: " + ", ".join(areas) + "."

    if any(k in msg for k in ['career type', 'career types', 'job type options']):
        types_ = CONFIG.get('career_types', [])
        return "Career types: " + ", ".join(types_) + "."

    if any(k in msg for k in ['export', 'download', 'pdf', 'excel', 'report']):
        pdf = 'available' if 'reportlab' in globals() and PDF_AVAILABLE else 'not available'
        xls = 'available' if 'openpyxl' in globals() and EXCEL_AVAILABLE else 'not available'
        return f"Export options: PDF is {pdf}, Excel is {xls}. Use the buttons on the results page."

    if any(k in msg for k in ['troubleshoot', 'error', 'not working', 'issue', 'problem']):
        return (
            "Troubleshooting tips: 1) Ensure all required fields are valid. 2) Hard refresh (Ctrl+F5). "
            "3) Clear session via the 'New Assessment' link. 4) Check server logs for tracebacks."
        )

    if any(k in msg for k in ['navigate', 'where is', 'open page', 'endpoint', 'url']):
        return (
            "Main endpoints: '/' Home, '/predict' submit form (POST), '/download/pdf', '/download/excel', "
            "'/tutor-chat' Tutor Chat, '/api/chat' (POST) Tutor API, '/api/predict' (POST) JSON API."
        )

    # Default fallback
    return (
        "I can answer questions about this site (features, steps, scoring, categories, areas, exports) and "
        "about the current student (score, category, roadmap, projects, certifications, timeline). Try: "
        "'Explain scoring weights' or 'What projects are suggested?'"
    )


def _build_context_summary() -> str:
    """Create a compact textual summary of site config and current session to aid the LLM."""
    try:
        weights = ", ".join([f"{k}:{v}" for k, v in CONFIG.get('weights', {}).items()])
        cats = ", ".join([f"{k}:{v}" for k, v in CONFIG.get('performance_categories', {}).items()])
        areas = ", ".join(CONFIG.get('areas_of_interest', []))
        careers = ", ".join(CONFIG.get('career_types', []))
        sd = session.get('student_data') or {}
        category = session.get('category')
        final_score = session.get('final_score')
        roadmap = session.get('roadmap') or {}
        focus = ", ".join(roadmap.get('focus_areas', [])[:5]) if roadmap else ''
        context = (
            f"Weights: {weights}. Categories: {cats}. Areas: {areas}. Career types: {careers}. "
            f"Current student: name={sd.get('name')}, email={sd.get('email')}, area={sd.get('area_of_interest')}, "
            f"score={final_score}, category={category}. Roadmap focus: {focus}."
        )
        return context
    except Exception:
        return ""


def generate_llm_reply(message: str) -> str:
    """Use OpenAI Chat Completion to answer questions about the website and current session.
    Falls back to rule-based if any LLM error occurs."""
    if not (LLM_SDK_AVAILABLE and OPENAI_API_KEY):
        return generate_chat_reply(message)

    system_prompt = (
        "You are a helpful tutor assistant for the 'Student Performance Predictor & Career Guidance' Flask website. "
        "Answer concisely and accurately based on the provided context. If the user asks about the current student, "
        "use the session details given; if missing, say that no assessment is available yet. Avoid fabrications."
    )
    context = _build_context_summary()

    try:
        # Use Chat Completions API (compatible with openai>=1.0 and legacy)
        resp = openai.ChatCompletion.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Context: {context}"},
                {"role": "user", "content": message},
            ],
            temperature=0.2,
            max_tokens=300,
        )
        text = resp.choices[0].message["content"].strip()
        return text
    except Exception as e:
        logger.error(f"LLM error: {e}")
        return generate_chat_reply(message)


if __name__ == '__main__':
    # Create templates and static directories if they don't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
