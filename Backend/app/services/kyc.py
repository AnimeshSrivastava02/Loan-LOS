import random
from abc import ABC, abstractmethod
from app.core.config import settings
from app.core.enums import KYCStatus
from app.core.logger import get_logger

logger = get_logger(__name__)


class KYCService(ABC):
    """Abstract base class for KYC services - enforces implementation pattern"""
    
    @abstractmethod
    def verify(self, pan: str, full_name: str) -> dict:
        """
        Verify KYC details
        
        Returns:
            {
                "status": KYCStatus.APPROVED or KYCStatus.REJECTED,
                "score": float (0-100),
                "details": str
            }
        """
        pass


class MockKYCService(KYCService):
    """Mock KYC service for local development and testing"""
    
    def verify(self, pan: str, full_name: str) -> dict:
        """
        Simulates KYC verification
        - Generates random score 0-100
        - Score >= 80 → APPROVED
        - Score < 80 → REJECTED
        - Fixed score for test PAN: `PASSKYC000` guarantees approval
        """
        try:
            logger.info(f"KYC verification started for PAN: {pan}")
            
            # Deterministic test PAN pass
            if pan.strip().upper() == "PASSKYC000":
                kyc_score = 95.0
            else:
                # Simulate processing
                kyc_score = random.uniform(0, 100)
            
            if kyc_score >= settings.KYC_THRESHOLD_SCORE:
                status = KYCStatus.APPROVED
                details = "KYC verification successful"
            else:
                status = KYCStatus.REJECTED
                details = f"KYC score {kyc_score:.2f} below threshold of {settings.KYC_THRESHOLD_SCORE}"
            
            logger.info(f"KYC verification completed - Status: {status.value}, Score: {kyc_score:.2f}")
            
            return {
                "status": status,
                "score": round(kyc_score, 2),
                "details": details
            }
        except Exception as e:
            logger.error(f"KYC verification failed: {str(e)}")
            raise
