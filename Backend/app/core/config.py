# Core configuration for the Loan Origination Platform
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Central configuration management"""
    
    # Database
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/loan_los"
    
    # Loan Engine Config
    INTEREST_RATE: float = 12.0  # Annual interest rate (%)
    TENURE_MONTHS: int = 36
    KYC_THRESHOLD_SCORE: int = 80  # KYC must score >= 80
    CREDIT_SCORE_MIN: int = 650
    MAX_ACTIVE_LOANS: int = 5
    
    # Loan Calculation Limits
    MAX_EMI_PERCENTAGE_SALARIED: float = 50.0  # Max EMI = 50% of monthly income
    MAX_EMI_PERCENTAGE_SELF_EMPLOYED: float = 40.0  # Max EMI = 40% of monthly income
    MAX_LOAN_MULTIPLIER: float = 20.0  # Max loan = 20x monthly income
    
    # API Simulation
    API_TIMEOUT_PROBABILITY: float = 0.20  # 20% chance of timeout simulation
    
    # Age constraints
    MIN_AGE: int = 21
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
