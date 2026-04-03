from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.application import (
    ApplicationCreateRequest,
    ApplicationResponse,
    ApplicationListResponse,
    GenericResponse
)
from app.services.application import ApplicationService
from app.core.exceptions import LoanLOSException
from app.core.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/api", tags=["applications"])


@router.post("/apply", response_model=GenericResponse)
def create_application(
    request: ApplicationCreateRequest,
    db: Session = Depends(get_db)
):
    """
    Create a new loan application (DRAFT status)
    
    Validations:
    - Age >= 21
    - PAN exactly 10 characters
    - Mobile exactly 10 digits
    - Loan <= 20x monthly income
    - Unique PAN
    """
    try:
        service = ApplicationService(db)
        result = service.create_application(request.model_dump())
        
        return GenericResponse(
            status="success",
            message=result['message'],
            data=result
        )
    except LoanLOSException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@router.post("/kyc/{application_id}", response_model=GenericResponse)
def submit_kyc(
    application_id: int,
    db: Session = Depends(get_db)
):
    """
    Submit application for KYC verification
    
    Workflow:
    DRAFT → KYC_PENDING → KYC_COMPLETED or NOT_ELIGIBLE
    
    Service:
    - Calls MockKYCService
    - Generates random score 0-100
    - Score >= 80 → APPROVED
    - Score < 80 → REJECTED
    - 20% chance of timeout simulation
    """
    try:
        service = ApplicationService(db)
        result = service.submit_kyc(application_id)
        
        return GenericResponse(
            status="success",
            message=result['message'],
            data=result
        )
    except LoanLOSException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@router.post("/credit/{application_id}", response_model=GenericResponse)
def submit_credit_check(
    application_id: int,
    db: Session = Depends(get_db)
):
    """
    Submit application for credit check
    
    Workflow:
    KYC_COMPLETED → CREDIT_CHECK_PENDING → CREDIT_CHECK_COMPLETED or NOT_ELIGIBLE
    
    Service:
    - Calls MockCibilService
    - Checks credit score (300-900)
    - Checks active loans
    - Rejection rules:
      * Score < 650 → REJECTED
      * Active loans > 5 → REJECTED
    - 20% chance of timeout simulation
    """
    try:
        service = ApplicationService(db)
        result = service.submit_credit_check(application_id)
        
        return GenericResponse(
            status="success",
            message=result['message'],
            data=result
        )
    except LoanLOSException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@router.post("/eligibility/{application_id}", response_model=GenericResponse)
def check_eligibility(
    application_id: int,
    db: Session = Depends(get_db)
):
    """
    Calculate loan eligibility and final decision
    
    Workflow:
    CREDIT_CHECK_COMPLETED → ELIGIBLE or NOT_ELIGIBLE
    
    Eligibility Rules:
    - Salaried: EMI <= 50% of monthly income, Loan <= 20x income
    - Self-employed: EMI <= 40% of monthly income, Loan <= 20x income
    - Interest: 12% p.a.
    - Tenure: 36 months
    
    Response includes:
    - Approved loan amount
    - EMI amount
    - Tenor
    - Interest rate
    """
    try:
        service = ApplicationService(db)
        result = service.check_eligibility(application_id)
        
        return GenericResponse(
            status="success",
            message=result['message'],
            data=result
        )
    except LoanLOSException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@router.get("/admin", response_model=GenericResponse)
def list_applications(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    status: str = Query(None),
    db: Session = Depends(get_db)
):
    """
    List all applications with pagination and optional status filter
    
    Query parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Number of records to return (default: 100, max: 500)
    - status: Filter by status (DRAFT, KYC_PENDING, ELIGIBLE, etc.)
    
    Returns:
    - total: Total count of matching applications
    - items: List of applications
    """
    try:
        service = ApplicationService(db)
        result = service.list_applications(skip, limit, status)
        
        return GenericResponse(
            status="success",
            message=f"Retrieved {len(result['items'])} applications",
            data=result
        )
    except LoanLOSException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@router.get("/application/{application_id}", response_model=GenericResponse)
def get_application_details(
    application_id: int,
    db: Session = Depends(get_db)
):
    """
    Retrieve full application details including KYC and credit check status
    
    Returns:
    - Full application data
    - KYC verification details
    - Credit check results
    - Loan offer (if eligible)
    """
    try:
        service = ApplicationService(db)
        result = service.get_application(application_id)
        
        return GenericResponse(
            status="success",
            message="Application retrieved successfully",
            data=result
        )
    except LoanLOSException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
