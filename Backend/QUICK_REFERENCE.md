# Loan LOS Platform - Developer Quick Reference

## Start Here

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the server
python main.py

# 3. Test the API
python test_api.py

# 4. View API docs
# Swagger: http://localhost:8000/docs
# ReDoc: http://localhost:8000/redoc
```

---

## 📚 Key Files Reference

### Core Business Logic
- `app/services/application.py` - Main orchestrator
- `app/services/kyc.py` - KYC verification (abstract + mock)
- `app/services/credit.py` - Credit check (abstract + mock)
- `app/services/eligibility.py` - Loan eligibility & EMI calculation
- `app/workflows/application_workflow.py` - State machine

### API & Data
- `app/api/routes.py` - All endpoints
- `app/repositories/application.py` - Database access
- `app/models/application.py` - SQLAlchemy models
- `app/schemas/application.py` - Pydantic validation

### Configuration & Error Handling
- `app/core/config.py` - Settings & environment
- `app/core/enums.py` - Type-safe enums
- `app/core/exceptions.py` - Custom exceptions
- `app/core/logger.py` - Logging setup

### Database
- `app/db/database.py` - SQLAlchemy setup, session factory

---

## 🔄 Application Workflow States

```
DRAFT (initial)
  ↓
KYC_PENDING
  ├→ KYC_COMPLETED (if score >= 80)
  └→ NOT_ELIGIBLE (if score < 80) [FINAL]
    ↓
CREDIT_CHECK_PENDING
  ├→ CREDIT_CHECK_COMPLETED (if score >= 650 AND loans <= 5)
  └→ NOT_ELIGIBLE (if score < 650 OR loans > 5) [FINAL]
    ↓
ELIGIBLE or NOT_ELIGIBLE [FINAL]
```

---

## 💡 Common Tasks

### Add a New Endpoint

```python
# 1. Add route in app/api/routes.py
@router.post("/new-endpoint/{application_id}")
def new_endpoint(application_id: int, db: Session = Depends(get_db)):
    service = ApplicationService(db)
    result = service.new_method(application_id)
    return GenericResponse(status="success", message="...", data=result)

# 2. Add service method in app/services/application.py
@safe_execute
def new_method(self, application_id: int) -> dict:
    application = self.app_repo.get_by_id(application_id)
    # business logic
    return {"id": application_id, "status": "..."}
```

### Switch Mock to Real Service

```python
# In app/services/application.py __init__

# Current
self.kyc_service = MockKYCService()

# Change to
self.kyc_service = RealKYCService(api_key=settings.KYC_API_KEY)

# No other code changes needed!
```

### Add a New Workflow Step

```python
# 1. Add enum value in app/core/enums.py
class ApplicationStatus(str, Enum):
    NEW_STEP = "NEW_STEP"

# 2. Update workflow in app/workflows/application_workflow.py
VALID_TRANSITIONS = {
    ApplicationStatus.PREVIOUS_STEP: [ApplicationStatus.NEW_STEP],
    ApplicationStatus.NEW_STEP: [ApplicationStatus.NEXT_STEP],
}

# 3. Add service method following @safe_execute pattern
# 4. Add API endpoint
# 5. Done! Workflow safety automatic.
```

### Add Database Index

```python
# In app/models/application.py
class Application(Base):
    __tablename__ = "applications"
    
    # Add to __table_args__
    __table_args__ = (
        Index('idx_new_field', 'new_field'),  # ← Add this
    )
```

### Change Configuration

```python
# .env file
INTEREST_RATE=12
KYC_THRESHOLD_SCORE=80

# app/core/config.py (uses @validator if needed)
INTEREST_RATE: float = 12.0
KYC_THRESHOLD_SCORE: int = 80
```

---

## 🐛 Debugging Tips

### View Logs

```bash
# Console output (auto from logger)
python main.py

# File logs
tail -f logs/app.log

# Last N lines
tail -20 logs/app.log

# Grep for errors
grep ERROR logs/app.log
```

### Database Queries

```bash
# Connect to PostgreSQL
psql -h localhost -U postgres -d loan_los

# View tables
\dt

# Query applications
SELECT id, status, full_name FROM applications LIMIT 10;

