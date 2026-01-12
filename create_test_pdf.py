#!/usr/bin/env python3
"""
Quick script to create a test loan document PDF for testing the LoanTwin OS app.
"""
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors

def create_test_loan_pdf(filename="test_loan_agreement.pdf"):
    """Create a test loan agreement PDF."""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=20,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=30,
        alignment=1  # Center
    )
    
    # Title Page
    story.append(Paragraph("CREDIT AGREEMENT", title_style))
    story.append(Spacer(1, 0.2*inch))
    story.append(Paragraph("Dated as of January 1, 2024", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph("This Credit Agreement (this \"Agreement\") is entered into between the parties listed herein.", styles['Normal']))
    story.append(PageBreak())
    
    # Section 1: Definitions
    story.append(Paragraph("1. DEFINITIONS", styles['Heading1']))
    story.append(Paragraph("1.1 Defined Terms. As used in this Agreement, the following terms have the meanings set forth herein.", styles['Normal']))
    story.append(Paragraph("1.2 Interpretation. Unless the context otherwise requires, all references to sections refer to sections of this Agreement.", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Section 2: The Facility
    story.append(Paragraph("2. THE FACILITY", styles['Heading1']))
    story.append(Paragraph("2.1 Facility Amount. The aggregate principal amount of the Facility shall be $100,000,000.", styles['Normal']))
    story.append(Paragraph("2.2 Purpose. The proceeds of the Facility shall be used for general corporate purposes.", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Section 3: Representations
    story.append(Paragraph("3. REPRESENTATIONS AND WARRANTIES", styles['Heading1']))
    story.append(Paragraph("3.1 Each Borrower represents and warrants that all information provided is true and correct.", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Section 6: Covenants (Important for extraction)
    story.append(Paragraph("6. COVENANTS", styles['Heading1']))
    story.append(Paragraph("6.1 Financial Covenants. The Borrower shall maintain:", styles['Normal']))
    story.append(Paragraph("(a) A Net Leverage Ratio not exceeding 4.0x", styles['Normal']))
    story.append(Paragraph("(b) An Interest Coverage Ratio of at least 2.5x", styles['Normal']))
    story.append(Paragraph("6.2 Testing. Financial covenants shall be tested quarterly.", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Section 7: Reporting Obligations (Important for extraction)
    story.append(Paragraph("7. REPORTING OBLIGATIONS", styles['Heading1']))
    story.append(Paragraph("7.1 Financial Statements. The Borrower shall deliver audited annual financial statements within 120 days after the end of each fiscal year.", styles['Normal']))
    story.append(Paragraph("7.2 Compliance Certificate. The Borrower shall deliver a compliance certificate within 45 days after each quarter end.", styles['Normal']))
    story.append(Paragraph("7.3 Other Reports. The Borrower shall provide such other reports as the Administrative Agent may reasonably request.", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Section 8: Events of Default
    story.append(Paragraph("8. EVENTS OF DEFAULT", styles['Heading1']))
    story.append(Paragraph("8.1 Payment Default. Failure to pay any principal or interest when due.", styles['Normal']))
    story.append(Paragraph("8.2 Covenant Breach. Failure to comply with any covenant, with a 30-day cure period for non-payment defaults.", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Section 9: Assignment (Important for transferability)
    story.append(Paragraph("9. ASSIGNMENT", styles['Heading1']))
    story.append(Paragraph("9.1 Assignment by Lenders. No Lender may assign its rights hereunder without the prior written consent of the Borrower, such consent not to be unreasonably withheld.", styles['Normal']))
    story.append(Paragraph("9.2 Transfer Restrictions. Any transfer or assignment shall comply with applicable sanctions and OFAC requirements.", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Section 10: Governing Law (Critical for extraction)
    story.append(Paragraph("10. GOVERNING LAW", styles['Heading1']))
    story.append(Paragraph("10.1 This Agreement and the other Loan Documents shall be governed by, and construed in accordance with, the law of the State of New York.", styles['Normal']))
    story.append(Paragraph("10.2 Jurisdiction. The parties submit to the exclusive jurisdiction of the courts of New York.", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Section 11: Miscellaneous
    story.append(Paragraph("11. MISCELLANEOUS", styles['Heading1']))
    story.append(Paragraph("11.1 Entire Agreement. This Agreement constitutes the entire agreement between the parties.", styles['Normal']))
    story.append(Paragraph("11.2 Amendments. This Agreement may only be amended by written agreement of all parties.", styles['Normal']))
    
    doc.build(story)
    print(f"✅ Created test PDF: {filename}")
    print(f"📄 Upload this file to test the LoanTwin OS app!")
    return filename

if __name__ == "__main__":
    create_test_loan_pdf()


