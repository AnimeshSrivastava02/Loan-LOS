from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db.database import init_db
from app.core.exceptions import register_exception_handlers
from app.core.logger import get_logger
from app.api.routes import router

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle events for FastAPI application"""
    # Startup
    logger.info("Loan LOS Platform starting...")
    try:
        init_db()
        logger.info("✅ Database initialized successfully")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    logger.info("🛑 Loan LOS Platform shutting down...")


# Create FastAPI application
app = FastAPI(
    title="Loan Origination System (LOS)",
    description="A production-ready loan origination platform with KYC, Credit Check, and Eligibility Engine",
    version="1.0.0",
    lifespan=lifespan
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register global exception handlers
register_exception_handlers(app)


# Include routers
app.include_router(router)


@app.get("/", tags=["health"])
def root():
    """Health check endpoint"""
    return {
        "status": "success",
        "message": "Loan LOS Platform is running",
        "service": "Loan Origination System",
        "version": "1.0.0"
    }


@app.get("/health", tags=["health"])
def health_check():
    """Detailed health check with service status"""
    return {
        "status": "success",
        "message": "All services operational",
        "services": {
            "api": "operational",
            "database": "operational",
            "kyc_service": "mock (operational)",
            "credit_service": "mock (operational)",
            "workflow_engine": "operational"
        }
    }


if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting Loan LOS Platform...")
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
