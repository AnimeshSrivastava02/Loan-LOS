# Loan Origination System (Loan-LOS)

A modern, full-stack loan origination MVP built with **Next.js** (frontend) and **FastAPI** (backend). Implements a complete workflow for loan application processing with KYC verification, credit checks, and eligibility determination.

## Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Tech Stack](#tech-stack)
- [Installation](#installation)
- [Running the Application](#running-the-application)
- [API Endpoints](#api-endpoints)
- [Workflow & State Machine](#workflow--state-machine)
- [Validation Rules](#validation-rules)
- [Error Handling](#error-handling)
- [Testing](#testing)
- [Deployment](#deployment)

## Features

### Application Management
- Create loan applications with comprehensive user data collection
- Real-time form validation with inline error messages
- Application status tracking throughout workflow

### Workflow Processing
- Step-gated workflow: Apply → KYC → Credit → Eligibility
- State machine enforcement preventing invalid transitions
- Deterministic test mode with `PASSKYC000` PAN for reproducible testing

### KYC & Credit Assessment
- Mock KYC service with configurable threshold scoring
- Mock Credit Bureau service with credit score and active loan tracking
- Automatic approval/rejection based on thresholds

### Eligibility Engine
- EMI calculation based on income and loan amount
- Salaried vs. Self-Employed classification rules
- Fixed tenure (36 months) and interest rate (12% p.a.) computation
- Loan amount approval based on employment type constraints

### User Experience
- Modern glassmorphic UI with Tailwind CSS
- Dark/Light theme toggle with full app reactivity
- Toast notifications for all operations (success, error, info)
- Responsive design for desktop and mobile
- Admin dashboard to view all applications

## Project Structure

```
Loan-LOS/
├── Backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes.py                 # FastAPI endpoints
│   │   ├── core/
│   │   │   ├── config.py                 # Configuration & settings
│   │   │   ├── enums.py                  # Status & type enums
│   │   │   ├── exceptions.py             # Custom exceptions
│   │   │   └── logger.py                 # Logging setup
│   │   ├── db/
│   │   │   └── database.py               # SQLAlchemy connection
│   │   ├── models/
│   │   │   └── application.py            # Application, KYC, Credit models
│   │   ├── repositories/
│   │   │   └── application.py            # CRUD operations
│   │   ├── schemas/
│   │   │   └── application.py            # Pydantic request/response
│   │   ├── services/
│   │   │   ├── application.py            # Main business logic orchestrator
│   │   │   ├── kyc.py                    # KYC verification service
│   │   │   ├── credit.py                 # Credit check service
│   │   │   └── eligibility.py            # Eligibility computation
│   │   └── workflows/
│   │       └── application_workflow.py   # Workflow state machine
│   ├── main.py                           # Application entry point
│   ├── requirements.txt                  # Python dependencies
│   ├── test_api.py                       # API test suite
│   ├── README.md                         # Backend documentation
│   └── ARCHITECTURE.md                   # Architecture details
│
├── Frontend/
│   ├── app/
│   │   ├── page.tsx                      # Main page with full UI
│   │   ├── layout.tsx                    # Root layout
│   │   └── globals.css                   # Global styles & theme
│   ├── package.json                      # Node dependencies
│   ├── tsconfig.json                     # TypeScript config
│   ├── tailwind.config.js                # Tailwind CSS config
│   ├── next.config.js                    # Next.js config
│   └── postcss.config.js                 # PostCSS config
│
├── README.md                             # This file
└── ARCHITECTURE.md                       # Full system architecture
```

## Tech Stack

### Backend
- **FastAPI**: Async Python web framework
- **SQLAlchemy**: ORM for database operations
- **Pydantic**: Data validation and serialization
- **SQLite**: Lightweight embedded database (dev/test)

### Frontend
- **Next.js 14**: React framework with App Router
- **TypeScript**: Static type safety
- **Tailwind CSS**: Utility-first styling
- **react-hot-toast**: Toast notifications
- **Fetch API**: HTTP client (no external dependencies)

## Installation

### Prerequisites
- Python 3.10+
- Node.js 18+
- Git
- Virtual environment tool (venv)

### Backend Setup

```bash
cd Backend

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt
```

### Frontend Setup

```bash
cd Frontend

# Install dependencies
npm install

# Verify Tailwind is configured
# Should see tailwind config present
```

## Running the Application

### Start Backend (Terminal 1)

```bash
cd Backend
venv\Scripts\activate  # Windows
uvicorn app.main:app --reload
```

Backend runs at: **http://127.0.0.1:8000**  
API Docs available at: **http://127.0.0.1:8000/docs**

### Start Frontend (Terminal 2)

```bash
cd Frontend
npm run dev
```

Frontend runs at: **http://localhost:3000**

### Access the App

Open http://localhost:3000 in your browser. Both backend and frontend must be running.

## API Endpoints

### 1. Create Application
```
POST /api/apply
Content-Type: application/json

{
  "full_name": "Animesh Kumar",
  "pan": "PASSKYC000",
  "mobile": "9560782511",
  "dob": "1998-05-12T00:00:00",
  "employment_type": "SALARIED",
  "monthly_income": 25000,
  "loan_amount": 100000
}

Response: { "status": "success", "data": { "id": 1, "status": "DRAFT" } }
```

### 2. Submit KYC
```
POST /api/kyc/{application_id}

Response: { "status": "success", "data": { "id": 1, "status": "KYC_COMPLETED", "kyc_score": 95 } }
```

### 3. Submit Credit Check
```
POST /api/credit/{application_id}

Response: { "status": "success", "data": { "id": 1, "status": "CREDIT_CHECK_COMPLETED", "credit_score": 750 } }
```

### 4. Check Eligibility
```
POST /api/eligibility/{application_id}

Response: { "status": "success", "data": { "id": 1, "status": "ELIGIBLE", "approved_amount": 100000, "emi": 2967 } }
```

### 5. List All Applications
```
GET /api/admin?skip=0&limit=100

Response: { "status": "success", "data": { "total": 5, "items": [...] } }
```

## Workflow & State Machine

### Valid Status Transitions

```
DRAFT
  ↓
KYC_PENDING → KYC_COMPLETED → CREDIT_CHECK_PENDING → CREDIT_CHECK_COMPLETED → ELIGIBLE
                ↓                                         ↓
            NOT_ELIGIBLE ← ← ← ← ← ← ← ← ← ← ← ← ← ← ← 
```

### Transition Rules

- **DRAFT → KYC_PENDING**: Triggered when submitting KYC
- **KYC_COMPLETED → CREDIT_CHECK_PENDING**: Only if KYC approved
- **CREDIT_CHECK_COMPLETED → ELIGIBLE**: Based on eligibility rules
- **Any → NOT_ELIGIBLE**: If KYC, Credit, or Eligibility fails

Invalid transitions are rejected with error message.

## Validation Rules

### Frontend Validation (Real-time)

| Field | Rule | Error Message |
|-------|------|---------------|
| Full Name | Non-empty, min 3 chars | "Full Name should be at least 3 characters." |
| PAN | Format `AAAAA9999A` (5 letters, 4 digits, 1 letter) | "PAN should match format AAAAA9999A." |
| Mobile | Exactly 10 digits | "Mobile should be 10 digits." |
| DOB | Valid date, age >= 18 | "Applicant must be at least 18 years old." |
| Monthly Income | Positive number | "Monthly Income must be a positive number." |
| Loan Amount | Positive number | "Loan Amount must be a positive number." |

### Backend Validation

- **Unique PAN**: No duplicate applications (except `PASSKYC000` for testing)
- **Loan Limit**: `loan_amount <= 20 * monthly_income`
- **Age Check**: Applicant age >= 21

## Error Handling

### HTTP Status Codes

| Code | Scenario |
|------|----------|
| 200 | Success |
| 400 | Business rule violation (loan limit, age, etc.) |
| 409 | Duplicate PAN |
| 422 | Input validation error (bad format, missing fields) |
| 500 | Server error (unexpected exception) |

### Error Response Format

```json
{
  "status": "error",
  "message": "Application with this PAN already exists",
  "data": null
}
```

### Frontend Error Display

- **Toast notifications** for all errors with 3-second timeout
- **Inline field errors** for validation failures
- **API error panel** showing last error from endpoint
- **Form-level warnings** when submit is disabled

## Testing

### Run Backend Tests

```bash
cd Backend
python test_api.py
```

Tests cover:
- Application creation with valid/invalid data
- KYC submission and status updates
- Credit check with various scenarios
- Eligibility determination
- Admin listing

### Manual Testing with Frontend

1. **Success Path** (use `PASSKYC000`):
   - Submit application → KYC passes → Credit passes → Eligible

2. **Failure Path**:
   - Invalid data → Form blocks submit
   - Duplicate PAN → API error toast
   - Low KYC score → Status becomes NOT_ELIGIBLE, credit locks

3. **Admin**:
   - Click "Fetch All Applications" to see all records

## Deployment

### Backend (Production)

```bash
# Use Gunicorn with Uvicorn workers
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

### Frontend (Production)

```bash
npm run build
npm run start
```

### Environment Variables

Create `.env.local` in both Backend and Frontend if needed:

**Backend/.env**
```
DATABASE_URL=sqlite:///./loan_los.db
LOG_LEVEL=INFO
KYC_THRESHOLD_SCORE=80
CREDIT_SCORE_MIN=650
API_TIMEOUT_PROBABILITY=0.2
```

**Frontend/.env.local**
```
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000/api
```

## Key Features Explained

### Deterministic Test Mode
- PAN `PASSKYC000` always passes KYC (score=95) and Credit (score=750)
- Allows repeatable testing without randomness
- Not allowed in production (for demo only)

### Theme Toggle
- Button in top-right switches between Light/Dark modes
- Uses Tailwind's `dark:` classes
- State persists in component (can be extended to localStorage)

### Toast Notifications
- `toast.success()` for successful operations
- `toast.error()` for failures
- `toast.info()` for info messages
- Auto-dismiss after 3 seconds

### Real-time Validation
- Errors shown as user types
- Submit button disabled when form invalid
- Clear red text under each field with error

## Troubleshooting

### Backend won't start

```
Error: Address already in use
Solution: Kill process on port 8000
netstat -ano | findstr :8000  (Windows)
taskkill /PID <PID> /F
```

### Frontend won't compile

```
Error: react not found
Solution: npm install
npm run dev
```

### API calls returning 422

```
Check DOB format: must be YYYY-MM-DDT00:00:00
Check PAN format: must be AAAAA9999A
```

## License

This project is provided as-is for educational purposes.

## Support

For issues or questions, refer to ARCHITECTURE.md for detailed system design.