# Exit
\q
```

### API Testing

```bash
# List all applications
curl http://localhost:8000/api/admin

# Get single application
curl http://localhost:8000/api/application/1

# Create application
curl -X POST http://localhost:8000/api/apply \
  -H "Content-Type: application/json" \
  -d '{"full_name":"John","pan":"AAABR5055K",...}'

# Submit KYC
curl -X POST http://localhost:8000/api/kyc/1

# Pretty print JSON
curl http://localhost:8000/api/admin | python -m json.tool
```

### Test Specific Endpoint

```python
# In test_api.py, run specific test function
import requests

response = requests.post(
    "http://localhost:8000/api/apply",
    json={
        "full_name": "Test User",
        "pan": "AAABR5055K",
        # ... more fields
    }
)

print(response.json())
```

---

## ⚠️ Common Mistakes to Avoid

❌ **Don't**: Query database directly in service
```python
# WRONG ❌
user = db.query(Application).filter(...).first()
```

✅ **Do**: Use repository pattern
```python
# CORRECT ✅
user = self.app_repo.get_by_id(app_id)
```

---

❌ **Don't**: Use raw strings for status
```python
# WRONG ❌
application.status = "kyc_pending"
```

✅ **Do**: Use enums
```python
# CORRECT ✅
application.status = ApplicationStatus.KYC_PENDING
```

---

❌ **Don't**: Skip workflow validation
```python
# WRONG ❌
self.app_repo.update_status(app_id, ApplicationStatus.ELIGIBLE)
```

✅ **Do**: Validate transition
```python
# CORRECT ✅
ApplicationWorkflow.ensure_valid_transition(current, next)
self.app_repo.update_status(app_id, next)
```

---

❌ **Don't**: Put business logic in API layer
```python
# WRONG ❌
@router.post("/kyc/{app_id}")
def submit_kyc(app_id: int):
    # Calculate loan eligibility
    emi = principal * rate / months
    # ...
```

✅ **Do**: Keep API layer thin
```python
# CORRECT ✅
@router.post("/kyc/{app_id}")
def submit_kyc(app_id: int):
    service = ApplicationService(db)
    result = service.submit_kyc(app_id)
    return GenericResponse(...)
```

---

❌ **Don't**: Ignore exceptions
```python
# WRONG ❌
try:
    operation()
except:
    pass  # Silent failure
```

✅ **Do**: Handle exceptions properly
```python
# CORRECT ✅
try:
    operation()
except LoanLOSException as e:
    logger.error(f"Operation failed: {e.message}")
    raise
except Exception as e:
    logger.exception(f"Unexpected error: {str(e)}")
    raise DatabaseError(str(e))
```

---

## 📊 Database Schema Quick Reference

```sql
-- Applications
id, full_name, pan*, mobile*, dob, employment_type, 
monthly_income, loan_amount, status*, approved_loan_amount, 
emi_amount, tenor_months, interest_rate, created_at*, updated_at

-- KYC Verifications
id, application_id*, status, kyc_score, verification_details, 
created_at, updated_at

-- Credit Checks
id, application_id*, status, credit_score, active_loans_count, 
decision_reason, created_at, updated_at

* = Indexed for performance
```

---

## 🔐 Validation Quick Reference

| Field | Type | Rules |
|-------|------|-------|
| PAN | String | Length = 10, alpha-numeric |
| Mobile | String | Length = 10, digits only |
| Age | Calculated | >= 21 |
| Loan | Float | <= 20x monthly_income |
| Income | Float | > 0 |
| Name | String | Non-empty |
| Employment | Enum | SALARIED or SELF_EMPLOYED |

---

## 📋 EMI Calculation Formula

```
EMI = P × [r(1+r)^n] / [(1+r)^n - 1]

P = Principal (loan amount)
r = Monthly interest rate (annual_rate / 12 / 100)
n = Number of months (36)

Example:
Loan = 500,000
Annual Rate = 12%
Months = 36

