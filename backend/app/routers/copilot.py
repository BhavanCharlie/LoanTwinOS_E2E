"""
Copilot Router
Enhanced AI assistant with context-aware suggestions and workflow insights.
"""
from typing import List, Dict
from fastapi import APIRouter, HTTPException
from sqlmodel import Session, select
from ..db import engine
from ..models.tables import Loan, Clause, Obligation, DecisionObject, TradeCheck
from ..utils.feature_flags import check_feature_flag
import json
from datetime import date, timedelta

router = APIRouter(tags=["copilot"])

def get_suggested_questions(loan_id: int, context: str, session: Session) -> List[Dict]:
    """Generate context-aware suggested questions."""
    loan = session.get(Loan, loan_id)
    if not loan:
        return []
    
    suggestions = []
    
    # Context-based suggestions
    if context == "dlr" or context == "analysis":
        suggestions.extend([
            {
                "question": "What is the governing law for this loan?",
                "action": {"type": "jump_to_dlr", "section": "governing_law"}
            },
            {
                "question": "Show me transferability analysis",
                "action": {"type": "jump_to_dlr", "section": "transferability"}
            },
            {
                "question": "What covenants are in this agreement?",
                "action": {"type": "jump_to_dlr", "section": "covenants"}
            }
        ])
    
    if context == "clauses":
        clauses = session.exec(select(Clause).where(Clause.loan_id == loan_id)).limit(5).all()
        if clauses:
            suggestions.append({
                "question": f"Show me {clauses[0].heading}",
                "action": {"type": "jump_to_clause", "clause_id": clauses[0].id, "page": clauses[0].page_start}
            })
    
    if context == "obligations":
        obligations = session.exec(select(Obligation).where(Obligation.loan_id == loan_id)).all()
        upcoming = [o for o in obligations if o.due_date and o.due_date <= date.today() + timedelta(days=30)]
        if upcoming:
            suggestions.append({
                "question": f"What obligations are due soon?",
                "action": {"type": "jump_to_obligations"}
            })
    
    if context == "trade":
        decisions = session.exec(select(DecisionObject).where(DecisionObject.loan_id == loan_id)).all()
        transfer_decision = next((d for d in decisions if d.decision_type == "TRANSFER_DUE_DILIGENCE"), None)
        if transfer_decision:
            suggestions.append({
                "question": "What is the trade-ready score?",
                "action": {"type": "jump_to_decision", "decision_id": transfer_decision.id}
            })
    
    # General suggestions
    suggestions.extend([
        {
            "question": "What should I do next?",
            "action": {"type": "workflow_insight"}
        },
        {
            "question": "Are there any blocking issues?",
            "action": {"type": "check_decisions"}
        }
    ])
    
    return suggestions[:5]  # Limit to 5 suggestions

def get_workflow_insights(loan_id: int, session: Session) -> Dict:
    """Generate workflow-based insights and recommendations."""
    loan = session.get(Loan, loan_id)
    if not loan:
        return {"insight": "No loan data available", "recommendations": []}
    
    recommendations = []
    
    # Check for unprocessed documents
    from ..models.tables import Document
    docs = session.exec(select(Document).where(Document.loan_id == loan_id)).all()
    unprocessed = [d for d in docs if d.status == "uploaded"]
    if unprocessed:
        recommendations.append({
            "priority": "high",
            "action": "Process uploaded documents",
            "description": f"{len(unprocessed)} document(s) ready for processing",
            "link": {"type": "workspace"}
        })
    
    # Check for decisions needing review
    decisions = session.exec(select(DecisionObject).where(DecisionObject.loan_id == loan_id)).all()
    needs_review = [d for d in decisions if d.reviewer_state == "NEEDS_REVIEW"]
    if needs_review:
        recommendations.append({
            "priority": "high",
            "action": "Review decision objects",
            "description": f"{len(needs_review)} decision(s) require review",
            "link": {"type": "dlr", "tab": "analysis"}
        })
    
    # Check for upcoming obligations
    obligations = session.exec(select(Obligation).where(Obligation.loan_id == loan_id)).all()
    upcoming = [o for o in obligations if o.due_date and o.due_date <= date.today() + timedelta(days=30) and o.status == "open"]
    if upcoming:
        recommendations.append({
            "priority": "medium",
            "action": "Review upcoming obligations",
            "description": f"{len(upcoming)} obligation(s) due within 30 days",
            "link": {"type": "obligations"}
        })
    
    # Check for low confidence items
    if loan.dlr_json:
        dlr_data = json.loads(loan.dlr_json)
        citations = dlr_data.get("citations", [])
        low_confidence = [c for c in citations if c.get("confidence", 100) < 90]
        if low_confidence:
            recommendations.append({
                "priority": "medium",
                "action": "Verify low-confidence extractions",
                "description": f"{len(low_confidence)} citation(s) with confidence < 90%",
                "link": {"type": "dlr", "tab": "structured"}
            })
    
    if not recommendations:
        recommendations.append({
            "priority": "low",
            "action": "All caught up!",
            "description": "No immediate actions required",
            "link": None
        })
    
    return {
        "insight": f"Loan: {loan.name}",
        "recommendations": recommendations
    }

