"""
Generate Project Report PDF for AI-Powered Resume Ranker
"""
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from datetime import datetime
import os

def generate_project_report():
    # Output path
    output_path = os.path.join(os.path.dirname(__file__), 'AI_Resume_Ranker_Report.pdf')
    
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=0.75*inch,
        leftMargin=0.75*inch,
        topMargin=0.6*inch,
        bottomMargin=0.6*inch
    )
    
    # Styles
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Heading1'],
        fontSize=22,
        spaceAfter=8,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#1a1a2e'),
        fontName='Helvetica-Bold'
    )
    
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Normal'],
        fontSize=11,
        spaceBefore=0,
        spaceAfter=20,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#4a4a6a')
    )
    
    heading_style = ParagraphStyle(
        'Heading',
        parent=styles['Heading2'],
        fontSize=13,
        spaceBefore=16,
        spaceAfter=8,
        textColor=colors.HexColor('#16213e'),
        fontName='Helvetica-Bold'
    )
    
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=8,
        alignment=TA_JUSTIFY,
        leading=14
    )
    
    elements = []
    
    # ===== TITLE =====
    elements.append(Paragraph("AI-Powered Resume Ranker", title_style))
    elements.append(Paragraph("Project Report", subtitle_style))
    elements.append(Paragraph(f"Date: {datetime.now().strftime('%B %d, %Y')}", subtitle_style))
    elements.append(Spacer(1, 10))
    
    # ===== INTRODUCTION =====
    elements.append(Paragraph("1. Introduction", heading_style))
    intro_text = """
    The AI-Powered Resume Ranker is a web-based application designed to streamline the recruitment process 
    by automatically ranking job applicants based on their resume content and job requirements. In today's 
    competitive job market, HR professionals receive hundreds of applications for each position. This tool 
    leverages Natural Language Processing (NLP) and Machine Learning techniques to objectively evaluate 
    and rank candidates, saving significant time and ensuring consistent evaluation criteria.
    """
    elements.append(Paragraph(intro_text.strip(), body_style))
    
    # ===== ABSTRACT =====
    elements.append(Paragraph("2. Abstract", heading_style))
    abstract_text = """
    This project implements an intelligent resume ranking system using Python, Flask, SpaCy, and Scikit-learn. 
    The application extracts text from uploaded resume documents (PDF, DOCX, TXT), preprocesses the content 
    using NLP techniques including tokenization and lemmatization, and applies TF-IDF vectorization to 
    compute semantic similarity with job descriptions. A weighted scoring algorithm combines content similarity 
    (40%), keyword matching (35%), and skills alignment (25%) to generate comprehensive candidate rankings. 
    The system features a modern web interface for resume uploads and generates downloadable HR reports in 
    PDF and CSV formats.
    """
    elements.append(Paragraph(abstract_text.strip(), body_style))
    
    # ===== TOOLS USED =====
    elements.append(Paragraph("3. Tools Used", heading_style))
    
    tools_data = [
        ['Category', 'Technology', 'Purpose'],
        ['Backend', 'Python 3.10, Flask', 'Web server and API development'],
        ['NLP', 'SpaCy', 'Text preprocessing, tokenization, lemmatization'],
        ['ML', 'Scikit-learn', 'TF-IDF vectorization, cosine similarity'],
        ['Document Processing', 'PyPDF2, python-docx', 'Extract text from PDF and Word files'],
        ['Report Generation', 'ReportLab', 'Generate PDF reports for HR'],
        ['Frontend', 'HTML, CSS, JavaScript', 'Modern responsive web interface'],
        ['Data Analysis', 'Pandas', 'Data manipulation and CSV export']
    ]
    
    tools_table = Table(tools_data, colWidths=[1.3*inch, 1.8*inch, 2.8*inch])
    tools_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a1a2e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
        ('TOPPADDING', (0, 1), (-1, -1), 6),
    ]))
    elements.append(tools_table)
    
    # ===== STEPS INVOLVED =====
    elements.append(Paragraph("4. Steps Involved in Building the Project", heading_style))
    
    steps_text = """
    <b>Step 1: Project Setup</b><br/>
    Initialized Flask application structure with organized folders for templates, static files, and utility 
    modules. Configured dependencies in requirements.txt.<br/><br/>
    
    <b>Step 2: Document Text Extraction</b><br/>
    Implemented pdf_extractor.py module using PyPDF2 for PDF files and python-docx for Word documents. 
    Created a universal extractor that handles multiple file formats.<br/><br/>
    
    <b>Step 3: NLP Text Preprocessing</b><br/>
    Built text_preprocessor.py using SpaCy for tokenization, lemmatization, stopword removal, and skill 
    extraction. Defined a comprehensive technical skills database for matching.<br/><br/>
    
    <b>Step 4: TF-IDF Vectorization</b><br/>
    Created vectorizer.py implementing TF-IDF (Term Frequency-Inverse Document Frequency) using Scikit-learn 
    to convert text into numerical vectors for similarity computation.<br/><br/>
    
    <b>Step 5: Scoring Algorithm Development</b><br/>
    Designed weighted scoring in scorer.py combining: TF-IDF cosine similarity (40%), keyword matching (35%), 
    and skills alignment (25%). Added experience-based bonus scoring.<br/><br/>
    
    <b>Step 6: Flask API Development</b><br/>
    Built REST API endpoints for file upload, resume ranking, and report download. Implemented session 
    management for multi-user support.<br/><br/>
    
    <b>Step 7: Frontend Development</b><br/>
    Designed a premium dark-themed UI with drag-and-drop file upload, real-time results display, and 
    interactive ranking cards using HTML, CSS, and JavaScript.<br/><br/>
    
    <b>Step 8: Report Generation</b><br/>
    Implemented PDF and CSV report generation using ReportLab, providing downloadable HR reports with 
    detailed candidate analysis.
    """
    elements.append(Paragraph(steps_text, body_style))
    
    # ===== CONCLUSION =====
    elements.append(Paragraph("5. Conclusion", heading_style))
    conclusion_text = """
    The AI-Powered Resume Ranker successfully demonstrates the application of NLP and machine learning 
    techniques to solve a real-world HR challenge. The system provides objective, consistent, and rapid 
    evaluation of candidates based on job requirements. Key achievements include: accurate text extraction 
    from multiple document formats, intelligent skill and keyword matching, a weighted scoring algorithm 
    that considers multiple factors, and a user-friendly web interface with professional report generation. 
    This project can be extended with additional features such as resume parsing for structured data 
    extraction, integration with applicant tracking systems, and custom scoring weight configuration.
    """
    elements.append(Paragraph(conclusion_text.strip(), body_style))
    
    # Build PDF
    doc.build(elements)
    print(f"Report generated: {output_path}")
    return output_path

if __name__ == '__main__':
    generate_project_report()