r = 12 / 12 / 100 = 0.01
EMI = 500,000 × [0.01(1.01)^36] / [(1.01)^36 - 1]
EMI ≈ 15,281.73
```

---

## 🚨 Error Codes Reference

| Code | Exception | Meaning |
|------|-----------|---------|
| 400 | ValidationError | Input validation failed |
| 404 | ApplicationNotFoundError | Application not found |
| 409 | InvalidTransitionError | Invalid workflow transition |
| 422 | RequestValidationError | Pydantic validation failed |
| 503 | ServiceTimeoutError | External service timeout |
| 500 | DatabaseError | Database operation failed |

All return:
```json
{
  "status": "error",
  "message": "...",
  "data": null
}
```

---

## 🔍 Quick Curl Examples

```bash
# Health check
curl http://localhost:8000/health

# Create application
curl -X POST http://localhost:8000/api/apply \
  -H "Content-Type: application/json" \
  -d '{
    "full_name":"John Doe",
    "pan":"AAABR5055K",
    "mobile":"9876543210",
    "dob":"1990-01-15T00:00:00",
    "employment_type":"SALARIED",
    "monthly_income":50000,
    "loan_amount":500000
  }'

# KYC submission
curl -X POST http://localhost:8000/api/kyc/1

# Credit check
curl -X POST http://localhost:8000/api/credit/1

# Eligibility check
curl -X POST http://localhost:8000/api/eligibility/1

# Get application
curl http://localhost:8000/api/application/1

# List applications
curl http://localhost:8000/api/admin?skip=0&limit=10

# Filter by status
curl http://localhost:8000/api/admin?status=ELIGIBLE
```

---

## 🛠️ Useful Commands

```bash
# Format code (install: pip install black)
black app/

# Type checking (install: pip install mypy)
mypy app/

# Lint (install: pip install flake8)
flake8 app/

# Run in development/watch mode
uvicorn app.main:app --reload

# Run on specific port
uvicorn app.main:app --port 8001

# Run with multiple workers
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app
```

---

## 📖 Documentation Access

| Topic | File |
|-------|------|
| Quick Start | README.md |
| Architecture | ARCHITECTURE.md |
| Deployment | DEPLOYMENT.md |
| Implementation Details | IMPLEMENTATION_SUMMARY.md |
| API Reference | README.md (API Endpoints section) |

---

## 🎯 Development Workflow

1. **Create/modify service methods** (business logic)
2. **Add/update repository methods** (if DB access needed)
3. **Update schemas** (if input/output changed)
4. **Add/update API endpoint** (if new feature)
5. **Update models** (if database schema changed)
6. **Add logging** (for important operations)
7. **Test with test_api.py** or curl
8. **Check logs** for any issues

---

## 💾 Database Operations

```python
# Save new record
new_app = self.app_repo.create(data)

# Retrieve record
app = self.app_repo.get_by_id(1)

# List records
apps, total = self.app_repo.list_all(skip=0, limit=100)

# Update status
app = self.app_repo.update_status(1, ApplicationStatus.ELIGIBLE)

# Rollback on error (automatic with context manager)
try:
    self.session.commit()
except:
    self.session.rollback()
    raise
```

---

## 🔄 Service Execution Pattern

```python
@safe_execute  # Error handling decorator
def your_method(self, param: int) -> dict:
    # 1. Retrieve data
    application = self.app_repo.get_by_id(param)
    
    # 2. Validate state
    ApplicationWorkflow.ensure_valid_transition(
        application.status, 
        ApplicationStatus.NEXT_STATE
    )
    
    # 3. Execute business logic
    result = perform_operation()
    
    # 4. Update state
    self.app_repo.update_status(param, ApplicationStatus.NEXT_STATE)
    
    # 5. Return structured result
    return {
        "id": param,
        "status": Application.NEXT_STATE.value,
        "message": "Operation completed",
        "data": result
    }
```

---

## ✅ Checklist Before Commit

- [ ] Code follows existing patterns
- [ ] Business logic in service layer
- [ ] DB access through repository
- [ ] Uses enums, not raw strings
- [ ] Includes @safe_execute decorator if needed
- [ ] Has logging for important operations
- [ ] Workflow validation called when needed
- [ ] Tests pass (python test_api.py)
- [ ] No hardcoded values (use config.py)
- [ ] Error handling is proper

---

**Happy coding!** The architecture is solid and ready for expansion.
