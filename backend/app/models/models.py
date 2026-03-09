"""
Database models using SQLAlchemy
"""
from datetime import datetime
from uuid import uuid4
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, Text, DateTime, 
    ForeignKey, Enum as SQLEnum, JSON, Index
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.ext.asyncio import AsyncAttrs
import enum

Base = declarative_base(cls=AsyncAttrs)


class ContractStatus(str, enum.Enum):
    """Contract processing status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class PaymentStatus(str, enum.Enum):
    """Payment status"""
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    REFUNDED = "refunded"


class RiskSeverity(str, enum.Enum):
    """Risk severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class User(Base):
    """User model - mirrors Supabase auth.users"""
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    stripe_customer_id = Column(String(255), nullable=True)
    subscription_status = Column(String(50), default="inactive")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    contracts = relationship("Contract", back_populates="user", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="user", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User {self.email}>"


class Contract(Base):
    """Contract model - stores uploaded contract metadata"""
    __tablename__ = "contracts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # File information
    file_name = Column(String(255), nullable=False)
    file_size = Column(Integer, nullable=False)
    file_hash = Column(String(64), unique=True, nullable=False, index=True)
    file_url = Column(Text, nullable=False)
    
    # Processing status
    status = Column(SQLEnum(ContractStatus), default=ContractStatus.PENDING, nullable=False)
    error_message = Column(Text, nullable=True)
    
    # Extracted data
    parsed_text = Column(Text, nullable=True)
    property_address = Column(String(500), nullable=True)
    
    # Metadata
    metadata = Column(JSON, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    processed_at = Column(DateTime, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="contracts")
    analysis = relationship("ContractAnalysis", back_populates="contract", uselist=False, cascade="all, delete-orphan")
    report = relationship("Report", back_populates="contract", uselist=False, cascade="all, delete-orphan")
    payment = relationship("Payment", back_populates="contract", uselist=False, cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index("idx_contracts_user_status", "user_id", "status"),
    )
    
    def __repr__(self):
        return f"<Contract {self.file_name} - {self.status}>"


class ContractAnalysis(Base):
    """Contract analysis model - stores AI analysis results"""
    __tablename__ = "contract_analyses"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    contract_id = Column(UUID(as_uuid=True), ForeignKey("contracts.id", ondelete="CASCADE"), nullable=False, unique=True)
    
    # Financial terms extracted
    purchase_price = Column(Float, nullable=True)
    deposit_amount = Column(Float, nullable=True)
    deposit_percentage = Column(Float, nullable=True)
    settlement_period = Column(Integer, nullable=True)
    settlement_date = Column(DateTime, nullable=True)
    
    # Extracted clauses
    clauses = Column(JSON, nullable=True)
    
    # Embeddings reference
    embeddings_generated = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    contract = relationship("Contract", back_populates="analysis")
    risks = relationship("Risk", back_populates="analysis", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<ContractAnalysis {self.contract_id}>"


class Risk(Base):
    """Risk model - individual risks identified in contract"""
    __tablename__ = "risks"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    analysis_id = Column(UUID(as_uuid=True), ForeignKey("contract_analyses.id", ondelete="CASCADE"), nullable=False)
    
    severity = Column(SQLEnum(RiskSeverity), nullable=False)
    category = Column(String(100), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    recommendation = Column(Text, nullable=False)
    
    # Original clause reference
    clause_reference = Column(String(100), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    analysis = relationship("ContractAnalysis", back_populates="risks")
    
    def __repr__(self):
        return f"<Risk {self.title} - {self.severity}>"


class Report(Base):
    """Report model - generated analysis reports"""
    __tablename__ = "reports"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    contract_id = Column(UUID(as_uuid=True), ForeignKey("contracts.id", ondelete="CASCADE"), nullable=False, unique=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Report content
    risk_score = Column(Integer, nullable=False)  # 0-100
    summary = Column(Text, nullable=False)
    
    # Sharing
    share_token = Column(String(64), unique=True, nullable=True, index=True)
    is_shared = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    contract = relationship("Contract", back_populates="report")
    user = relationship("User", back_populates="reports")
    
    def __repr__(self):
        return f"<Report {self.contract_id} - Score: {self.risk_score}>"


class Payment(Base):
    """Payment model - tracks Stripe payments"""
    __tablename__ = "payments"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    contract_id = Column(UUID(as_uuid=True), ForeignKey("contracts.id", ondelete="SET NULL"), nullable=True)
    
    # Stripe references
    stripe_payment_intent_id = Column(String(255), unique=True, nullable=True, index=True)
    stripe_customer_id = Column(String(255), nullable=True)
    stripe_subscription_id = Column(String(255), nullable=True)
    
    # Payment details
    amount_cents = Column(Integer, nullable=False)
    currency = Column(String(3), default="AUD", nullable=False)
    status = Column(SQLEnum(PaymentStatus), default=PaymentStatus.PENDING, nullable=False)
    
    # Metadata
    metadata = Column(JSON, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="payments")
    contract = relationship("Contract", back_populates="payment")
    
    def __repr__(self):
        return f"<Payment {self.stripe_payment_intent_id} - {self.status}>"
