"""
Verification Router
Manages human-in-the-loop verification with confidence scoring and review workflows.
"""
import json
from typing import List, Dict
from fastapi import APIRouter, HTTPException
from sqlmodel import Session, select
from ..db import engine
from ..models.tables import VerificationReview, Loan, Clause, Obligation, DecisionObject, Document
from ..models.schemas import VerificationReviewOut, VerificationReviewCreate, ConfidenceHeatmapItem
from ..utils.feature_flags import check_feature_flag
from datetime import date, timedelta

router = APIRouter(tags=["verification"])

def should_require_review(confidence: float, entity_type: str, loan_id: int, session: Session) -> bool:
    """
    Determine if an entity requires review based on confidence and context.
    Auto-marks as NEEDS_REVIEW when:
    - confidence < 0.90 OR
    - decision_type is TRANSFER_DUE_DILIGENCE and blocking issues exist OR
    - obligations have overdue within 30 days
    """
    if confidence < 0.90:
        return True
    
    if entity_type == "DECISION":
        decision = session.get(DecisionObject, entity_type)  # Note: entity_id would be decision_id
        if decision and decision.decision_type == "TRANSFER_DUE_DILIGENCE":
            blocking_issues = json.loads(decision.blocking_issues or "[]")
            if blocking_issues:
                return True
    
    if entity_type == "OBLIGATION":
        obligation = session.get(Obligation, entity_type)  # Note: entity_id would be obligation_id
        if obligation:
            today = date.today()
            if obligation.due_date and obligation.due_date <= today + timedelta(days=30):
                return True
    
    return False

@router.get("/loans/{loan_id}/verification/status")
def get_verification_status(loan_id: int):
    """Get overall verification status for a loan."""
    if not check_feature_flag("verification_upgrades"):
        raise HTTPException(status_code=403, detail="Verification upgrades feature is not enabled")
    
    with Session(engine) as session:
        loan = session.get(Loan, loan_id)
        if not loan:
            raise HTTPException(status_code=404, detail="Loan not found")
        
        reviews = session.exec(
            select(VerificationReview).where(VerificationReview.loan_id == loan_id)
        ).all()
        
        verified_count = sum(1 for r in reviews if r.review_status == "VERIFIED")
        needs_correction_count = sum(1 for r in reviews if r.review_status == "NEEDS_CORRECTION")
        pending_count = sum(1 for r in reviews if r.review_status == "PENDING")
        
        return {
            "total_reviews": len(reviews),
            "verified": verified_count,
            "needs_correction": needs_correction_count,
            "pending": pending_count,
            "completion_rate": (verified_count / len(reviews) * 100) if reviews else 0
        }

@router.get("/loans/{loan_id}/verification/heatmap", response_model=List[ConfidenceHeatmapItem])
def get_confidence_heatmap(loan_id: int):
    """Get confidence heatmap for all extractable entities."""
    if not check_feature_flag("verification_upgrades"):
        raise HTTPException(status_code=403, detail="Verification upgrades feature is not enabled")
    
    with Session(engine) as session:
        loan = session.get(Loan, loan_id)
        if not loan:
            raise HTTPException(status_code=404, detail="Loan not found")
        
        heatmap_items = []
        
        # Get clauses with confidence from DLR citations
        clauses = session.exec(select(Clause).where(Clause.loan_id == loan_id)).all()
        if loan.dlr_json:
            dlr_data = json.loads(loan.dlr_json)
            citations = dlr_data.get("citations", [])
            citation_map = {c.get("clause", ""): c.get("confidence", 0.85) / 100.0 for c in citations}
            
            for clause in clauses[:50]:  # Limit to 50 for performance
                confidence = citation_map.get(clause.heading, 0.85)
                heatmap_items.append(ConfidenceHeatmapItem(
                    entity_type="CLAUSE",
                    entity_id=clause.id,
                    entity_name=clause.heading[:50] + "..." if len(clause.heading) > 50 else clause.heading,
                    confidence=confidence,
                    needs_review=confidence < 0.90,
                    page_number=clause.page_start
                ))
        
        # Get obligations
        obligations = session.exec(select(Obligation).where(Obligation.loan_id == loan_id)).all()
        for obligation in obligations:
            # Use default confidence for obligations
            confidence = 0.88
            today = date.today()
            needs_review = confidence < 0.90 or (
                obligation.due_date and obligation.due_date <= today + timedelta(days=30)
            )
            heatmap_items.append(ConfidenceHeatmapItem(
                entity_type="OBLIGATION",
                entity_id=obligation.id,
                entity_name=obligation.title,
                confidence=confidence,
                needs_review=needs_review,
                page_number=None
            ))
        
        # Get decisions
        decisions = session.exec(select(DecisionObject).where(DecisionObject.loan_id == loan_id)).all()
        for decision in decisions:
            blocking_issues = json.loads(decision.blocking_issues or "[]")
            needs_review = decision.ai_confidence < 0.90 or (
                decision.decision_type == "TRANSFER_DUE_DILIGENCE" and len(blocking_issues) > 0
            )
            heatmap_items.append(ConfidenceHeatmapItem(
                entity_type="DECISION",
                entity_id=decision.id,
                entity_name=decision.decision_type.replace("_", " "),
                confidence=decision.ai_confidence,
                needs_review=needs_review,
                page_number=None
            ))
        
        return heatmap_items

@router.post("/loans/{loan_id}/verification/review", response_model=VerificationReviewOut)
def submit_review(loan_id: int, payload: VerificationReviewCreate):
    """Submit a verification review."""
    if not check_feature_flag("verification_upgrades"):
        raise HTTPException(status_code=403, detail="Verification upgrades feature is not enabled")
    
    with Session(engine) as session:
        loan = session.get(Loan, loan_id)
        if not loan:
            raise HTTPException(status_code=404, detail="Loan not found")
        
        # Check if review already exists
        existing = session.exec(
            select(VerificationReview).where(
                VerificationReview.loan_id == loan_id,
                VerificationReview.entity_type == payload.entity_type,
                VerificationReview.entity_id == payload.entity_id,
                VerificationReview.reviewer_user_id == payload.reviewer_user_id
            )
        ).first()
        
        if existing:
            # Update existing review
            existing.review_status = payload.review_status
            existing.review_comment = payload.review_comment
            session.add(existing)
            session.commit()
            session.refresh(existing)
            return VerificationReviewOut.model_validate(existing)
        else:
            # Create new review
            review = VerificationReview(
                loan_id=loan_id,
                entity_type=payload.entity_type,
                entity_id=payload.entity_id,
                reviewer_user_id=payload.reviewer_user_id,
                review_status=payload.review_status,
                review_comment=payload.review_comment
            )
            session.add(review)
            session.commit()
            session.refresh(review)
            return VerificationReviewOut.model_validate(review)

@router.get("/loans/{loan_id}/verification/reviews", response_model=List[VerificationReviewOut])
def list_reviews(loan_id: int, entity_type: str | None = None):
    """List all verification reviews for a loan."""
    if not check_feature_flag("verification_upgrades"):
        raise HTTPException(status_code=403, detail="Verification upgrades feature is not enabled")
    
    with Session(engine) as session:
        loan = session.get(Loan, loan_id)
        if not loan:
            raise HTTPException(status_code=404, detail="Loan not found")
        
        query = select(VerificationReview).where(VerificationReview.loan_id == loan_id)
        if entity_type:
            query = query.where(VerificationReview.entity_type == entity_type)
        
        reviews = session.exec(query).all()
        return [VerificationReviewOut.model_validate(r) for r in reviews]


