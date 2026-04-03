from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.db.database import Base
from app.core.enums import ApplicationStatus, EmploymentType, KYCStatus, CreditCheckStatus


class Application(Base):
    """Loan application entity with full KYC and credit workflow"""
    __tablename__ = "applications"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Customer info
    full_name = Column(String(255), nullable=False)
    pan = Column(String(10), nullable=False, unique=True)  # Indexed for uniqueness
    mobile = Column(String(10), nullable=False)  # Indexed for searches
    dob = Column(DateTime, nullable=False)
    employment_type = Column(Enum(EmploymentType), nullable=False)
    monthly_income = Column(Float, nullable=False)
    loan_amount = Column(Float, nullable=False)
    
    # Application workflow
    status = Column(Enum(ApplicationStatus), default=ApplicationStatus.DRAFT, nullable=False)
    
    # Loan details (filled after eligibility)
    approved_loan_amount = Column(Float, nullable=True)
    emi_amount = Column(Float, nullable=True)
    tenor_months = Column(Integer, nullable=True)
    interest_rate = Column(Float, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    kyc_details = relationship("KYCVerification", back_populates="application", uselist=False)
    credit_checks = relationship("CreditCheck", back_populates="application", uselist=False)
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_pan', 'pan'),
        Index('idx_mobile', 'mobile'),
        Index('idx_status', 'status'),
        Index('idx_created_at', 'created_at'),
    )


class KYCVerification(Base):
    """KYC verification records"""
    __tablename__ = "kyc_verifications"
    
    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=False, unique=True)
    
    # KYC result
    status = Column(Enum(KYCStatus), default=KYCStatus.PENDING, nullable=False)
    kyc_score = Column(Float, nullable=True)  # 0-100
    verification_details = Column(String(500), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationship
    application = relationship("Application", back_populates="kyc_details")


class CreditCheck(Base):
    """Credit bureau checks and decision"""
    __tablename__ = "credit_checks"
    
    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=False, unique=True)
    
    # Credit result
    status = Column(Enum(CreditCheckStatus), default=CreditCheckStatus.PENDING, nullable=False)
    credit_score = Column(Integer, nullable=True)
    active_loans_count = Column(Integer, nullable=True)
    decision_reason = Column(String(500), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationship
    application = relationship("Application", back_populates="credit_checks")
