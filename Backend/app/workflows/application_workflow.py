from app.core.enums import ApplicationStatus
from app.core.exceptions import InvalidTransitionError
from app.core.logger import get_logger

logger = get_logger(__name__)


class ApplicationWorkflow:
    """
    Workflow state machine for loan applications
    
    Valid transition flow:
    DRAFT → KYC_PENDING → KYC_COMPLETED → CREDIT_CHECK_PENDING → 
    CREDIT_CHECK_COMPLETED → ELIGIBLE / NOT_ELIGIBLE
    
    No step allowed without previous completion
    Invalid transitions are rejected
    """
    
    # Define valid next states for each current state
    VALID_TRANSITIONS = {
        ApplicationStatus.DRAFT: [ApplicationStatus.KYC_PENDING],
        ApplicationStatus.KYC_PENDING: [ApplicationStatus.KYC_COMPLETED, ApplicationStatus.NOT_ELIGIBLE],
        ApplicationStatus.KYC_COMPLETED: [ApplicationStatus.CREDIT_CHECK_PENDING],
        ApplicationStatus.CREDIT_CHECK_PENDING: [ApplicationStatus.CREDIT_CHECK_COMPLETED, ApplicationStatus.NOT_ELIGIBLE],
        ApplicationStatus.CREDIT_CHECK_COMPLETED: [ApplicationStatus.ELIGIBLE, ApplicationStatus.NOT_ELIGIBLE],
        ApplicationStatus.ELIGIBLE: [],  # Final state
        ApplicationStatus.NOT_ELIGIBLE: [],  # Final state
    }
    
    @classmethod
    def ensure_valid_transition(cls, current_status: ApplicationStatus, next_status: ApplicationStatus) -> bool:
        """
        CRITICAL: Validate workflow transition
        Raises InvalidTransitionError if transition is not allowed
        """
        if next_status not in cls.VALID_TRANSITIONS.get(current_status, []):
            logger.error(
                f"Invalid transition attempted: {current_status.value} → {next_status.value}"
            )
            raise InvalidTransitionError(
                f"Cannot transition from {current_status.value} to {next_status.value}. "
                f"Valid transitions: {[s.value for s in cls.VALID_TRANSITIONS.get(current_status, [])]}"
            )
        
        logger.info(f"Valid transition: {current_status.value} → {next_status.value}")
        return True
    
    @classmethod
    def get_next_step(cls, current_status: ApplicationStatus) -> ApplicationStatus:
        """
        Get the autoflow next step (for happy path)
        """
        auto_flow = {
            ApplicationStatus.DRAFT: ApplicationStatus.KYC_PENDING,
            ApplicationStatus.KYC_PENDING: ApplicationStatus.KYC_COMPLETED,
            ApplicationStatus.KYC_COMPLETED: ApplicationStatus.CREDIT_CHECK_PENDING,
            ApplicationStatus.CREDIT_CHECK_PENDING: ApplicationStatus.CREDIT_CHECK_COMPLETED,
        }
        return auto_flow.get(current_status)
