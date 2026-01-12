"""
Decision Objects Router
Manages decision objects for transfer due diligence, covenant monitoring, and obligation monitoring.
"""
import json
from typing import List
from fastapi import APIRouter, HTTPException, Depends
from sqlmodel import Session, select
from ..db import engine
from ..models.tables import DecisionObject, Loan, TradeCheck, Obligation, Clause
from ..models.schemas import DecisionObjectOut, DecisionObjectCreate, DecisionReviewUpdate, EvidenceItem
from ..utils.feature_flags import check_feature_flag, require_feature_flag

router = APIRouter(tags=["decisions"])

def generate_transfer_due_diligence(loan_id: int, session: Session) -> dict:
    """Generate transfer due diligence decision from existing data."""
    # Get trade checks
    trade_checks = session.exec(select(TradeCheck).where(TradeCheck.loan_id == loan_id)).all()
    
    # Calculate risk level and trade-ready score
    high_risk_count = sum(1 for tc in trade_checks if tc.risk_level.lower() == "high")
    med_risk_count = sum(1 for tc in trade_checks if tc.risk_level.lower() == "med" or tc.risk_level.lower() == "medium")
    
    if high_risk_count > 0:
        risk_level = "HIGH"
        trade_ready_score = max(0, 100 - (high_risk_count * 20) - (med_risk_count * 10))
    elif med_risk_count > 1:
        risk_level = "MEDIUM"
        trade_ready_score = max(30, 100 - (med_risk_count * 15))
    else:
        risk_level = "LOW"
        trade_ready_score = 85
    
    # Collect blocking issues
    blocking_issues = [
        tc.item for tc in trade_checks 
        if tc.risk_level.lower() == "high" and "consent" in tc.item.lower()
    ]
    
    # Collect recommended actions
    recommended_actions = []
    if high_risk_count > 0:
        recommended_actions.append("Obtain written confirmation from borrower for transfer")
    if any("sanctions" in tc.item.lower() for tc in trade_checks):
        recommended_actions.append("Perform OFAC/sanctions screening on transferee")
    recommended_actions.append("Review assignment provisions in Section 10.06")
    
    # Collect evidence from citations
    clauses = session.exec(select(Clause).where(Clause.loan_id == loan_id)).all()
    evidence = []
    for clause in clauses[:5]:  # Top 5 relevant clauses
        if any(keyword in clause.heading.lower() for keyword in ["assign", "transfer", "consent"]):
            evidence.append({
                "term": clause.heading,
                "quote": clause.body[:200] + "..." if len(clause.body) > 200 else clause.body,
                "page": clause.page_start,
                "document_id": clause.source_doc_id,
                "citation_id": clause.id,
                "confidence": 0.92
            })
    
    return {
        "risk_level": risk_level,
        "trade_ready_score": trade_ready_score,
        "blocking_issues": blocking_issues,
        "recommended_actions": recommended_actions,
        "evidence": evidence,
        "ai_confidence": 0.88
    }

def generate_covenant_monitoring(loan_id: int, session: Session) -> dict:
    """Generate covenant monitoring decision."""
    # Get loan to check DLR
    loan = session.get(Loan, loan_id)
    if not loan or not loan.dlr_json:
        return {
            "risk_level": "LOW",
            "blocking_issues": [],
            "recommended_actions": ["Process documents to extract covenant information"],
            "evidence": [],
            "ai_confidence": 0.0
        }
    
    dlr_data = json.loads(loan.dlr_json)
    covenants = dlr_data.get("covenants", [])
    
    if not covenants:
        return {
            "risk_level": "LOW",
            "blocking_issues": [],
            "recommended_actions": ["No covenants detected. Verify document processing."],
            "evidence": [],
            "ai_confidence": 0.5
        }
    
    # Check for high-risk covenant types
    high_risk_keywords = ["leverage", "debt", "coverage"]
    has_high_risk = any(
        any(kw in str(cov).lower() for kw in high_risk_keywords)
        for cov in covenants
    )
    
    risk_level = "MEDIUM" if has_high_risk else "LOW"
    recommended_actions = [
        "Set up quarterly covenant testing calendar",
        "Monitor financial statements for compliance",
        "Establish early warning thresholds"
    ]
    
    return {
        "risk_level": risk_level,
        "blocking_issues": [],
        "recommended_actions": recommended_actions,
        "evidence": [],
        "ai_confidence": 0.85
    }

