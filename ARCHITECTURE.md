# Loan-LOS Architecture

## Overview

The Loan Origination System is designed as a layered architecture with clear separation of concerns:

1. **API Layer** (`Backend/app/api/routes.py`)
   - Handles HTTP endpoints: `/apply`, `/kyc/{id}`, `/credit/{id}`, `/eligibility/{id}`, `/admin`
   - Converts domain exceptions to HTTP status codes

2. **Service Layer** (`Backend/app/services/application.py`)
   - Implements business rules, validations, workflow transitions, and orchestration
   - Uses decorators (`safe_execute`) for exception management

3. **Workflow Layer** (`Backend/app/workflows/application_workflow.py`)
   - Defines valid status transitions
   - Provides guard clause to prevent invalid operations

4. **Domain Services** (`Backend/app/services/kyc.py`, `Backend/app/services/credit.py`, `Backend/app/services/eligibility.py`)
   - KYC and Credit services simulate external checks with deterministic test key support (e.g., `PASSKYC000`)

5. **Persistence Layer** (`Backend/app/repositories/application.py`)
   - SQLAlchemy repository pattern
   - CRUD operations and status updates

6. **Frontend** (`Frontend/app/page.tsx`) 
   - React + Next.js app with local state, async API calls and components for each section.
   - Includes form validation, step indicators, and error handling toasts.

## Data Flow

- Frontend POST `/api/apply` with payload:
  - `full_name`, `pan`, `mobile`, `dob`, `employment_type`, `monthly_income`, `loan_amount`
- Backend validates input and creates DRAFT application
- KYC -> Credit -> Eligibility enforces status transitions using `ApplicationWorkflow`

## Error Handling

1. **Input Validation** (frontend):
   - Empty/invalid fields rejected immediately.
   - Form-level and field-level errors shown red.

2. **API Validation** (backend):
   - Pydantic model errors -> HTTP 422
   - Business errors -> 400/409 via `LoanLOSException`

3. **Workflow Guard**:
   - Invalid transition -> `InvalidTransitionError` with message
   - e.g., `NOT_ELIGIBLE` cannot go to `CREDIT_CHECK_PENDING`

4. **Database Uniqueness**:
   - `PAN` unique constraint enforced.
   - `PASSKYC000` is a special test key allowing replay for demo.

## Failure Scenarios

- `PAN` already exists → fail with `Application with this PAN already exists`
- `Loan` > `20 * monthly_income` → validation error
- `KYC` score < threshold → sets `NOT_ELIGIBLE`, blocks credit
- `Credit` score < threshold or active loans too high → sets `NOT_ELIGIBLE`
- `Eligibility` fails by EMI or amount rules

## Frontend Theme

- Light/dark toggle updates `document.documentElement.classList`
- CSS uses global `.dark` rules and theme variables

## Scaling

- Add real external KYC/Credit services by swapping mocks with HTTP clients.
- Add authentication/roles in API router.
- Migrate to PostgreSQL with Alembic for migrations.
