"""
Feature Flags Router
Provides feature flag management and checking endpoints.
"""
from fastapi import APIRouter, HTTPException
from sqlmodel import Session, select
from ..db import engine
from ..models.tables import FeatureFlag
from ..models.schemas import FeatureFlagOut, FeatureFlagCreate
import os

router = APIRouter(tags=["features"])

# Environment variable defaults (can override DB)
ENV_FLAGS = {
    "ENABLE_DECISIONS": os.getenv("ENABLE_DECISIONS", "false").lower() == "true",
    "ENABLE_TIMELINE": os.getenv("ENABLE_TIMELINE", "false").lower() == "true",
    "ENABLE_VERIFICATION_UPGRADES": os.getenv("ENABLE_VERIFICATION_UPGRADES", "false").lower() == "true",
    "ENABLE_COPILOT_UPGRADES": os.getenv("ENABLE_COPILOT_UPGRADES", "false").lower() == "true",
    "ENABLE_MEMOS": os.getenv("ENABLE_MEMOS", "false").lower() == "true",
}

def is_feature_enabled(flag_name: str, workspace_id: int | None = None) -> bool:
    """
    Check if a feature flag is enabled.
    First checks environment variables, then database.
    """
    # Check environment variable first
    env_key = f"ENABLE_{flag_name.upper()}"
    if env_key in ENV_FLAGS:
        if ENV_FLAGS[env_key]:
            return True
    
    # Check database
    with Session(engine) as session:
        query = select(FeatureFlag).where(FeatureFlag.flag_name == flag_name)
        if workspace_id:
            query = query.where(
                (FeatureFlag.workspace_id == workspace_id) | (FeatureFlag.workspace_id.is_(None))
            )
        flag = session.exec(query).first()
        if flag:
            return flag.enabled
        return False

@router.get("/features", response_model=list[FeatureFlagOut])
def list_feature_flags():
    """List all feature flags."""
    with Session(engine) as session:
        flags = session.exec(select(FeatureFlag)).all()
        return [FeatureFlagOut.model_validate(f) for f in flags]

@router.get("/features/{flag_name}")
def get_feature_flag(flag_name: str, workspace_id: int | None = None):
    """Get feature flag status."""
    enabled = is_feature_enabled(flag_name, workspace_id)
    return {"flag_name": flag_name, "enabled": enabled, "workspace_id": workspace_id}

@router.post("/features", response_model=FeatureFlagOut)
def create_feature_flag(payload: FeatureFlagCreate):
    """Create or update a feature flag."""
    with Session(engine) as session:
        existing = session.exec(
            select(FeatureFlag).where(FeatureFlag.flag_name == payload.flag_name)
        ).first()
        
        if existing:
            existing.enabled = payload.enabled
            if payload.description:
                existing.description = payload.description
            if payload.workspace_id is not None:
                existing.workspace_id = payload.workspace_id
            session.add(existing)
            session.commit()
            session.refresh(existing)
            return FeatureFlagOut.model_validate(existing)
        else:
            flag = FeatureFlag(
                flag_name=payload.flag_name,
                enabled=payload.enabled,
                workspace_id=payload.workspace_id,
                description=payload.description
            )
            session.add(flag)
            session.commit()
            session.refresh(flag)
            return FeatureFlagOut.model_validate(flag)


