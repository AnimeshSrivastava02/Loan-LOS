import random
from abc import ABC, abstractmethod
from app.core.config import settings
from app.core.enums import CreditCheckStatus
from app.core.logger import get_logger

logger = get_logger(__name__)


class CreditBureauService(ABC):
    """Abstract base class for credit bureau services"""
    
    @abstractmethod
    def check_credit(self, pan: str, mobile: str) -> dict:
        """
        Check credit report
        
        Returns:
            {
                "status": CreditCheckStatus.APPROVED or CreditCheckStatus.REJECTED,
                "credit_score": int (300-900),
                "active_loans": int,
                "reason": str
            }
        """
        pass


class MockCibilService(CreditBureauService):
    """Mock CIBIL service for local development - simulates credit bureau checks"""
    
    def check_credit(self, pan: str, mobile: str) -> dict:
        """
        Simulates CIBIL credit check
        Rejection rules:
        - Credit score < 650 → REJECTED
        - Active loans > 5 → REJECTED
        """
        try:
            logger.info(f"Credit check started for PAN: {pan}")
            
            # Deterministic pass PAN for credit check
            if pan.strip().upper() == "PASSKYC000":
                credit_score = 750
                active_loans = 0
            else:
                # Simulate credit score (ranging from 300-900)
                credit_score = random.randint(300, 900)
                
                # Simulate active loans (0-10)
                active_loans = random.randint(0, 10)
            
            # Determine approval
            reason = ""
            if credit_score < settings.CREDIT_SCORE_MIN:
                status = CreditCheckStatus.REJECTED
                reason = f"Credit score {credit_score} below minimum {settings.CREDIT_SCORE_MIN}"
            elif active_loans > settings.MAX_ACTIVE_LOANS:
                status = CreditCheckStatus.REJECTED
                reason = f"Active loans {active_loans} exceeds maximum {settings.MAX_ACTIVE_LOANS}"
            else:
                status = CreditCheckStatus.APPROVED
                reason = "Credit check passed"
            
            logger.info(
                f"Credit check completed - Status: {status.value}, "
                f"Score: {credit_score}, Active Loans: {active_loans}"
            )
            
            return {
                "status": status,
                "credit_score": credit_score,
                "active_loans": active_loans,
                "reason": reason
            }
        except Exception as e:
            logger.error(f"Credit check failed: {str(e)}")
            raise
