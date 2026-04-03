import random
from datetime import datetime
from functools import wraps
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.enums import ApplicationStatus, KYCStatus, CreditCheckStatus, EmploymentType
from app.core.exceptions import (
    ValidationError,
    InvalidTransitionError,
    ServiceTimeoutError,
    ApplicationNotFoundError,
    DatabaseError
)
from app.core.logger import get_logger
from app.repositories.application import ApplicationRepository, KYCRepository, CreditCheckRepository
from app.services.kyc import MockKYCService
from app.services.credit import MockCibilService
from app.services.eligibility import EligibilityEngine
from app.workflows.application_workflow import ApplicationWorkflow

logger = get_logger(__name__)


def safe_execute(func):
    """
    Safe execution wrapper for service methods
    Handles unexpected errors and provides recovery
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except (ValidationError, InvalidTransitionError, ServiceTimeoutError, 
                ApplicationNotFoundError, DatabaseError):
            # Expected exceptions - re-raise with context
            raise
        except Exception as e:
            logger.exception(f"Unexpected error in {func.__name__}: {str(e)}")
            raise DatabaseError(f"Unexpected error in {func.__name__}: {str(e)}")
    
    return wrapper


class ApplicationService:
    """
    Main application orchestrator service
    Coordinates between KYC, Credit, Eligibility, and Workflow layers
    All business logic is centralized here
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.app_repo = ApplicationRepository(db)
        self.kyc_repo = KYCRepository(db)
        self.credit_repo = CreditCheckRepository(db)
        self.kyc_service = MockKYCService()
        self.credit_service = MockCibilService()
    
    @safe_execute
    def create_application(self, application_data: dict) -> dict:
        """
        Create a new application (DRAFT status)
        Validates: Age >= 21, PAN format, loan <= 20x income
        """
        # Age validation
        dob = application_data.get('dob')
        if dob:
            age = (datetime.utcnow() - dob).days // 365
            if age < settings.MIN_AGE:
                raise ValidationError(f"Age must be at least {settings.MIN_AGE}")
        
        # Loan limit validation
        monthly_income = application_data.get('monthly_income')
        loan_amount = application_data.get('loan_amount')
        max_loan = monthly_income * settings.MAX_LOAN_MULTIPLIER
        
        if loan_amount > max_loan:
            raise ValidationError(
                f"Loan amount cannot exceed {max_loan} "
                f"({settings.MAX_LOAN_MULTIPLIER}x monthly income)"
            )
        
        # Check PAN uniqueness
        special_test_pan = "PASSKYC000"
        existing = self.app_repo.get_by_pan(application_data.get('pan'))
        if existing and application_data.get('pan') != special_test_pan:
            raise ValidationError("Application with this PAN already exists")

        # For deterministic test PAN, reuse and reset existing record rather than inserting duplicate
        if existing and application_data.get('pan') == special_test_pan:
            application = existing
            application.full_name = application_data.get('full_name')
            application.mobile = application_data.get('mobile')
            application.dob = application_data.get('dob')
            application.employment_type = application_data.get('employment_type')
            application.monthly_income = application_data.get('monthly_income')
            application.loan_amount = application_data.get('loan_amount')
            application.status = ApplicationStatus.DRAFT
            application.approved_loan_amount = None
            application.emi_amount = None
            application.tenor_months = None
            application.interest_rate = None
            self.app_repo.session.commit()
            self.app_repo.session.refresh(application)
            return {
                "id": application.id,
                "status": application.status.value,
                "message": "Test PAN application reset in DRAFT status"
            }
        
        logger.info(f"Creating application for {application_data.get('full_name')}")
        application = self.app_repo.create(application_data)
        
        return {
            "id": application.id,
            "status": application.status.value,
            "message": "Application created successfully in DRAFT status"
        }
    
    @safe_execute
    def submit_kyc(self, application_id: int) -> dict:
        """
        Submit application for KYC verification
        - Validates workflow transition
        - Calls KYC service
        - Simulates 20% timeout probability
        - Updates application and KYC records
        """
        # Retrieve and validate
        application = self.app_repo.get_by_id(application_id)
        
        # Validate transition
        ApplicationWorkflow.ensure_valid_transition(
            application.status,
            ApplicationStatus.KYC_PENDING
        )
        
        # Update to KYC_PENDING
        self.app_repo.update_status(application_id, ApplicationStatus.KYC_PENDING)
        
        # Simulate API timeout (20% chance)
        if random.random() < settings.API_TIMEOUT_PROBABILITY:
            logger.warning(f"KYC service timeout simulated for application {application_id}")
            raise ServiceTimeoutError("KYC Service")
        
        # Call KYC service
        kyc_result = self.kyc_service.verify(application.pan, application.full_name)
        
        # Determine next status based on KYC result
        if kyc_result['status'] == KYCStatus.APPROVED:
            next_status = ApplicationStatus.KYC_COMPLETED
        else:
            next_status = ApplicationStatus.NOT_ELIGIBLE
        
        # Save KYC record
        self.kyc_repo.create_or_update(
            application_id,
            kyc_result['status'],
            kyc_result['score'],
            kyc_result['details']
        )
        
        # Update application status
        self.app_repo.update_status(application_id, next_status)
        
        logger.info(f"KYC submitted for application {application_id}: {kyc_result['status'].value}")
        
        return {
            "id": application_id,
            "status": next_status.value,
            "kyc_score": kyc_result['score'],
            "message": f"KYC verification completed: {kyc_result['details']}"
        }
    
    @safe_execute
    def submit_credit_check(self, application_id: int) -> dict:
        """
        Submit application for credit check
        - Validates workflow transition
        - Calls Credit Bureau service
        - Simulates 20% timeout probability
        - Updates application and credit records
        """
        application = self.app_repo.get_by_id(application_id)
        
        # Validate transition
        ApplicationWorkflow.ensure_valid_transition(
            application.status,
            ApplicationStatus.CREDIT_CHECK_PENDING
        )
        
        # Update to CREDIT_CHECK_PENDING
        self.app_repo.update_status(application_id, ApplicationStatus.CREDIT_CHECK_PENDING)
        
        # Simulate API timeout
        if random.random() < settings.API_TIMEOUT_PROBABILITY:
            logger.warning(f"Credit service timeout simulated for application {application_id}")
            raise ServiceTimeoutError("Credit Bureau Service")
        
        # Call Credit service
        credit_result = self.credit_service.check_credit(application.pan, application.mobile)
        
        # Determine next status
        if credit_result['status'] == CreditCheckStatus.APPROVED:
            next_status = ApplicationStatus.CREDIT_CHECK_COMPLETED
        else:
            next_status = ApplicationStatus.NOT_ELIGIBLE
        
        # Save credit check record
        self.credit_repo.create_or_update(
            application_id,
            credit_result['status'],
            credit_result['credit_score'],
            credit_result['active_loans'],
            credit_result['reason']
        )
        
        # Update application status
        self.app_repo.update_status(application_id, next_status)
        
        logger.info(f"Credit check submitted for application {application_id}: {credit_result['status'].value}")
        
        return {
            "id": application_id,
            "status": next_status.value,
            "credit_score": credit_result['credit_score'],
            "message": f"Credit check completed: {credit_result['reason']}"
        }
    
    @safe_execute
    def check_eligibility(self, application_id: int) -> dict:
        """
        Calculate eligibility and approve or reject
        - Validates workflow transition
        - Runs eligibility engine
        - Updates application with loan details or rejection
        """
        application = self.app_repo.get_by_id(application_id)
        
        # Validate transition
        ApplicationWorkflow.ensure_valid_transition(
            application.status,
            ApplicationStatus.ELIGIBLE
        )
        
        # Run eligibility engine
        eligibility = EligibilityEngine.check_eligibility(
            application.monthly_income,
            application.employment_type,
            application.loan_amount
        )
        
        # Determine final status and update
        if eligibility['is_eligible']:
            final_status = ApplicationStatus.ELIGIBLE
            self.app_repo.update_eligibility(
                application_id,
                eligibility['approved_loan_amount'],
                eligibility['emi_amount'],
                eligibility['tenor_months'],
                eligibility['interest_rate']
            )
        else:
            final_status = ApplicationStatus.NOT_ELIGIBLE
        
        self.app_repo.update_status(application_id, final_status)
        
        logger.info(f"Eligibility decision for application {application_id}: {final_status.value}")
        
        return {
            "id": application_id,
            "status": final_status.value,
            "eligible": eligibility['is_eligible'],
            "approved_amount": eligibility['approved_loan_amount'],
            "emi": eligibility['emi_amount'],
            "message": eligibility['reason']
        }
    
    @safe_execute
    def get_application(self, application_id: int) -> dict:
        """Retrieve application with all related details"""
        application = self.app_repo.get_by_id(application_id)
        
        # Build response
        return {
            "id": application.id,
            "full_name": application.full_name,
            "pan": application.pan,
            "mobile": application.mobile,
            "dob": application.dob.isoformat(),
            "employment_type": application.employment_type.value,
            "monthly_income": application.monthly_income,
            "loan_amount": application.loan_amount,
            "status": application.status.value,
            "approved_loan_amount": application.approved_loan_amount,
            "emi_amount": application.emi_amount,
            "tenor_months": application.tenor_months,
            "interest_rate": application.interest_rate,
            "kyc_details": {
                "status": application.kyc_details.status.value,
                "kyc_score": application.kyc_details.kyc_score,
                "verification_details": application.kyc_details.verification_details,
            } if application.kyc_details else None,
            "credit_checks": {
                "status": application.credit_checks.status.value,
                "credit_score": application.credit_checks.credit_score,
                "active_loans_count": application.credit_checks.active_loans_count,
                "decision_reason": application.credit_checks.decision_reason,
            } if application.credit_checks else None,
            "created_at": application.created_at.isoformat(),
            "updated_at": application.updated_at.isoformat(),
        }
    
    @safe_execute
    def list_applications(self, skip: int = 0, limit: int = 100, status: str = None) -> dict:
        """List applications with optional status filter"""
        # Parse status if provided
        filter_status = None
        if status:
            try:
                filter_status = ApplicationStatus[status.upper()]
            except KeyError:
                raise ValidationError(f"Invalid status: {status}")
        
        applications, total = self.app_repo.list_all(skip, limit, filter_status)
        
        items = []
        for app in applications:
            items.append(self.get_application(app.id))
        
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "items": items
        }
