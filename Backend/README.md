# Loan Origination System (LOS) - Backend

A production-ready loan origination platform built with **FastAPI** and **PostgreSQL**. Provides complete workflow from customer onboarding through KYC verification, credit checks, to eligibility determination.

## 🎯 Features

- **Workflow Engine**: Strict state machine with mandatory transitions (DRAFT → KYC_PENDING → KYC_COMPLETED → CREDIT_CHECK_PENDING → CREDIT_CHECK_COMPLETED → ELIGIBLE/NOT_ELIGIBLE)
- **KYC Service**: Abstract base class with MockKYCService implementation (random score 0-100, threshold 80)
- **Credit Bureau Service**: Abstract base class with MockCibilService implementation (credit score 300-900, active loans check)
- **Eligibility Engine**: EMI calculation with employment-type-based EMI limits (Salaried: 50%, Self-employed: 40%)
- **Repository Pattern**: All database access encapsulated in repository layer
- **Global Exception Handling**: Centralized error handling with structured responses
- **Logging**: Comprehensive logging for KYC, credit checks, and eligibility decisions
- **API Timeout Simulation**: 20% probability of service timeout for realistic testing

## 📋 Tech Stack

- **Framework**: FastAPI 0.104.1
- **Database**: PostgreSQL (with SQLAlchemy ORM)
- **Validation**: Pydantic 2.5.0
- **Server**: Uvicorn 0.24.0
- **Python**: 3.8+

## 📁 Project Structure

```
Backend/
├── main.py                          # Entry point
├── requirements.txt                 # Dependencies
├── .env.example                     # Configuration template
└── app/
    ├── main.py                      # FastAPI application setup
    ├── core/
    │   ├── config.py               # Configuration management
    │   ├── enums.py                # Enums (ApplicationStatus, EmploymentType, etc.)
    │   ├── exceptions.py           # Custom exceptions & global handlers
    │   └── logger.py               # Logging configuration
    ├── db/
    │   └── database.py             # SQLAlchemy setup
    ├── models/
    │   └── application.py          # SQLAlchemy models (Application, KYC, CreditCheck)
    ├── schemas/
    │   └── application.py          # Pydantic request/response models
    ├── repositories/
    │   └── application.py          # Repository layer (ApplicationRepository, KYCRepository, CreditCheckRepository)
    ├── services/
    │   ├── kyc.py                  # Abstract KYCService & MockKYCService
    │   ├── credit.py               # Abstract CreditBureauService & MockCibilService
    │   ├── eligibility.py          # EligibilityEngine (EMI calculation)
    │   └── application.py          # ApplicationService (orchestrator with safe_execute)
    ├── workflows/
    │   └── application_workflow.py # Workflow state machine with transition validation
    └── api/
        └── routes.py               # FastAPI endpoints
```

## Getting Started

### Prerequisites
- Python 3.8+
- PostgreSQL (installed and running)

### 1. Install Dependencies

```bash
cd Backend
pip install -r requirements.txt
```

### 2. Setup PostgreSQL Database

#### Install PostgreSQL (if not already installed)

**Windows:**
- Download from https://www.postgresql.org/download/windows/
- Run installer, set password to 'password'

**Mac:**
```bash
brew install postgresql
brew services start postgresql
```

**Linux (Ubuntu):**
```bash
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

#### Create Database
```bash
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE loan_los;

# Create user (optional, uses postgres user by default)
CREATE USER loan_user WITH ENCRYPTED PASSWORD 'password';
GRANT ALL PRIVILEGES ON DATABASE loan_los TO loan_user;

# Exit
\q
```

### 3. Configure Environment

The `.env` file is already configured for PostgreSQL:
```
DATABASE_URL=postgresql://postgres:password@localhost:5432/loan_los
```

If you created a different user:
```
DATABASE_URL=postgresql://loan_user:password@localhost:5432/loan_los
```

### 4. Run the Server

```bash
python main.py
```

Server will start at `http://localhost:8000`

API Docs: `http://localhost:8000/docs` (Swagger UI)
Alternative Docs: `http://localhost:8000/redoc`

