from app.core.config import settings
from app.core.enums import EmploymentType
from app.core.logger import get_logger

logger = get_logger(__name__)


class EligibilityEngine:
    """Handles loan eligibility calculation and EMI computation"""
    
    @staticmethod
    def calculate_emi(principal: float, annual_rate: float, tenure_months: int) -> float:
        """
        Calculate EMI (Equated Monthly Installment) using standard formula:
        EMI = P * [r(1+r)^n] / [(1+r)^n - 1]
        
        where:
        P = Principal (loan amount)
        r = Monthly interest rate (annual_rate / 12 / 100)
        n = Number of months
        """
        monthly_rate = annual_rate / 12 / 100
        
        if monthly_rate == 0:
            return principal / tenure_months
        
        numerator = principal * monthly_rate * ((1 + monthly_rate) ** tenure_months)
        denominator = ((1 + monthly_rate) ** tenure_months) - 1
        
        emi = numerator / denominator
        return round(emi, 2)
    
    @staticmethod
    def calculate_max_loan(monthly_income: float, employment_type: EmploymentType) -> float:
        """
        Calculate maximum eligible loan amount based on income and employment type
        - Salaried: Max loan = 20x monthly income
        - Self-employed: Max loan = 20x monthly income
        """
        return monthly_income * settings.MAX_LOAN_MULTIPLIER
    
    @staticmethod
    def calculate_max_emi(monthly_income: float, employment_type: EmploymentType) -> float:
        """
        Calculate maximum EMI customer can afford based on employment type
        - Salaried: 50% of monthly income
        - Self-employed: 40% of monthly income
        """
        if employment_type == EmploymentType.SALARIED:
            return monthly_income * (settings.MAX_EMI_PERCENTAGE_SALARIED / 100)
        else:  # SELF_EMPLOYED
            return monthly_income * (settings.MAX_EMI_PERCENTAGE_SELF_EMPLOYED / 100)
    
    @staticmethod
    def check_eligibility(
        monthly_income: float,
        employment_type: EmploymentType,
        requested_loan: float
    ) -> dict:
        """
        Determine loan eligibility based on income and employment type
        
        Returns eligibility decision with max approved amount and EMI
        """
        try:
            logger.info(
                f"Eligibility check started - Income: {monthly_income}, "
                f"Type: {employment_type.value}, Requested: {requested_loan}"
            )
            
            # Calculate maximum eligible amounts
            max_loan_amount = EligibilityEngine.calculate_max_loan(monthly_income, employment_type)
            max_emi = EligibilityEngine.calculate_max_emi(monthly_income, employment_type)
            
            # Determine approved loan amount (minimum of requested and max eligible)
            approved_loan_amount = min(requested_loan, max_loan_amount)
            
            # Calculate EMI for approved amount
            emi = EligibilityEngine.calculate_emi(
                approved_loan_amount,
                settings.INTEREST_RATE,
                settings.TENURE_MONTHS
            )
            
            # Check if EMI is within affordable limit
            is_eligible = emi <= max_emi
            
            reason = "Eligible for loan"
            if not is_eligible:
                reason = f"EMI {emi} exceeds affordable limit {max_emi} for {employment_type.value}"
                approved_loan_amount = 0
                emi = 0
            
            logger.info(
                f"Eligibility decision - Eligible: {is_eligible}, "
                f"Approved Amount: {approved_loan_amount}, EMI: {emi}"
            )
            
            return {
                "is_eligible": is_eligible,
                "approved_loan_amount": round(approved_loan_amount, 2),
                "emi_amount": emi,
                "tenor_months": settings.TENURE_MONTHS,
                "interest_rate": settings.INTEREST_RATE,
                "max_loan_capacity": round(max_loan_amount, 2),
                "reason": reason
            }
        except Exception as e:
            logger.error(f"Eligibility check failed: {str(e)}")
            raise
