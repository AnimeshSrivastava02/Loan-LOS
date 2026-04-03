import logging
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

logger = logging.getLogger(__name__)


class LoanLOSException(Exception):
    """Base exception for Loan LOS platform"""
    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class InvalidTransitionError(LoanLOSException):
    """Raised when workflow transition is invalid"""
    def __init__(self, message: str):
        super().__init__(message, status_code=409)


class ValidationError(LoanLOSException):
    """Raised for validation failures"""
    def __init__(self, message: str):
        super().__init__(message, status_code=422)


class ApplicationNotFoundError(LoanLOSException):
    """Raised when application is not found"""
    def __init__(self, application_id: int):
        message = f"Application with ID {application_id} not found"
        super().__init__(message, status_code=404)


class ServiceTimeoutError(LoanLOSException):
    """Raised when external service times out"""
    def __init__(self, service_name: str):
        message = f"{service_name} service timed out"
        super().__init__(message, status_code=503)


class DatabaseError(LoanLOSException):
    """Raised for database operation failures"""
    def __init__(self, message: str):
        super().__init__(message, status_code=500)


def register_exception_handlers(app: FastAPI):
    """Register global exception handlers"""
    
    @app.exception_handler(LoanLOSException)
    async def loan_los_exception_handler(request: Request, exc: LoanLOSException):
        logger.error(f"LoanLOS Exception: {exc.message}")
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "status": "error",
                "message": exc.message,
                "data": None
            }
        )
    
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        logger.error(f"Validation Error: {exc.errors()}")
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "status": "error",
                "message": "Request validation failed",
                "data": exc.errors()
            }
        )
    
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        """Catch-all for unexpected errors"""
        logger.exception(f"Unexpected error: {str(exc)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status": "error",
                "message": "An unexpected error occurred",
                "data": None
            }
        )