Server will start at `http://localhost:8000`

## 📚 API Endpoints

### Health Check
```http
GET /
GET /health
```

### Loan Application
```http
POST /api/apply
Content-Type: application/json

{
  "full_name": "John Doe",
  "pan": "AAABR5055K",
  "mobile": "9876543210",
  "dob": "1990-01-15T00:00:00",
  "employment_type": "SALARIED",
  "monthly_income": 50000.0,
  "loan_amount": 500000.0
}
```

**Response**:
```json
{
  "status": "success",
  "message": "Application created successfully in DRAFT status",
  "data": {
    "id": 1,
    "status": "DRAFT",
    "message": "Application created successfully in DRAFT status"
  }
}
```

### KYC Verification
```http
POST /api/kyc/{application_id}
```

**Response**:
```json
{
  "status": "success",
  "message": "KYC verification completed: KYC verification successful",
  "data": {
    "id": 1,
    "status": "KYC_COMPLETED",
    "kyc_score": 85.43,
    "message": "KYC verification completed: KYC verification successful"
  }
}
```

### Credit Check
```http
POST /api/credit/{application_id}
```

**Response**:
```json
{
  "status": "success",
  "message": "Credit check completed: Credit check passed",
  "data": {
    "id": 1,
    "status": "CREDIT_CHECK_COMPLETED",
    "credit_score": 720,
    "message": "Credit check completed: Credit check passed"
  }
}
```

### Eligibility Check
```http
POST /api/eligibility/{application_id}
```

**Response**:
```json
{
  "status": "success",
  "message": "Loan approved: Eligible for loan",
  "data": {
    "id": 1,
    "status": "ELIGIBLE",
    "eligible": true,
    "approved_amount": 500000.0,
    "emi": 15281.73,
    "message": "Eligible for loan"
  }
}
```

### List Applications
```http
GET /api/admin?skip=0&limit=100&status=ELIGIBLE
```

### Get Application Details
```http
GET /api/application/{application_id}
```

## 🔒 Application Status Workflow

```
DRAFT
  ↓ (POST /kyc)
KYC_PENDING
  ├→ KYC_COMPLETED (if score >= 80)
  └→ NOT_ELIGIBLE (if score < 80)
    ↓ (POST /credit)
CREDIT_CHECK_PENDING
  ├→ CREDIT_CHECK_COMPLETED (if score >= 650 AND loans <= 5)
  └→ NOT_ELIGIBLE (if score < 650 OR loans > 5)
    ↓ (POST /eligibility)
ELIGIBLE / NOT_ELIGIBLE (final)
```

## 💰 Eligibility Rules

### EMI Calculation (36-month tenure at 12% interest)
```
EMI = P × [r(1+r)^n] / [(1+r)^n - 1]
where: P = Loan amount, r = Monthly rate, n = 36 months
```

### Salaried Applicants
- **Max EMI**: 50% of monthly income
- **Max Loan**: 20× monthly income

### Self-Employed Applicants
- **Max EMI**: 40% of monthly income
- **Max Loan**: 20× monthly income

## 🔐 Validation Rules

| Field | Rules |
|-------|-------|
| PAN | Exactly 10 characters, alphanumeric |
| Mobile | Exactly 10 digits |
| Age | Must be >= 21 |
| Loan Amount | <= 20× monthly income |
| Employment Type | SALARIED or SELF_EMPLOYED |

## 🧪 Testing the Workflow

### Complete Happy Path
```bash
# 1. Create application
curl -X POST http://localhost:8000/api/apply \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Alice Johnson",
    "pan": "AAAPJ1234K",
    "mobile": "9999999999",
    "dob": "1992-05-20T00:00:00",
    "employment_type": "SALARIED",
    "monthly_income": 75000,
    "loan_amount": 750000
  }'

# 2. Submit KYC
curl -X POST http://localhost:8000/api/kyc/1

# 3. Submit Credit Check
curl -X POST http://localhost:8000/api/credit/1

# 4. Check Eligibility
curl -X POST http://localhost:8000/api/eligibility/1

# 5. Get Application Details
curl http://localhost:8000/api/application/1

# 6. List All Applications
curl http://localhost:8000/api/admin
```

