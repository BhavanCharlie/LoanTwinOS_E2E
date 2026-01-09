from __future__ import annotations
from typing import Optional
from datetime import datetime, date
from sqlmodel import SQLModel, Field

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    full_name: str
    email: str = Field(unique=True, index=True)
    hashed_password: Optional[str] = None
    picture_url: Optional[str] = None
    role: str = Field(default="Analyst")
    social_provider: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Loan(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    agreement_date: Optional[str] = None
    closing_date: Optional[date] = None
    governing_law: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    dlr_json: Optional[str] = None
    creator_id: Optional[int] = Field(default=None, foreign_key="user.id")

class Document(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    filename: str
    stored_path: str
    doc_type: str = Field(default="Credit Agreement")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    status: str = Field(default="uploaded")
    error: Optional[str] = None
    loan_id: Optional[int] = Field(default=None, foreign_key="loan.id")

class AuditLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    loan_id: int = Field(foreign_key="loan.id")
    user_id: int = Field(foreign_key="user.id")
    action: str
    details: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class Clause(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    loan_id: int = Field(foreign_key="loan.id")
    heading: str
    body: str
    page_start: int = 1
    page_end: int = 1
    source_doc_id: Optional[int] = Field(default=None, foreign_key="document.id")

class Obligation(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    loan_id: int = Field(foreign_key="loan.id")
    role: str
    title: str
    details: str
    due_hint: str
    due_date: Optional[date] = None
    status: str = Field(default="open")
    evidence_path: Optional[str] = None

class TradeCheck(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    loan_id: int = Field(foreign_key="loan.id")
    category: str
    item: str
    risk_level: str
    rationale: str

# Feature Flags (Step 1)
class FeatureFlag(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    flag_name: str = Field(unique=True, index=True)
    enabled: bool = Field(default=False)
    workspace_id: Optional[int] = Field(default=None, foreign_key="loan.id")
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

# Decision Objects (Step 2)
class DecisionObject(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    loan_id: int = Field(foreign_key="loan.id", index=True)
    decision_type: str = Field(index=True)  # TRANSFER_DUE_DILIGENCE | COVENANT_MONITORING | OBLIGATION_MONITORING
    risk_level: str  # LOW | MEDIUM | HIGH
    trade_ready_score: Optional[int] = None  # 0-100, only for TRANSFER
    blocking_issues: str = Field(default="[]")  # JSON array
    recommended_actions: str = Field(default="[]")  # JSON array
    evidence: str = Field(default="[]")  # JSON array
    reviewer_state: str = Field(default="DRAFT")  # DRAFT | NEEDS_REVIEW | VERIFIED | REJECTED
    reviewer_user_id: Optional[int] = Field(default=None, foreign_key="user.id")
    reviewer_name: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    ai_confidence: float = Field(default=0.0)  # 0-1
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# Verification Reviews (Step 3)
class VerificationReview(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    loan_id: int = Field(foreign_key="loan.id", index=True)
    entity_type: str = Field(index=True)  # CLAUSE | OBLIGATION | COVENANT | DECISION
    entity_id: int
    reviewer_user_id: int = Field(foreign_key="user.id")
    review_status: str  # VERIFIED | NEEDS_CORRECTION | PENDING
    review_comment: Optional[str] = None
    confidence_score: Optional[float] = None  # 0-1
    reviewed_at: datetime = Field(default_factory=datetime.utcnow)

# Timeline Events (Step 4)
class TimelineEvent(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    loan_id: int = Field(foreign_key="loan.id", index=True)
    event_type: str = Field(index=True)  # AGREEMENT_SIGNED | AMENDMENT | OBLIGATION_DUE | COVENANT_TEST | TRANSFER_ATTEMPT | BREACH | CURE | NOTE
    event_date: date
    title: str
    description: str
    related_entities: str = Field(default="{}")  # JSON: {decision_id, obligation_id, covenant_id, doc_id}
    severity: str = Field(default="INFO")  # INFO | WARN | CRITICAL
    created_at: datetime = Field(default_factory=datetime.utcnow)