def generate_obligation_monitoring(loan_id: int, session: Session) -> dict:
    """Generate obligation monitoring decision."""
    from datetime import date, timedelta
    
    obligations = session.exec(select(Obligation).where(Obligation.loan_id == loan_id)).all()
    
    if not obligations:
        return {
            "risk_level": "LOW",
            "blocking_issues": [],
            "recommended_actions": ["No obligations detected. Verify document processing."],
            "evidence": [],
            "ai_confidence": 0.5
        }
    
    # Check for overdue or upcoming obligations
    today = date.today()
    overdue = [o for o in obligations if o.due_date and o.due_date < today and o.status != "complete"]
    upcoming_30d = [
        o for o in obligations 
        if o.due_date and today <= o.due_date <= today + timedelta(days=30) and o.status == "open"
    ]
    
    if overdue:
        risk_level = "HIGH"
        blocking_issues = [f"Overdue: {o.title}" for o in overdue[:3]]
        recommended_actions = [
            "Immediately address overdue obligations",
            "Review cure periods and grace periods",
            "Notify relevant parties"
        ]
    elif upcoming_30d:
        risk_level = "MEDIUM"
        blocking_issues = []
        recommended_actions = [
            f"Prepare for {len(upcoming_30d)} upcoming obligations",
            "Set reminders 7 days before due dates",
            "Assign responsible parties"
        ]
    else:
        risk_level = "LOW"
        blocking_issues = []
        recommended_actions = ["Continue monitoring obligation calendar"]
    
    return {
        "risk_level": risk_level,
        "blocking_issues": blocking_issues,
        "recommended_actions": recommended_actions,
        "evidence": [],
        "ai_confidence": 0.90
    }

@router.post("/loans/{loan_id}/decisions/generate")
def generate_decisions(loan_id: int):
    """Auto-generate decision objects from existing DLR data."""
    if not check_feature_flag("decisions"):
        raise HTTPException(status_code=403, detail="Decisions feature is not enabled")
    
    with Session(engine) as session:
        loan = session.get(Loan, loan_id)
        if not loan:
            raise HTTPException(status_code=404, detail="Loan not found")
        
        decisions = []
        
        # Generate transfer due diligence
        transfer_data = generate_transfer_due_diligence(loan_id, session)
        transfer_decision = DecisionObject(
            loan_id=loan_id,
            decision_type="TRANSFER_DUE_DILIGENCE",
            risk_level=transfer_data["risk_level"],
            trade_ready_score=transfer_data["trade_ready_score"],
            blocking_issues=json.dumps(transfer_data["blocking_issues"]),
            recommended_actions=json.dumps(transfer_data["recommended_actions"]),
            evidence=json.dumps(transfer_data["evidence"]),
            ai_confidence=transfer_data["ai_confidence"],
            reviewer_state="NEEDS_REVIEW" if transfer_data["risk_level"] == "HIGH" else "DRAFT"
        )
        session.add(transfer_decision)
        decisions.append(transfer_decision)
        
        # Generate covenant monitoring
        covenant_data = generate_covenant_monitoring(loan_id, session)
        covenant_decision = DecisionObject(
            loan_id=loan_id,
            decision_type="COVENANT_MONITORING",
            risk_level=covenant_data["risk_level"],
            blocking_issues=json.dumps(covenant_data["blocking_issues"]),
            recommended_actions=json.dumps(covenant_data["recommended_actions"]),
            evidence=json.dumps(covenant_data["evidence"]),
            ai_confidence=covenant_data["ai_confidence"],
            reviewer_state="DRAFT"
        )
        session.add(covenant_decision)
        decisions.append(covenant_decision)
        
        # Generate obligation monitoring
        obligation_data = generate_obligation_monitoring(loan_id, session)
        obligation_decision = DecisionObject(
            loan_id=loan_id,
            decision_type="OBLIGATION_MONITORING",
            risk_level=obligation_data["risk_level"],
            blocking_issues=json.dumps(obligation_data["blocking_issues"]),
            recommended_actions=json.dumps(obligation_data["recommended_actions"]),
            evidence=json.dumps(obligation_data["evidence"]),
            ai_confidence=obligation_data["ai_confidence"],
            reviewer_state="NEEDS_REVIEW" if obligation_data["risk_level"] == "HIGH" else "DRAFT"
        )
        session.add(obligation_decision)
        decisions.append(obligation_decision)
        
        session.commit()
        for d in decisions:
            session.refresh(d)
        
        return {
            "generated": len(decisions),
            "decisions": [DecisionObjectOut.model_validate(d) for d in decisions]
        }