## 📊 Database Schema

### Applications Table
```sql
- id (PK)
- full_name, pan (UNIQUE, INDEXED), mobile (INDEXED)
- dob, employment_type, monthly_income, loan_amount
- status (ENUM, INDEXED)
- approved_loan_amount, emi_amount, tenor_months, interest_rate
- created_at (INDEXED), updated_at
```

### KYC Verifications Table
```sql
- id (PK)
- application_id (FK, UNIQUE)
- status, kyc_score, verification_details
- created_at, updated_at
```

### Credit Checks Table
```sql
- id (PK)
- application_id (FK, UNIQUE)
- status, credit_score, active_loans_count, decision_reason
- created_at, updated_at
```

## 🛡️ Error Handling

All responses follow a consistent structure:

**Success**:
```json
{
  "status": "success",
  "message": "...",
  "data": {...}
}
```

**Error**:
```json
{
  "status": "error",
  "message": "...",
  "data": null
}
```

### Exception Types
- `ValidationError` (422): Input validation failed
- `InvalidTransitionError` (409): Invalid workflow transition
- `ApplicationNotFoundError` (404): Application not found
- `ServiceTimeoutError` (503): External service timeout
- `DatabaseError` (500): Database operation failed

## 🔍 Logging

Logs are written to:
- **Console**: INFO+ level
- **File**: `logs/app.log` (DEBUG+ level, rotating)

### Key Log Events
- KYC verification start/completion
- Credit check start/completion
- Eligibility decision
- Workflow transitions
- Database operations
- Errors and exceptions

## ⚙️ Configuration (app/core/config.py)

```python
INTEREST_RATE = 12.0              # Annual interest (%)
TENURE_MONTHS = 36                 # Loan tenor
KYC_THRESHOLD_SCORE = 80          # Min KYC score
CREDIT_SCORE_MIN = 650            # Min credit score
MAX_ACTIVE_LOANS = 5              # Max concurrent loans
MAX_EMI_PERCENTAGE_SALARIED = 50  # % of income for salaried
MAX_EMI_PERCENTAGE_SELF_EMPLOYED = 40  # % for self-employed
MAX_LOAN_MULTIPLIER = 20.0        # Max loan = 20x income
API_TIMEOUT_PROBABILITY = 0.20    # 20% chance of timeout
MIN_AGE = 21                      # Minimum age
```

## 🏗️ Architecture Patterns

- **Layered Architecture**: API → Service → Repository → DB
- **Service Abstraction**: KYCService and CreditBureauService as abstract base classes
- **Safe Execution**: `@safe_execute` decorator for error handling in services
- **Workflow State Machine**: Centralized transition validation
- **Repository Pattern**: All DB queries encapsulated
- **Exception Hierarchy**: Custom exceptions for different failure modes
- **Configuration Management**: Centralized settings via Pydantic

## 📝 Notes

- Mock services generate realistic data for testing
- No real KYC or credit bureau integration (mock implementations)
- 20% API timeout probability for chaos testing
- SQLAlchemy models include timestamps and strategic indexes
- All endpoints protected by validation and error handling
- Workflow transitions are mandatory and strictly enforced

## 🚦 Production Readiness

- ✅ Proper exception handling and global error handlers
- ✅ Comprehensive logging with rotation
- ✅ Database connection pooling via SQLAlchemy
- ✅ Request validation with Pydantic
- ✅ CORS enabled for frontend integration
- ✅ Structured response format
- ✅ Enum usage (no raw strings)
- ✅ Repository pattern for testability
- ✅ State machine for workflow safety
- ⚠️ Ready for unit/integration testing (test suite not included)

## 🤝 Contributing

Follow the established architecture:
1. Keep API routes simple (route only)
2. Place business logic in services
3. Encapsulate all DB access in repositories
4. Use enums instead of raw strings
5. Add logging for important operations
6. Always handle exceptions properly

---

**Ready to run!** All dependencies, configurations, and code are production-ready.
