"""
Unit tests for Decision Objects (Step 2)
"""
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, select
from app.main import app
from app.db import engine, init_db
from app.models.tables import DecisionObject, Loan, TradeCheck, Obligation
from app.routers.decisions import generate_transfer_due_diligence, generate_covenant_monitoring, generate_obligation_monitoring
from datetime import date, timedelta

client = TestClient(app)

@pytest.fixture
def setup_test_loan():
    """Create a test loan with sample data."""
    init_db()
    with Session(engine) as session:
        # Create loan
        loan = Loan(name="Test Loan", closing_date=date.today())
        session.add(loan)
        session.commit()
        session.refresh(loan)
        
        # Add trade checks
        session.add(TradeCheck(
            loan_id=loan.id,
            category="Transferability",
            item="Consent required",
            risk_level="high",
            rationale="Test"
        ))
        session.add(TradeCheck(
            loan_id=loan.id,
            category="Sanctions",
            item="Sanctions check",
            risk_level="med",
            rationale="Test"
        ))
        
        # Add obligation
        session.add(Obligation(
            loan_id=loan.id,
            role="Borrower",
            title="Financial Statements",
            details="Test",
            due_hint="120 days",
            due_date=date.today() + timedelta(days=10),
            status="open"
        ))
        
        session.commit()
        yield loan.id
        # Cleanup
        session.delete(loan)
        session.commit()

def test_generate_decisions_requires_feature_flag():
    """Test that decisions require feature flag."""
    response = client.post("/api/loans/1/decisions/generate")
    assert response.status_code == 403

def test_generate_decisions_with_flag(setup_test_loan):
    """Test generating decisions when feature is enabled."""
    loan_id = setup_test_loan
    
    # Enable feature flag
    client.post("/api/features", json={
        "flag_name": "decisions",
        "enabled": True
    })
    
    response = client.post(f"/api/loans/{loan_id}/decisions/generate")
    assert response.status_code == 200
    data = response.json()
    assert data["generated"] == 3  # Transfer, Covenant, Obligation
    assert len(data["decisions"]) == 3

def test_list_decisions(setup_test_loan):
    """Test listing decisions."""
    loan_id = setup_test_loan
    
    # Enable feature flag
    client.post("/api/features", json={
        "flag_name": "decisions",
        "enabled": True
    })
    
    # Generate decisions first
    client.post(f"/api/loans/{loan_id}/decisions/generate")
    
    # List decisions
    response = client.get(f"/api/loans/{loan_id}/decisions")
    assert response.status_code == 200
    decisions = response.json()
    assert len(decisions) == 3
    assert all(d["loan_id"] == loan_id for d in decisions)

def test_transfer_due_diligence_generation(setup_test_loan):
    """Test transfer due diligence generation logic."""
    loan_id = setup_test_loan
    
    with Session(engine) as session:
        result = generate_transfer_due_diligence(loan_id, session)
        assert "risk_level" in result
        assert "trade_ready_score" in result
        assert "blocking_issues" in result
        assert "recommended_actions" in result
        assert result["risk_level"] in ["LOW", "MEDIUM", "HIGH"]

def test_obligation_monitoring_generation(setup_test_loan):
    """Test obligation monitoring generation logic."""
    loan_id = setup_test_loan
    
    with Session(engine) as session:
        result = generate_obligation_monitoring(loan_id, session)
        assert "risk_level" in result
        assert "recommended_actions" in result
        assert result["risk_level"] in ["LOW", "MEDIUM", "HIGH"]