@router.get("/loans/{loan_id}/decisions", response_model=List[DecisionObjectOut])
def list_decisions(loan_id: int):
    """List all decision objects for a loan."""
    if not check_feature_flag("decisions"):
        raise HTTPException(status_code=403, detail="Decisions feature is not enabled")
    
    with Session(engine) as session:
        loan = session.get(Loan, loan_id)
        if not loan:
            raise HTTPException(status_code=404, detail="Loan not found")
        
        decisions = session.exec(
            select(DecisionObject).where(DecisionObject.loan_id == loan_id)
        ).all()
        
        result = []
        for d in decisions:
            # Parse JSON fields
            d_dict = d.model_dump()
            d_dict["blocking_issues"] = json.loads(d.blocking_issues or "[]")
            d_dict["recommended_actions"] = json.loads(d.recommended_actions or "[]")
            d_dict["evidence"] = json.loads(d.evidence or "[]")
            result.append(DecisionObjectOut(**d_dict))
        
        return result

@router.get("/loans/{loan_id}/decisions/{decision_id}", response_model=DecisionObjectOut)
def get_decision(loan_id: int, decision_id: int):
    """Get a specific decision object."""
    if not check_feature_flag("decisions"):
        raise HTTPException(status_code=403, detail="Decisions feature is not enabled")
    
    with Session(engine) as session:
        decision = session.get(DecisionObject, decision_id)
        if not decision or decision.loan_id != loan_id:
            raise HTTPException(status_code=404, detail="Decision not found")
        
        d_dict = decision.model_dump()
        d_dict["blocking_issues"] = json.loads(decision.blocking_issues or "[]")
        d_dict["recommended_actions"] = json.loads(decision.recommended_actions or "[]")
        d_dict["evidence"] = json.loads(decision.evidence or "[]")
        
        return DecisionObjectOut(**d_dict)

@router.put("/loans/{loan_id}/decisions/{decision_id}/review")
def update_decision_review(loan_id: int, decision_id: int, payload: DecisionReviewUpdate):
    """Update decision review status."""
    if not check_feature_flag("decisions"):
        raise HTTPException(status_code=403, detail="Decisions feature is not enabled")
    
    from datetime import datetime
    
    with Session(engine) as session:
        decision = session.get(DecisionObject, decision_id)
        if not decision or decision.loan_id != loan_id:
            raise HTTPException(status_code=404, detail="Decision not found")
        
        decision.reviewer_state = payload.reviewer_state
        decision.reviewer_user_id = payload.reviewer_user_id
        decision.reviewer_name = payload.reviewer_name
        decision.reviewed_at = datetime.utcnow()
        decision.updated_at = datetime.utcnow()
        
        session.add(decision)
        session.commit()
        session.refresh(decision)
        
        d_dict = decision.model_dump()
        d_dict["blocking_issues"] = json.loads(decision.blocking_issues or "[]")
        d_dict["recommended_actions"] = json.loads(decision.recommended_actions or "[]")
        d_dict["evidence"] = json.loads(decision.evidence or "[]")
        
        return DecisionObjectOut(**d_dict)