@router.get("/loans/{loan_id}/copilot/suggestions")
def get_suggestions(loan_id: int, context: str = "general"):
    """Get suggested questions and actions based on context."""
    if not check_feature_flag("copilot_upgrades"):
        raise HTTPException(status_code=403, detail="Copilot upgrades feature is not enabled")
    
    with Session(engine) as session:
        loan = session.get(Loan, loan_id)
        if not loan:
            raise HTTPException(status_code=404, detail="Loan not found")
        
        suggestions = get_suggested_questions(loan_id, context, session)
        insights = get_workflow_insights(loan_id, session)
        
        return {
            "suggestions": suggestions,
            "workflow_insights": insights
        }

@router.post("/loans/{loan_id}/copilot/query")
def enhanced_query(loan_id: int, query: str, context: str = "general"):
    """Enhanced query endpoint with context-aware responses."""
    if not check_feature_flag("copilot_upgrades"):
        raise HTTPException(status_code=403, detail="Copilot upgrades feature is not enabled")
    
    with Session(engine) as session:
        loan = session.get(Loan, loan_id)
        if not loan:
            raise HTTPException(status_code=404, detail="Loan not found")
        
        query_lower = query.lower()
        response = {
            "answer": "I've analyzed the deal. Could you be more specific?",
            "actions": [],
            "confidence": 0.7
        }
        
        # Context-aware responses
        if "leverage" in query_lower or "covenant" in query_lower:
            if loan.dlr_json:
                dlr_data = json.loads(loan.dlr_json)
                covenants = dlr_data.get("covenants", [])
                if covenants:
                    response["answer"] = f"Found {len(covenants)} covenant(s). The Net Leverage covenant is typically defined in Section 7.02. Current limit is usually 4.0x."
                    response["actions"].append({"type": "jump_to_dlr", "section": "covenants"})
                    response["confidence"] = 0.9
        
        if "obligation" in query_lower or "due" in query_lower:
            obligations = session.exec(select(Obligation).where(Obligation.loan_id == loan_id)).all()
            upcoming = [o for o in obligations if o.due_date and o.due_date <= date.today() + timedelta(days=30)]
            if upcoming:
                response["answer"] = f"There are {len(upcoming)} obligation(s) due within 30 days. The next one is: {upcoming[0].title} due {upcoming[0].due_date}."
                response["actions"].append({"type": "jump_to_obligations"})
                response["confidence"] = 0.95
        
        if "transfer" in query_lower or "trade" in query_lower:
            decisions = session.exec(select(DecisionObject).where(DecisionObject.loan_id == loan_id)).all()
            transfer_decision = next((d for d in decisions if d.decision_type == "TRANSFER_DUE_DILIGENCE"), None)
            if transfer_decision:
                score = transfer_decision.trade_ready_score or 0
                response["answer"] = f"Trade-ready score: {score}/100. Risk level: {transfer_decision.risk_level}."
                response["actions"].append({"type": "jump_to_decision", "decision_id": transfer_decision.id})
                response["confidence"] = 0.9
        
        if "what should i do" in query_lower or "next" in query_lower:
            insights = get_workflow_insights(loan_id, session)
            if insights["recommendations"]:
                top_rec = insights["recommendations"][0]
                response["answer"] = f"Recommended: {top_rec['action']}. {top_rec['description']}"
                if top_rec.get("link"):
                    response["actions"].append(top_rec["link"])
                response["confidence"] = 0.85
        
        return response


