import os
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

# Configuration paths (resolve relative to the workspace directory)
BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "data" / "raw_pdfs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def build_pdf_styles():
    styles = getSampleStyleSheet()
    
    # Custom styles to avoid modifying default styles directly
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#0f172a'),
        alignment=0, # Left aligned
        spaceAfter=15
    )
    
    section_style = ParagraphStyle(
        'DocSection',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor('#0284c7'),
        spaceBefore=15,
        spaceAfter=8
    )
    
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#334155'),
        spaceAfter=8
    )
    
    body_bold = ParagraphStyle(
        'DocBodyBold',
        parent=body_style,
        fontName='Helvetica-Bold'
    )
    
    return title_style, section_style, body_style, body_bold

def create_patient_lab_report(title_style, section_style, body_style, body_bold):
    pdf_path = OUTPUT_DIR / "Patient_Lab_Report_JohnDoe.pdf"
    doc = SimpleDocTemplate(str(pdf_path), pagesize=letter, leftMargin=50, rightMargin=50, topMargin=50, bottomMargin=50)
    story = []
    
    # Page 1: Lab report data
    story.append(Paragraph("METROPOLITAN MEDICAL CLINICS", body_bold))
    story.append(Paragraph("LABORATORY DIAGNOSTICS REPORT - CONFIDENTIAL", title_style))
    story.append(Spacer(1, 15))
    
    # Patient details
    details_data = [
        [Paragraph("<b>Patient Name:</b> John Doe", body_style), Paragraph("<b>Date of Birth:</b> 08/12/1984", body_style)],
        [Paragraph("<b>Lab Reference:</b> #ML-2026-9871A", body_style), Paragraph("<b>Report Date:</b> January 24, 2026", body_style)],
        [Paragraph("<b>Ordering Doctor:</b> Dr. David Vance, MD", body_style), Paragraph("<b>Sample ID:</b> Blood Serum #B-88", body_style)]
    ]
    details_table = Table(details_data, colWidths=[250, 250])
    details_table.setStyle(TableStyle([
        ('LINEBELOW', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(details_table)
    story.append(Spacer(1, 20))
    
    story.append(Paragraph("Blood Chemistry Panel (Lipid & Renal Profile)", section_style))
    
    # Blood chemistry results
    chem_headers = [
        Paragraph("<b>Test Component</b>", body_bold), 
        Paragraph("<b>Observed Value</b>", body_bold), 
        Paragraph("<b>Reference Range</b>", body_bold), 
        Paragraph("<b>Status</b>", body_bold)
    ]
    chem_data = [
        chem_headers,
        [Paragraph("Serum Creatinine", body_style), Paragraph("1.8 mg/dL", body_bold), Paragraph("0.6 - 1.2 mg/dL", body_style), Paragraph("<font color='red'>HIGH</font>", body_bold)],
        [Paragraph("Total Cholesterol", body_style), Paragraph("240 mg/dL", body_style), Paragraph("&lt; 200 mg/dL", body_style), Paragraph("<font color='red'>HIGH</font>", body_bold)],
        [Paragraph("Triglycerides", body_style), Paragraph("180 mg/dL", body_style), Paragraph("&lt; 150 mg/dL", body_style), Paragraph("<font color='red'>HIGH</font>", body_bold)],
        [Paragraph("LDL Cholesterol", body_style), Paragraph("160 mg/dL", body_style), Paragraph("&lt; 100 mg/dL", body_style), Paragraph("<font color='red'>HIGH</font>", body_bold)],
        [Paragraph("HDL Cholesterol", body_style), Paragraph("44 mg/dL", body_style), Paragraph("&gt; 40 mg/dL", body_style), Paragraph("Normal", body_style)],
        [Paragraph("Blood Urea Nitrogen (BUN)", body_style), Paragraph("28 mg/dL", body_style), Paragraph("7 - 20 mg/dL", body_style), Paragraph("<font color='red'>HIGH</font>", body_bold)]
    ]
    chem_table = Table(chem_data, colWidths=[180, 100, 130, 90])
    chem_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f1f5f9')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ('PADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(chem_table)
    
    # Page Break
    story.append(PageBreak())
    
    # Page 2: Doctor notes and clinical evaluation
    story.append(Paragraph("CLINICAL EVALUATION & PHYSICIAN RECOMMENDATIONS", title_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph("<b>Subject:</b> Follow-up on Renal & Lipid Panels (John Doe - Jan 2026)", body_bold))
    story.append(Spacer(1, 10))
    
    notes_text = (
        "Patient John Doe shows elevated serum creatinine levels (1.8 mg/dL) combined with a high BUN value (28 mg/dL). "
        "These metrics signify acute or chronic kidney strain, suggesting moderate renal function impairment. "
        "The elevated lipid profile (Cholesterol 240 mg/dL, LDL 160 mg/dL) further increases cardiovascular risk. "
        "Recommended clinical path includes immediate referral to a nephrologist, restriction of high-protein diets, "
        "and strict hydration management. Follow-up lab work is ordered in 4 weeks."
    )
    story.append(Paragraph(notes_text, body_style))
    story.append(Spacer(1, 20))
    
    sig_data = [
        [Paragraph("Electronically Signed By:", body_style)],
        [Paragraph("<b>Dr. David Vance, MD</b><br/>Director of Clinical Medicine<br/>Metro Medical Diagnostics", body_style)]
    ]
    sig_table = Table(sig_data, colWidths=[300])
    sig_table.setStyle(TableStyle([
        ('PADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(sig_table)
    
    doc.build(story)
    print(f"Generated patient lab report PDF at: {pdf_path}")

def create_commercial_lease(title_style, section_style, body_style, body_bold):
    pdf_path = OUTPUT_DIR / "Commercial_Lease_Agreement_Clinic.pdf"
    doc = SimpleDocTemplate(str(pdf_path), pagesize=letter, leftMargin=50, rightMargin=50, topMargin=50, bottomMargin=50)
    story = []
    
    # Page 1
    story.append(Paragraph("LEGAL AGREEMENT - STRICTLY CONFIDENTIAL", body_bold))
    story.append(Paragraph("COMMERCIAL REAL ESTATE LEASE AGREEMENT", title_style))
    story.append(Spacer(1, 15))
    
    preamble = (
        "This Commercial Lease Agreement (the 'Lease') is entered into and made effective as of "
        "October 1, 2024, by and between <b>Apex Landlord Corporation</b>, a registered property holding firm "
        "(hereinafter referred to as the 'Landlord'), and <b>Metro Medical Clinics LLC</b>, "
        "a healthcare organization (hereinafter referred to as the 'Tenant')."
    )
    story.append(Paragraph(preamble, body_style))
    story.append(Spacer(1, 10))
    
    story.append(Paragraph("Section 1. Demised Premises", section_style))
    sec1 = (
        "The Landlord leases to the Tenant, and the Tenant leases from the Landlord, the commercial suite located at "
        "Suite 400, 100 Medical Center Parkway, Cityville. The premises shall be utilized exclusively for "
        "general outpatient medical practice and laboratory facilities."
    )
    story.append(Paragraph(sec1, body_style))
    
    story.append(Paragraph("Section 2. Lease Term", section_style))
    sec2 = (
        "The initial lease term shall be for a duration of five (5) years, commencing on November 1, 2024, "
        "and terminating at midnight on October 31, 2029, unless terminated earlier in accordance with "
        "the provisions set forth herein."
    )
    story.append(Paragraph(sec2, body_style))
    
    story.append(Paragraph("Section 3. Rental Payments & Escalation", section_style))
    sec3 = (
        "The Tenant agrees to pay base rent in the amount of $5,000 USD per calendar month. Rent is due on the "
        "first day of each month. An annual escalation rate of 3% shall apply beginning on the first anniversary "
        "of the lease commencement date."
    )
    story.append(Paragraph(sec3, body_style))
    
    story.append(PageBreak())
    
    # Page 2
    story.append(Paragraph("COMMERCIAL LEASE - GENERAL CLAUSES & TERMINATION", title_style))
    story.append(Spacer(1, 10))
    
    story.append(Paragraph("Section 4. Security Deposit Terms", section_style))
    sec4 = (
        "Upon execution of this Lease, the Tenant shall deposit with the Landlord a Security Deposit of "
        "<b>$15,000 USD</b> (equivalent to three months of base rent). The Security Deposit shall be held by "
        "the Landlord as security for the faithful performance of all covenants under this Lease. "
        "This deposit shall be returned in full to the Tenant within thirty (30) days of lease expiration, "
        "provided no structural damage to the suite is documented."
    )
    story.append(Paragraph(sec4, body_style))
    
    story.append(Paragraph("Section 12. Early Termination Clauses", section_style))
    sec12 = (
        "Either the Landlord or the Tenant may terminate this Lease early only under specific circumstances. "
        "The party initiating early termination must provide a written notice of at least <b>90 days</b> in advance. "
        "If the Tenant terminates early without a verified force majeure event, a penalty equivalent to "
        "<b>2 months of current base rent</b> shall be paid directly to the Landlord. "
        "Failure to provide the full 90-day notice shall result in the forfeiture of the entire Security Deposit."
    )
    story.append(Paragraph(sec12, body_style))
    
    story.append(Paragraph("Section 15. Dispute Resolution", section_style))
    sec15 = (
        "Any conflicts, disputes, or interpretation disagreements arising from this Lease agreement shall "
        "first be addressed through formal mediation in the County Court of Cityville. If mediation fails to "
        "resolve the dispute within forty-five (45) business days, both parties consent to binding legal arbitration."
    )
    story.append(Paragraph(sec15, body_style))
    
    doc.build(story)
    print(f"Generated commercial lease agreement PDF at: {pdf_path}")

def create_medical_history(title_style, section_style, body_style, body_bold):
    pdf_path = OUTPUT_DIR / "Medical_History_JaneSmith.pdf"
    doc = SimpleDocTemplate(str(pdf_path), pagesize=letter, leftMargin=50, rightMargin=50, topMargin=50, bottomMargin=50)
    story = []
    
    # Page 1
    story.append(Paragraph("PATIENT CLINICAL FILE - CONFIDENTIAL", body_bold))
    story.append(Paragraph("INTEGRATED PATIENT HEALTH HISTORY & SUMMARY", title_style))
    story.append(Spacer(1, 15))
    
    # Patient overview
    pat_data = [
        [Paragraph("<b>Patient Name:</b> Jane Smith", body_style), Paragraph("<b>Date of Birth:</b> 03/22/1990", body_style)],
        [Paragraph("<b>Patient ID:</b> #CV-990-21A", body_style), Paragraph("<b>Gender:</b> Female", body_style)],
        [Paragraph("<b>Primary Provider:</b> Dr. Clara Barton, MD", body_style), Paragraph("<b>File Status:</b> ACTIVE", body_style)]
    ]
    pat_table = Table(pat_data, colWidths=[250, 250])
    pat_table.setStyle(TableStyle([
        ('LINEBELOW', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(pat_table)
    story.append(Spacer(1, 20))
    
    story.append(Paragraph("Critical Patient Allergies", section_style))
    allergies_text = (
        "<b>DRUG ALLERGIES:</b> The patient has a documented severe hypersensitivity to <b>Penicillin</b>. "
        "Exposure leads to severe anaphylactic reactions, requiring immediate epinephrine administration. "
        "DO NOT prescribe or administer any penicillin-class antibiotics, including Amoxicillin, Ampicillin, or Piperacillin. "
        "Alternative treatments like Macrolides or Fluoroquinolones must be utilized."
    )
    story.append(Paragraph(allergies_text, body_style))
    story.append(Spacer(1, 15))
    
    story.append(Paragraph("Surgical & Medical Timeline", section_style))
    
    # Timeline Table
    timeline_headers = [
        Paragraph("<b>Year</b>", body_bold), 
        Paragraph("<b>Condition / Procedure</b>", body_bold), 
        Paragraph("<b>Facility / Surgeon</b>", body_bold), 
        Paragraph("<b>Status / Outcome</b>", body_bold)
    ]
    timeline_data = [
        timeline_headers,
        [Paragraph("2022", body_style), Paragraph("Appendectomy (Acute Appendicitis)", body_style), Paragraph("Cityville Surgical Center / Dr. J. Rogers", body_style), Paragraph("Resolved; no complications", body_style)],
        [Paragraph("2020", body_style), Paragraph("Diagnosed with Chronic Hypertension", body_style), Paragraph("Metro Health Center / Dr. Barton", body_style), Paragraph("Ongoing management", body_style)],
        [Paragraph("2018", body_style), Paragraph("Fracture of Right Radius (Forearm)", body_style), Paragraph("Orthopedic Clinic / Dr. Smith", body_style), Paragraph("Healed completely", body_style)]
    ]
    timeline_table = Table(timeline_data, colWidths=[60, 200, 140, 100])
    timeline_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f8fafc')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('PADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(timeline_table)
    
    # Page Break
    story.append(PageBreak())
    
    # Page 2
    story.append(Paragraph("JANE SMITH - ONGOING PHARMACOTHERAPY & CARE", title_style))
    story.append(Spacer(1, 10))
    
    story.append(Paragraph("Current Prescriptions & Medication Management", section_style))
    
    med_headers = [
        Paragraph("<b>Medication Name</b>", body_bold), 
        Paragraph("<b>Dosage & Route</b>", body_bold), 
        Paragraph("<b>Frequency</b>", body_bold), 
        Paragraph("<b>Indication</b>", body_bold)
    ]
    med_data = [
        med_headers,
        [Paragraph("Lisinopril", body_style), Paragraph("10 mg Oral Tablet", body_style), Paragraph("Once daily in the morning", body_style), Paragraph("Hypertension (diagnosed 2020)", body_style)],
        [Paragraph("Amlodipine", body_style), Paragraph("5 mg Oral Tablet", body_style), Paragraph("Once daily at bedtime", body_style), Paragraph("Secondary blood pressure control", body_style)],
        [Paragraph("Cetirizine (Zyrtec)", body_style), Paragraph("10 mg Oral Tablet", body_style), Paragraph("Once daily as needed", body_style), Paragraph("Seasonal allergic rhinitis", body_style)]
    ]
    med_table = Table(med_data, colWidths=[120, 120, 140, 120])
    med_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f8fafc')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('PADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(med_table)
    story.append(Spacer(1, 15))
    
    story.append(Paragraph("Clinical Instructions", section_style))
    clinic_inst = (
        "Monitor blood pressure bi-weekly. Target value: &lt; 130/80 mmHg. "
        "Assess renal panels annually to monitor for potential side effects of Lisinopril. "
        "Strictly avoid NSAIDs unless instructed due to renal strain."
    )
    story.append(Paragraph(clinic_inst, body_style))
    
    doc.build(story)
    print(f"Generated medical history PDF at: {pdf_path}")

def main():
    print("Generating sample PDF files for CureVault...")
    title_style, section_style, body_style, body_bold = build_pdf_styles()
    
    create_patient_lab_report(title_style, section_style, body_style, body_bold)
    create_commercial_lease(title_style, section_style, body_style, body_bold)
    create_medical_history(title_style, section_style, body_style, body_bold)
    print("All mock files successfully written to data/raw_pdfs/")

if __name__ == "__main__":
    main()
