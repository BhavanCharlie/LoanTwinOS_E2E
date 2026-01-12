"""
Feature Flag Utilities
Shared utilities for checking feature flags across the application.
"""
from typing import Optional
from sqlmodel import Session, select
from ..db import engine
from ..models.tables import FeatureFlag
import os

# Environment variable defaults
ENV_FLAGS = {
    "decisions": os.getenv("ENABLE_DECISIONS", "false").lower() == "true",
    "timeline": os.getenv("ENABLE_TIMELINE", "false").lower() == "true",
    "verification_upgrades": os.getenv("ENABLE_VERIFICATION_UPGRADES", "false").lower() == "true",
    "copilot_upgrades": os.getenv("ENABLE_COPILOT_UPGRADES", "false").lower() == "true",
    "memos": os.getenv("ENABLE_MEMOS", "false").lower() == "true",
}

def check_feature_flag(flag_name: str, workspace_id: Optional[int] = None) -> bool:
    """
    Check if a feature flag is enabled.
    Returns True if enabled, False otherwise.
    """
    # Normalize flag name
    flag_name_lower = flag_name.lower().replace("_", "").replace("-", "")
    
    # Check environment variable first
    for env_key, enabled in ENV_FLAGS.items():
        if env_key in flag_name_lower or flag_name_lower in env_key:
            if enabled:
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

def require_feature_flag(flag_name: str, workspace_id: Optional[int] = None):
    """
    Decorator/context manager to require a feature flag.
    Raises HTTPException if flag is not enabled.
    """
    from fastapi import HTTPException
    
    if not check_feature_flag(flag_name, workspace_id):
        raise HTTPException(
            status_code=403,
            detail=f"Feature '{flag_name}' is not enabled"
        )


