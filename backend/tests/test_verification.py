"""
Unit tests for Verification Upgrades (Step 3)
"""
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session
from app.main import app
from app.db import engine, init_db
from app.models.tables import VerificationReview, Loan, Clause

client = TestClient(app)

@pytest.fixture
def setup_test_loan():
    """Create a test loan."""
    init_db()
    with Session(engine) as session:
        loan = Loan(name="Test Loan")
        session.add(loan)
        session.commit()
        session.refresh(loan)
        yield loan.id

def test_verification_requires_feature_flag():
    """Test that verification requires feature flag."""
    response = client.get("/api/loans/1/verification/status")
    assert response.status_code == 403

def test_get_verification_status(setup_test_loan):
    """Test getting verification status."""
    loan_id = setup_test_loan
    
    # Enable feature flag
    client.post("/api/features", json={
        "flag_name": "verification_upgrades",
        "enabled": True
    })
    
    response = client.get(f"/api/loans/{loan_id}/verification/status")
    assert response.status_code == 200
    data = response.json()
    assert "total_reviews" in data
    assert "verified" in data
    assert "completion_rate" in data

def test_get_confidence_heatmap(setup_test_loan):
    """Test getting confidence heatmap."""
    loan_id = setup_test_loan
    
    # Enable feature flag
    client.post("/api/features", json={
        "flag_name": "verification_upgrades",
        "enabled": True
    })
    
    response = client.get(f"/api/loans/{loan_id}/verification/heatmap")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

def test_submit_verification_review(setup_test_loan):
    """Test submitting a verification review."""
    loan_id = setup_test_loan
    
    # Enable feature flag
    client.post("/api/features", json={
        "flag_name": "verification_upgrades",
        "enabled": True
    })
    
    payload = {
        "entity_type": "CLAUSE",
        "entity_id": 1,
        "reviewer_user_id": 1,
        "review_status": "VERIFIED",
        "review_comment": "Looks good"
    }
    
    response = client.post(f"/api/loans/{loan_id}/verification/review", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["review_status"] == "VERIFIED"
    assert data["reviewer_user_id"] == 1


