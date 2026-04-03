from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.models.application import Application, KYCVerification, CreditCheck
from app.core.enums import ApplicationStatus, KYCStatus, CreditCheckStatus
from app.core.logger import get_logger
from app.core.exceptions import ApplicationNotFoundError, DatabaseError

logger = get_logger(__name__)


class ApplicationRepository:
    """Repository for Application entity - all DB access encapsulated here"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def create(self, app_data: dict) -> Application:
        """Create a new application"""
        try:
            application = Application(**app_data)
            self.session.add(application)
            self.session.commit()
            self.session.refresh(application)
            logger.info(f"Created application with ID: {application.id}")
            return application
        except Exception as e:
            self.session.rollback()
            logger.error(f"Failed to create application: {str(e)}")
            raise DatabaseError(f"Failed to create application: {str(e)}")
    
    def get_by_id(self, application_id: int) -> Application:
        """Retrieve application by ID"""
        application = self.session.query(Application).filter(
            Application.id == application_id
        ).first()
        
        if not application:
            raise ApplicationNotFoundError(application_id)
        
        return application
    
    def get_by_pan(self, pan: str) -> Optional[Application]:
        """Retrieve application by PAN"""
        return self.session.query(Application).filter(
            Application.pan == pan
        ).first()
    
    def list_all(self, skip: int = 0, limit: int = 100, status: Optional[ApplicationStatus] = None) -> tuple:
        """List applications with optional filtering by status"""
        query = self.session.query(Application)
        
        if status:
            query = query.filter(Application.status == status)
        
        query = query.order_by(desc(Application.created_at))
        total = query.count()
        
        applications = query.offset(skip).limit(limit).all()
        return applications, total
    
    def update_status(self, application_id: int, status: ApplicationStatus) -> Application:
        """Update application status"""
        try:
            application = self.get_by_id(application_id)
            application.status = status # type: ignore
            self.session.commit()
            self.session.refresh(application)
            logger.info(f"Updated application {application_id} status to {status.value}")
            return application
        except Exception as e:
            self.session.rollback()
            logger.error(f"Failed to update application status: {str(e)}")
            raise DatabaseError(f"Failed to update application: {str(e)}")
    
    def update_eligibility(
        self,
        application_id: int,
        approved_loan_amount: float,
        emi_amount: float,
        tenor_months: int,
        interest_rate: float
    ) -> Application:
        """Update application with eligibility decision"""
        try:
            application = self.get_by_id(application_id)
            application.approved_loan_amount = approved_loan_amount # type: ignore
            application.emi_amount = emi_amount # type: ignore
            application.tenor_months = tenor_months # type: ignore
            application.interest_rate = interest_rate # type: ignore
            self.session.commit()
            self.session.refresh(application)
            logger.info(f"Updated eligibility for application {application_id}")
            return application
        except Exception as e:
            self.session.rollback()
            logger.error(f"Failed to update eligibility: {str(e)}")
            raise DatabaseError(f"Failed to update eligibility: {str(e)}")


class KYCRepository:
    """Repository for KYC Verification"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def create_or_update(
        self,
        application_id: int,
        status: KYCStatus,
        kyc_score: float,
        verification_details: str
    ) -> KYCVerification:
        """Create or update KYC record"""
        try:
            kyc = self.session.query(KYCVerification).filter(
                KYCVerification.application_id == application_id
            ).first()
            
            if kyc:
                kyc.status = status# type: ignore
                kyc.kyc_score = kyc_score # type: ignore
                kyc.verification_details = verification_details # type: ignore
            else:
                kyc = KYCVerification(
                    application_id=application_id,
                    status=status,
                    kyc_score=kyc_score,
                    verification_details=verification_details
                )
                self.session.add(kyc)
            
            self.session.commit()
            self.session.refresh(kyc)
            logger.info(f"KYC record saved for application {application_id}")
            return kyc
        except Exception as e:
            self.session.rollback()
            logger.error(f"Failed to save KYC record: {str(e)}")
            raise DatabaseError(f"Failed to save KYC record: {str(e)}")
    
    def get_by_application_id(self, application_id: int) -> Optional[KYCVerification]:
        """Get KYC record for application"""
        return self.session.query(KYCVerification).filter(
            KYCVerification.application_id == application_id
        ).first()


class CreditCheckRepository:
    """Repository for Credit Check"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def create_or_update(
        self,
        application_id: int,
        status: CreditCheckStatus,
        credit_score: int,
        active_loans_count: int,
        decision_reason: str
    ) -> CreditCheck:
        """Create or update credit check record"""
        try:
            credit_check = self.session.query(CreditCheck).filter(
                CreditCheck.application_id == application_id
            ).first()
            
            if credit_check:
                credit_check.status = status # type: ignore
                credit_check.credit_score = credit_score # type: ignore
                credit_check.active_loans_count = active_loans_count # type: ignore
                credit_check.decision_reason = decision_reason # type: ignore
            else:
                credit_check = CreditCheck(
                    application_id=application_id,
                    status=status,
                    credit_score=credit_score,
                    active_loans_count=active_loans_count,
                    decision_reason=decision_reason
                )
                self.session.add(credit_check)
            
            self.session.commit()
            self.session.refresh(credit_check)
            logger.info(f"Credit check record saved for application {application_id}")
            return credit_check
        except Exception as e:
            self.session.rollback()
            logger.error(f"Failed to save credit check record: {str(e)}")
            raise DatabaseError(f"Failed to save credit check record: {str(e)}")
    
    def get_by_application_id(self, application_id: int) -> Optional[CreditCheck]:
        """Get credit check record for application"""
        return self.session.query(CreditCheck).filter(
            CreditCheck.application_id == application_id
        ).first()
