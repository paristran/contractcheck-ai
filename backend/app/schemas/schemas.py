"""
Pydantic schemas for API request/response validation
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID
from pydantic import BaseModel, Field, EmailStr, field_validator


# ============ User Schemas ============

class UserBase(BaseModel):
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=100)
    
    @field_validator('password')
    @classmethod
    def password_strength(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(UserBase):
    id: UUID
    created_at: datetime
    
    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ============ Contract Schemas ============

class ContractUploadResponse(BaseModel):
    id: UUID
    file_name: str
    file_size: int
    status: str
    message: str
    
    model_config = {"from_attributes": True}


class ContractStatusResponse(BaseModel):
    id: UUID
    status: str
    progress: int = Field(..., ge=0, le=100)
    error_message: Optional[str] = None
    created_at: datetime
    processed_at: Optional[datetime] = None
    
    model_config = {"from_attributes": True}


class ContractListResponse(BaseModel):
    id: UUID
    file_name: str
    property_address: Optional[str]
    status: str
    created_at: datetime
    
    model_config = {"from_attributes": True}


# ============ Analysis Schemas ============

class FinancialTermsSchema(BaseModel):
    purchase_price: Optional[float] = None
    deposit_amount: Optional[float] = None
    deposit_percentage: Optional[float] = None
    settlement_period: Optional[int] = None
    settlement_date: Optional[datetime] = None


class RiskSchema(BaseModel):
    id: UUID
    severity: str  # "low", "medium", "high"
    category: str
    title: str
    description: str
    recommendation: str
    clause_reference: Optional[str] = None
    
    model_config = {"from_attributes": True}


class ReportResponse(BaseModel):
    id: UUID
    contract_id: UUID
    risk_score: int = Field(..., ge=0, le=100)
    summary: str
    property_address: Optional[str] = None
    financial_terms: Optional[FinancialTermsSchema] = None
    risks: List[RiskSchema] = []
    share_token: Optional[str] = None
    is_shared: bool = False
    created_at: datetime
    
    model_config = {"from_attributes": True}


class ReportShareResponse(BaseModel):
    share_url: str
    share_token: str


# ============ Payment Schemas ============

class PaymentIntentCreate(BaseModel):
    contract_id: Optional[UUID] = None
    plan: str = Field(default="single", pattern="^(single|unlimited)$")


class PaymentIntentResponse(BaseModel):
    client_secret: str
    payment_intent_id: str
    amount: int
    currency: str


class PaymentConfirmRequest(BaseModel):
    payment_intent_id: str


class PaymentConfirmResponse(BaseModel):
    success: bool
    message: str


class PaymentWebhookEvent(BaseModel):
    """Stripe webhook event payload"""
    id: str
    type: str
    data: dict


# ============ Generic Schemas ============

class HealthCheckResponse(BaseModel):
    status: str
    version: str
    checks: Dict[str, Any]


class ErrorResponse(BaseModel):
    detail: str
    status_code: int
