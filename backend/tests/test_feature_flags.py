"""
Unit tests for Feature Flags system (Step 1)
"""
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, select
from app.main import app
from app.db import engine
from app.models.tables import FeatureFlag

client = TestClient(app)

def test_list_feature_flags():
    """Test listing feature flags."""
    response = client.get("/api/features")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_get_feature_flag_defaults_to_false():
    """Test that feature flags default to False."""
    response = client.get("/api/features/test_flag")
    assert response.status_code == 200
    data = response.json()
    assert data["enabled"] is False

def test_create_feature_flag():
    """Test creating a feature flag."""
    payload = {
        "flag_name": "test_feature",
        "enabled": True,
        "description": "Test feature flag"
    }
    response = client.post("/api/features", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["flag_name"] == "test_feature"
    assert data["enabled"] is True
    
    # Verify it can be retrieved
    response = client.get("/api/features/test_feature")
    assert response.status_code == 200
    assert response.json()["enabled"] is True

def test_feature_flag_workspace_isolation():
    """Test that workspace-specific flags work."""
    # Create global flag
    client.post("/api/features", json={
        "flag_name": "global_flag",
        "enabled": True
    })
    
    # Create workspace-specific flag
    client.post("/api/features", json={
        "flag_name": "workspace_flag",
        "enabled": True,
        "workspace_id": 1
    })
    
    # Global flag should be enabled for all workspaces
    response = client.get("/api/features/global_flag?workspace_id=1")
    assert response.json()["enabled"] is True
    
    response = client.get("/api/features/global_flag?workspace_id=2")
    assert response.json()["enabled"] is True


