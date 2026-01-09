from __future__ import annotations
from typing import Optional, List
from pydantic import BaseModel, ConfigDict
from datetime import date, datetime

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    email: str
    picture_url: Optional[str] = None
    role: str
    social_provider: Optional[str] = None

class UserCreate(BaseModel):
    full_name: str
    email: str
    social_provider: Optional[str] = None
    password: Optional[str] = None

class UserLogin(BaseModel):
    email: str
    password: str

class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    filename: str
    doc_type: str
    status: str
    error: Optional[str] = None
    loan_id: Optional[int] = None

class LoanCreate(BaseModel):
    name: str
    creator_id: Optional[int] = None

class LoanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    agreement_date: Optional[str] = None
    closing_date: Optional[date] = None
    governing_law: Optional[str] = None
    creator_id: Optional[int] = None

class DLR(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    loan_id: int
    agreement_date: Optional[str] = None
    governing_law: Optional[str] = None
    parties: List[dict] = []
    facilities: List[dict] = []
    transferability: dict = {}
    covenants: List[dict] = []
    obligations: List[dict] = []
    events_of_default: List[dict] = []
    esg: List[dict] = []
    citations: List[dict] = []

class ClauseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    heading: str
    body: str
    page_start: int
    page_end: int
    source_doc_id: Optional[int] = None

class ObligationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    role: str
    title: str
    details: str
    due_hint: str
    due_date: Optional[date] = None
    status: str
    evidence_path: Optional[str] = None

class TradeCheckOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    category: str
    item: str
    risk_level: str
    rationale: str

class AuditLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    action: str
    details: str
    timestamp: datetime
    user_id: int

# Feature Flags (Step 1)
class FeatureFlagOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    flag_name: str
    enabled: bool
    workspace_id: Optional[int] = None
    description: Optional[str] = None

class FeatureFlagCreate(BaseModel):
    flag_name: str
    enabled: bool = False
    workspace_id: Optional[int] = None
    description: Optional[str] = None

# Decision Objects (Step 2)
class EvidenceItem(BaseModel):
    term: str
    quote: str
    page: int
    document_id: Optional[int] = None
    citation_id: Optional[int] = None
    confidence: float

class DecisionObjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    loan_id: int
    decision_type: str
    risk_level: str
    trade_ready_score: Optional[int] = None
    blocking_issues: List[str] = []
    recommended_actions: List[str] = []
    evidence: List[EvidenceItem] = []
    reviewer_state: str
    reviewer_user_id: Optional[int] = None
    reviewer_name: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    ai_confidence: float
    created_at: datetime
    updated_at: datetime

class DecisionObjectCreate(BaseModel):
    decision_type: str
    reviewer_user_id: Optional[int] = None

class DecisionReviewUpdate(BaseModel):
    reviewer_state: str  # VERIFIED | REJECTED
    reviewer_user_id: int
    reviewer_name: str
    review_comment: Optional[str] = None

# Verification Reviews (Step 3)
class VerificationReviewOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    loan_id: int
    entity_type: str
    entity_id: int
    reviewer_user_id: int
    review_status: str
    review_comment: Optional[str] = None
    confidence_score: Optional[float] = None
    reviewed_at: datetime

class VerificationReviewCreate(BaseModel):
    entity_type: str
    entity_id: int
    reviewer_user_id: int
    review_status: str  # VERIFIED | NEEDS_CORRECTION
    review_comment: Optional[str] = None

class ConfidenceHeatmapItem(BaseModel):
    entity_type: str
    entity_id: int
    entity_name: str
    confidence: float
    needs_review: bool
    page_number: Optional[int] = None

# Timeline Events (Step 4)
class TimelineEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    loan_id: int
    event_type: str
    event_date: date
    title: str
    description: str
    related_entities: dict = {}
    severity: str
    created_at: datetime

class TimelineEventCreate(BaseModel):
    event_type: str
    event_date: date
    title: str
    description: str
    related_entities: Optional[dict] = None
    severity: str = "INFO"
