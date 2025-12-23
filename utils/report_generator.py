"""
HR Report Generator
Creates PDF and CSV reports for resume rankings
"""
import os
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import csv


def generate_pdf_report(rankings, job_title, output_path):
    """
    Generate a PDF report of resume rankings.
    
    Args:
        rankings (list): List of ranked resume results
        job_title (str): Job title for the report
        output_path (str): Path to save the PDF
        
    Returns:
        str: Path to generated PDF
    """
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=0.5*inch,
        leftMargin=0.5*inch,
        topMargin=0.5*inch,
        bottomMargin=0.5*inch
    )
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#1a1a2e')
    )
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Normal'],
        fontSize=12,
        spaceAfter=20,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#4a4a6a')
    )
    section_style = ParagraphStyle(
        'Section',
        parent=styles['Heading2'],
        fontSize=14,
        spaceBefore=20,
        spaceAfter=10,
        textColor=colors.HexColor('#16213e')
    )
    
    elements = []
    
    # Title
    elements.append(Paragraph("Resume Ranking Report", title_style))
    elements.append(Paragraph(f"Position: {job_title}", subtitle_style))
    elements.append(Paragraph(f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", subtitle_style))
    elements.append(Spacer(1, 20))
    
    # Summary Section
    elements.append(Paragraph("Executive Summary", section_style))
    summary_text = f"Total Candidates Evaluated: {len(rankings)}"
    if rankings:
        top_candidate = rankings[0]
        summary_text += f"<br/>Top Candidate: {top_candidate['filename']} (Score: {top_candidate['overall_score']}%)"
        avg_score = sum(r['overall_score'] for r in rankings) / len(rankings)
        summary_text += f"<br/>Average Score: {avg_score:.2f}%"
    elements.append(Paragraph(summary_text, styles['Normal']))
    elements.append(Spacer(1, 20))
    
    # Rankings Table
    elements.append(Paragraph("Candidate Rankings", section_style))
    
    # Table data
    table_data = [['Rank', 'Candidate', 'Overall', 'Similarity', 'Keywords', 'Skills']]
    
    for result in rankings:
        table_data.append([
            str(result['rank']),
            result['filename'][:25] + '...' if len(result['filename']) > 25 else result['filename'],
            f"{result['overall_score']}%",
            f"{result['similarity_score']}%",
            f"{result['keyword_score']}%",
            f"{result['skill_score']}%"
        ])
    
    # Create table
    table = Table(table_data, colWidths=[0.5*inch, 2*inch, 0.8*inch, 0.8*inch, 0.8*inch, 0.8*inch])
    
    # Table styling
    table_style = TableStyle([
        # Header
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a1a2e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('TOPPADDING', (0, 0), (-1, 0), 12),
        
        # Body
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.HexColor('#333333')),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
        ('TOPPADDING', (0, 1), (-1, -1), 8),
        
        # Grid
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e0e0e0')),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        
        # Alternating row colors
        *[('BACKGROUND', (0, i), (-1, i), colors.HexColor('#f8f9fa')) for i in range(2, len(table_data), 2)]
    ])
    
    table.setStyle(table_style)
    elements.append(table)
    elements.append(Spacer(1, 30))
    
    # Detailed Analysis for Top 5
    if rankings:
        elements.append(Paragraph("Detailed Analysis - Top Candidates", section_style))
        
        for result in rankings[:5]:
            candidate_title = ParagraphStyle(
                'CandidateTitle',
                parent=styles['Heading3'],
                fontSize=11,
                spaceBefore=15,
                spaceAfter=5,
                textColor=colors.HexColor('#16213e')
            )
            elements.append(Paragraph(f"#{result['rank']} - {result['filename']}", candidate_title))
            
            details = f"""
            <b>Overall Score:</b> {result['overall_score']}%<br/>
            <b>Years of Experience:</b> {result['experience_years']} years<br/>
            <b>Skills Found:</b> {', '.join(result['skills_found'][:10]) if result['skills_found'] else 'N/A'}<br/>
            <b>Matching Skills:</b> {', '.join(result['matching_skills']) if result['matching_skills'] else 'None'}
            """
            elements.append(Paragraph(details, styles['Normal']))
    
    # Build PDF
    doc.build(elements)
    return output_path


def generate_csv_report(rankings, output_path):
    """
    Generate a CSV report of resume rankings.
    
    Args:
        rankings (list): List of ranked resume results
        output_path (str): Path to save the CSV
        
    Returns:
        str: Path to generated CSV
    """
    with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = [
            'Rank', 'Filename', 'Overall Score', 'Similarity Score',
            'Keyword Score', 'Skill Score', 'Experience Years',
            'Skills Found', 'Matching Skills'
        ]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for result in rankings:
            writer.writerow({
                'Rank': result['rank'],
                'Filename': result['filename'],
                'Overall Score': f"{result['overall_score']}%",
                'Similarity Score': f"{result['similarity_score']}%",
                'Keyword Score': f"{result['keyword_score']}%",
                'Skill Score': f"{result['skill_score']}%",
                'Experience Years': result['experience_years'],
                'Skills Found': '; '.join(result['skills_found']),
                'Matching Skills': '; '.join(result['matching_skills'])
            })
    
    return output_path


def format_ranking_summary(rankings):
    """
    Format rankings as a summary string.
    
    Args:
        rankings (list): List of ranked resume results
        
    Returns:
        str: Formatted summary
    """
    if not rankings:
        return "No candidates to rank."
    
    lines = ["=" * 50, "RESUME RANKING SUMMARY", "=" * 50, ""]
    
    for result in rankings:
        lines.append(f"#{result['rank']} - {result['filename']}")
        lines.append(f"    Overall Score: {result['overall_score']}%")
        lines.append(f"    Skills: {', '.join(result['matching_skills'][:5])}")
        lines.append("")
    
    return "\n".join(lines)
