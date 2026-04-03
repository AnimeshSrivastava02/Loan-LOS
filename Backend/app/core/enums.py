from enum import Enum


class ApplicationStatus(str, Enum):
    """Application workflow states - MANDATORY use of enums, no raw strings"""
    DRAFT = "DRAFT"
    KYC_PENDING = "KYC_PENDING"
    KYC_COMPLETED = "KYC_COMPLETED"
    CREDIT_CHECK_PENDING = "CREDIT_CHECK_PENDING"
    CREDIT_CHECK_COMPLETED = "CREDIT_CHECK_COMPLETED"
    ELIGIBLE = "ELIGIBLE"
    NOT_ELIGIBLE = "NOT_ELIGIBLE"


class EmploymentType(str, Enum):
    """Employment classification for EMI calculation"""
    SALARIED = "SALARIED"
    SELF_EMPLOYED = "SELF_EMPLOYED"


class KYCStatus(str, Enum):
    """KYC verification outcome"""
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class CreditCheckStatus(str, Enum):
    """Credit bureau check outcome"""
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
