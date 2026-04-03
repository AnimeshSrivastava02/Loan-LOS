from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, validator
from app.core.enums import ApplicationStatus, EmploymentType, KYCStatus, CreditCheckStatus


class KYCVerificationResponse(BaseModel):
    """KYC verification details"""
    status: KYCStatus
    kyc_score: Optional[float]
    verification_details: Optional[str]
    
    class Config:
        from_attributes = True


class CreditCheckResponse(BaseModel):
    """Credit check details"""
    status: CreditCheckStatus
    credit_score: Optional[int]
    active_loans_count: Optional[int]
    decision_reason: Optional[str]
    
    class Config:
        from_attributes = True


class ApplicationCreateRequest(BaseModel):
    """Loan application submission request"""
    full_name: str = Field(..., min_length=1, max_length=255)
    pan: str = Field(..., min_length=10, max_length=10)
    mobile: str = Field(..., min_length=10, max_length=10)
    dob: datetime
    employment_type: EmploymentType
    monthly_income: float = Field(..., gt=0)
    loan_amount: float = Field(..., gt=0)
    
    @validator('pan')
    def validate_pan(cls, v):
        """PAN must be exactly 10 characters"""
        if len(v) != 10:
            raise ValueError('PAN must be exactly 10 characters')
        return v.upper()
    
    @validator('mobile')
    def validate_mobile(cls, v):
        """Mobile must be exactly 10 digits"""
        if len(v) != 10 or not v.isdigit():
            raise ValueError('Mobile must be exactly 10 digits')
        return v


class ApplicationResponse(BaseModel):
    """Full application response"""
    id: int
    full_name: str
    pan: str
    mobile: str
    dob: datetime
    employment_type: EmploymentType
    monthly_income: float
    loan_amount: float
    status: ApplicationStatus
    approved_loan_amount: Optional[float]
    emi_amount: Optional[float]
    tenor_months: Optional[int]
    interest_rate: Optional[float]
    kyc_details: Optional[KYCVerificationResponse]
    credit_checks: Optional[CreditCheckResponse]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ApplicationListResponse(BaseModel):
    """Paginated application list response"""
    total: int
    items: List[ApplicationResponse]


class EligibilityCheckResponse(BaseModel):
    """Eligibility decision response"""
    is_eligible: bool
    approved_loan_amount: float
    emi_amount: float
    tenor_months: int
    interest_rate: float
    max_loan_capacity: float
    reason: str
    
    class Config:
        from_attributes = True


class GenericResponse(BaseModel):
    """Standard response wrapper"""
    status: str = Field(..., pattern="^(success|error)$")
    message: str
    data: Optional[dict] = None
