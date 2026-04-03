# Loan Origination System (Loan-LOS)

This repository contains a full loan origination MVP with frontend (Next.js + Tailwind) and backend (FastAPI + SQLAlchemy).

## Project Structure

- `Backend/` : Python backend API, services, repositories, models, workflows, and docs
- `Frontend/` : Next.js + TypeScript frontend app with API workflow UI

## Quick Start

### Backend

```bash
cd Backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend

```bash
cd Frontend
npm install
npm run dev
```

Open http://localhost:3000 and http://127.0.0.1:8000/docs.

## Main Features

- Application creation with required fields (Full Name, PAN, Mobile, DOB, Employment type, Income, Loan Amount)
- KYC / Credit / Eligibility workflow with step gating
- API response display and status updates
- Built-in form validation and toast error handling
- Admin endpoint listing all applications
- Dark/Light theme toggle

## Validation Rules

- Full name non-empty, min length 3
- PAN format: `AAAAA9999A`, uppercase letters
- Mobile: exactly 10 digits
- DOB: valid date, age >= 18
- Monthly income and loan amount: positive number
- Loan may not exceed 20x monthly income (back-end rule)

## Error Handling

- Request validation errors return readable messages via toasts
- Backend returns `422` for bad input
- Backend returns `400`/`409` for duplicates and business rules
- UI shows red alerts for API failures
- Logs are available in backend console for debugging

## Testing

`Backend/test_api.py` contains API tests for apply, kyc, credit and eligibility flows.

## Notes

- `PASSKYC000` is a deterministic test PAN for KYC+Credit approval paths.
- This project intentionally uses consistent workflow states and transition guards.
