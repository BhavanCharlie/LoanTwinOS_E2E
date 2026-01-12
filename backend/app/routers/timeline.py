"""
Timeline Router
Manages chronological timeline of loan events.
"""
import json
from typing import List
from fastapi import APIRouter, HTTPException
from sqlmodel import Session, select
from ..db import engine
from ..models.tables import TimelineEvent, Loan, Obligation, DecisionObject, Document
from ..models.schemas import TimelineEventOut, TimelineEventCreate
from ..utils.feature_flags import check_feature_flag
from datetime import date, datetime, timedelta

router = APIRouter(tags=["timeline"])

def generate_initial_timeline(loan_id: int, session: Session) -> List[TimelineEvent]:
    """Generate initial timeline events from existing loan data."""
    loan = session.get(Loan, loan_id)
    if not loan:
        return []
    
    events = []
    
    # Agreement signed event
    if loan.closing_date:
        events.append(TimelineEvent(
            loan_id=loan_id,
            event_type="AGREEMENT_SIGNED",
            event_date=loan.closing_date,
            title="Credit Agreement Executed",
            description=f"Credit Agreement '{loan.name}' was executed and closed.",
            related_entities=json.dumps({"doc_id": None}),
            severity="INFO"
        ))
    
    # Obligation due events
    obligations = session.exec(select(Obligation).where(Obligation.loan_id == loan_id)).all()
    for obligation in obligations:
        if obligation.due_date:
            events.append(TimelineEvent(
                loan_id=loan_id,
                event_type="OBLIGATION_DUE",
                event_date=obligation.due_date,
                title=f"Obligation Due: {obligation.title}",
                description=obligation.details[:200] + "..." if len(obligation.details) > 200 else obligation.details,
                related_entities=json.dumps({"obligation_id": obligation.id}),
                severity="WARN" if obligation.status == "open" else "INFO"
            ))
    
    # Decision events
    decisions = session.exec(select(DecisionObject).where(DecisionObject.loan_id == loan_id)).all()
    for decision in decisions:
        if decision.reviewer_state == "NEEDS_REVIEW":
            events.append(TimelineEvent(
                loan_id=loan_id,
                event_type="NOTE",
                event_date=date.today(),
                title=f"Decision Requires Review: {decision.decision_type}",
                description=f"Risk level: {decision.risk_level}. Review required.",
                related_entities=json.dumps({"decision_id": decision.id}),
                severity="WARN" if decision.risk_level == "HIGH" else "INFO"
            ))
    
    return events

@router.get("/loans/{loan_id}/timeline", response_model=List[TimelineEventOut])
def get_timeline(loan_id: int, auto_generate: bool = True):
    """Get timeline events for a loan."""
    if not check_feature_flag("timeline"):
        raise HTTPException(status_code=403, detail="Timeline feature is not enabled")
    
    with Session(engine) as session:
        loan = session.get(Loan, loan_id)
        if not loan:
            raise HTTPException(status_code=404, detail="Loan not found")
        
        # Get existing events
        events = session.exec(
            select(TimelineEvent).where(TimelineEvent.loan_id == loan_id)
            .order_by(TimelineEvent.event_date, TimelineEvent.created_at)
        ).all()
        
        # Auto-generate if no events exist and auto_generate is True
        if not events and auto_generate:
            new_events = generate_initial_timeline(loan_id, session)
            for event in new_events:
                session.add(event)
            session.commit()
            for event in new_events:
                session.refresh(event)
            events = new_events
        
        result = []
        for event in events:
            e_dict = event.model_dump()
            e_dict["related_entities"] = json.loads(event.related_entities or "{}")
            result.append(TimelineEventOut(**e_dict))
        
        return result

@router.post("/loans/{loan_id}/timeline", response_model=TimelineEventOut)
def create_timeline_event(loan_id: int, payload: TimelineEventCreate):
    """Create a manual timeline event."""
    if not check_feature_flag("timeline"):
        raise HTTPException(status_code=403, detail="Timeline feature is not enabled")
    
    with Session(engine) as session:
        loan = session.get(Loan, loan_id)
        if not loan:
            raise HTTPException(status_code=404, detail="Loan not found")
        
        event = TimelineEvent(
            loan_id=loan_id,
            event_type=payload.event_type,
            event_date=payload.event_date,
            title=payload.title,
            description=payload.description,
            related_entities=json.dumps(payload.related_entities or {}),
            severity=payload.severity
        )
        session.add(event)
        session.commit()
        session.refresh(event)
        
        e_dict = event.model_dump()
        e_dict["related_entities"] = json.loads(event.related_entities or "{}")
        return TimelineEventOut(**e_dict)

@router.get("/loans/{loan_id}/timeline/export")
def export_timeline(loan_id: int):
    """Export timeline as JSON."""
    if not check_feature_flag("timeline"):
        raise HTTPException(status_code=403, detail="Timeline feature is not enabled")
    
    with Session(engine) as session:
        loan = session.get(Loan, loan_id)
        if not loan:
            raise HTTPException(status_code=404, detail="Loan not found")
        
        events = session.exec(
            select(TimelineEvent).where(TimelineEvent.loan_id == loan_id)
            .order_by(TimelineEvent.event_date, TimelineEvent.created_at)
        ).all()
        
        result = []
        for event in events:
            e_dict = event.model_dump()
            e_dict["related_entities"] = json.loads(event.related_entities or "{}")
            result.append(e_dict)
        
        return {
            "loan_id": loan_id,
            "loan_name": loan.name,
            "exported_at": datetime.utcnow().isoformat(),
            "events": result
        }


