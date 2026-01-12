"""
Memos Router
Generates exportable PDF memos for transfer and compliance.
"""
import json
from io import BytesIO
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from sqlmodel import Session, select
from ..db import engine
from ..models.tables import Loan, DecisionObject, Obligation, TradeCheck
from ..utils.feature_flags import check_feature_flag
from datetime import date, timedelta
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT

router = APIRouter(tags=["memos"])

def generate_transfer_memo(loan_id: int, session: Session) -> BytesIO:
    """Generate Transfer Memo PDF."""
    loan = session.get(Loan, loan_id)
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    # Get transfer decision
    transfer_decision = session.exec(
        select(DecisionObject).where(
            DecisionObject.loan_id == loan_id,
            DecisionObject.decision_type == "TRANSFER_DUE_DILIGENCE"
        )
    ).first()
    
    # Get trade checks
    trade_checks = session.exec(select(TradeCheck).where(TradeCheck.loan_id == loan_id)).all()
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    story.append(Paragraph("Secondary Loan Transfer Due Diligence Memo", title_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Loan Info
    story.append(Paragraph(f"<b>Loan:</b> {loan.name}", styles['Normal']))
    story.append(Paragraph(f"<b>Loan ID:</b> {loan.id}", styles['Normal']))
    story.append(Paragraph(f"<b>Date:</b> {date.today().strftime('%B %d, %Y')}", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Trade-Ready Score
    if transfer_decision:
        score = transfer_decision.trade_ready_score or 0
        risk_level = transfer_decision.risk_level
        story.append(Paragraph("<b>Trade-Ready Assessment</b>", styles['Heading2']))
        story.append(Paragraph(f"<b>Score:</b> {score}/100", styles['Normal']))
        story.append(Paragraph(f"<b>Risk Level:</b> {risk_level}", styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Blocking Issues
        blocking_issues = json.loads(transfer_decision.blocking_issues or "[]")
        if blocking_issues:
            story.append(Paragraph("<b>Blocking Issues:</b>", styles['Heading3']))
            for issue in blocking_issues:
                story.append(Paragraph(f"• {issue}", styles['Normal']))
            story.append(Spacer(1, 0.2*inch))
        
        # Recommended Actions
        recommended = json.loads(transfer_decision.recommended_actions or "[]")
        if recommended:
            story.append(Paragraph("<b>Recommended Actions:</b>", styles['Heading3']))
            for action in recommended:
                story.append(Paragraph(f"• {action}", styles['Normal']))
            story.append(Spacer(1, 0.2*inch))
        
        # Evidence
        evidence = json.loads(transfer_decision.evidence or "[]")
        if evidence:
            story.append(Paragraph("<b>Evidence Citations:</b>", styles['Heading3']))
            for ev in evidence[:5]:  # Limit to 5
                story.append(Paragraph(f"• {ev.get('term', 'N/A')} (Page {ev.get('page', 'N/A')})", styles['Normal']))
            story.append(Spacer(1, 0.2*inch))
    
    # Trade Checks Summary
    if trade_checks:
        story.append(Paragraph("<b>Due Diligence Checklist Summary</b>", styles['Heading2']))
        data = [["Category", "Item", "Risk Level"]]
        for tc in trade_checks:
            data.append([tc.category, tc.item, tc.risk_level])
        
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(table)
    
    doc.build(story)
    buffer.seek(0)
    return buffer

def generate_compliance_snapshot(loan_id: int, session: Session) -> BytesIO:
    """Generate Compliance Snapshot PDF."""
    loan = session.get(Loan, loan_id)
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    # Get obligations due in next 90 days
    today = date.today()
    obligations = session.exec(
        select(Obligation).where(Obligation.loan_id == loan_id)
    ).all()
    upcoming = [o for o in obligations if o.due_date and today <= o.due_date <= today + timedelta(days=90)]
    
    # Get covenant status
    covenant_decisions = session.exec(
        select(DecisionObject).where(
            DecisionObject.loan_id == loan_id,
            DecisionObject.decision_type == "COVENANT_MONITORING"
        )
    ).all()
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#059669'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    story.append(Paragraph("Compliance Snapshot", title_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Loan Info
    story.append(Paragraph(f"<b>Loan:</b> {loan.name}", styles['Normal']))
    story.append(Paragraph(f"<b>Loan ID:</b> {loan.id}", styles['Normal']))
    story.append(Paragraph(f"<b>Report Date:</b> {date.today().strftime('%B %d, %Y')}", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Obligations Due Next 90 Days
    story.append(Paragraph("<b>Obligations Due Next 90 Days</b>", styles['Heading2']))
    if upcoming:
        data = [["Due Date", "Title", "Status", "Role"]]
        for ob in sorted(upcoming, key=lambda x: x.due_date or date.max):
            data.append([
                ob.due_date.strftime('%Y-%m-%d') if ob.due_date else 'TBD',
                ob.title,
                ob.status,
                ob.role
            ])
        
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(table)
    else:
        story.append(Paragraph("No obligations due in the next 90 days.", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Covenant Status
    story.append(Paragraph("<b>Covenant Status Summary</b>", styles['Heading2']))
    if covenant_decisions:
        for decision in covenant_decisions:
            story.append(Paragraph(f"<b>Risk Level:</b> {decision.risk_level}", styles['Normal']))
            recommended = json.loads(decision.recommended_actions or "[]")
            if recommended:
                story.append(Paragraph("<b>Recommendations:</b>", styles['Heading3']))
                for action in recommended:
                    story.append(Paragraph(f"• {action}", styles['Normal']))
    else:
        story.append(Paragraph("No covenant monitoring data available.", styles['Normal']))
    
    # Recent Changes (placeholder)
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph("<b>Recent Changes</b>", styles['Heading2']))
    story.append(Paragraph("No recent changes recorded.", styles['Normal']))
    
    doc.build(story)
    buffer.seek(0)
    return buffer

@router.get("/loans/{loan_id}/memos/transfer")
def get_transfer_memo(loan_id: int):
    """Generate and download Transfer Memo PDF."""
    if not check_feature_flag("memos"):
        raise HTTPException(status_code=403, detail="Memos feature is not enabled")
    
    with Session(engine) as session:
        buffer = generate_transfer_memo(loan_id, session)
        return Response(
            content=buffer.read(),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=transfer_memo_loan_{loan_id}.pdf"
            }
        )

@router.get("/loans/{loan_id}/memos/compliance")
def get_compliance_snapshot(loan_id: int):
    """Generate and download Compliance Snapshot PDF."""
    if not check_feature_flag("memos"):
        raise HTTPException(status_code=403, detail="Memos feature is not enabled")
    
    with Session(engine) as session:
        buffer = generate_compliance_snapshot(loan_id, session)
        return Response(
            content=buffer.read(),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=compliance_snapshot_loan_{loan_id}.pdf"
            }
        )


