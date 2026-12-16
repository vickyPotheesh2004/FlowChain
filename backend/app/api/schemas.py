import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class EventCreate(BaseModel):
    event_type: str = Field(min_length=1, max_length=50)
    source_system: str = Field(min_length=1, max_length=100)
    source_event_id: str = Field(min_length=1, max_length=200)
    entity_type: str = Field(min_length=1, max_length=50)
    entity_id: uuid.UUID | None = None
    occurred_at: datetime
    payload: dict = Field(default_factory=dict)
    classification: str = "synthetic"


class ManualDataCreate(BaseModel):
    name: str = Field(min_length=2, max_length=250)
    description: str = Field(min_length=2, max_length=4000)
    severity: str = Field(default="medium", pattern="^(low|medium|high|critical)$")
    event_type: str = Field(default="manual_disruption", min_length=2, max_length=50)
    source_event_id: str | None = Field(default=None, max_length=200)
    payload: dict = Field(default_factory=dict)


class LoginRequest(BaseModel):
    email: str
    password: str


class ApprovalDecision(BaseModel):
    decision: str = Field(pattern="^(approved|rejected|changes_requested)$")
    note: str | None = Field(default=None, max_length=2000)


class RecommendationCreate(BaseModel):
    exception_id: uuid.UUID
    action_type: str = Field(min_length=1, max_length=50)
    title: str = Field(min_length=1, max_length=250)
    description: str = Field(min_length=1, max_length=4000)
    action_payload: dict = Field(default_factory=dict)
    constraints_checked: dict = Field(default_factory=dict)
    assumptions: dict = Field(default_factory=dict)
    risks: dict = Field(default_factory=dict)


class ImpactRequest(BaseModel):
    on_hand: Decimal = Field(ge=0)
    reserved: Decimal = Field(ge=0)
    blocked: Decimal = Field(ge=0)
    safety_stock: Decimal = Field(ge=0)
    demand_quantity: Decimal | None = Field(default=None, ge=0)
    demand_days: int | None = Field(default=None, ge=1)
    expected_delay_days: int = Field(ge=0)


class ModelOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

