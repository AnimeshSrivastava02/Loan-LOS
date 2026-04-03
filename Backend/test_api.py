#!/usr/bin/env python
"""
Quick test script to verify the Loan LOS Platform API
Run after starting the server: python test_api.py
"""
import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000"


def print_response(response, title="Response"):
    """Pretty print API response"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Status Code: {response.status_code}")
    try:
        print(json.dumps(response.json(), indent=2))
    except:
        print(response.text)


def test_health_check():
    """Test health check endpoints"""
    print("\n🔍 Testing Health Checks...")
    
    # Root endpoint
    response = requests.get(f"{BASE_URL}/")
    print_response(response, "GET /")
    
    # Health endpoint
    response = requests.get(f"{BASE_URL}/health")
    print_response(response, "GET /health")


def test_loan_application():
    """Test creating a loan application"""
    print("\n🔍 Testing Loan Application Creation...")
    
    # Calculate DOB (35 years old)
    dob = datetime.now() - timedelta(days=35*365)
    
    payload = {
        "full_name": "John Doe",
        "pan": "AAABR5055K",
        "mobile": "9876543210",
        "dob": dob.isoformat(),
        "employment_type": "SALARIED",
        "monthly_income": 50000.0,
        "loan_amount": 500000.0
    }
    
    response = requests.post(
        f"{BASE_URL}/api/apply",
        json=payload
    )
    print_response(response, "POST /api/apply")
    
    if response.status_code == 200:
        app_id = response.json()["data"]["id"]
        return app_id
    return None


def test_kyc(app_id):
    """Test KYC verification"""
    if not app_id:
        print("❌ No application ID to test KYC")
        return
    
    print(f"\n🔍 Testing KYC Verification for Application {app_id}...")
    
    response = requests.post(
        f"{BASE_URL}/api/kyc/{app_id}"
    )
    print_response(response, f"POST /api/kyc/{app_id}")
    return response.status_code == 200


def test_credit_check(app_id):
    """Test credit check"""
    if not app_id:
        print("❌ No application ID to test credit check")
        return
    
    print(f"\n🔍 Testing Credit Check for Application {app_id}...")
    
    response = requests.post(
        f"{BASE_URL}/api/credit/{app_id}"
    )
    print_response(response, f"POST /api/credit/{app_id}")
    return response.status_code == 200


def test_eligibility(app_id):
    """Test eligibility check"""
    if not app_id:
        print("❌ No application ID to test eligibility")
        return
    
    print(f"\n🔍 Testing Eligibility Check for Application {app_id}...")
    
    response = requests.post(
        f"{BASE_URL}/api/eligibility/{app_id}"
    )
    print_response(response, f"POST /api/eligibility/{app_id}")


def test_get_application(app_id):
    """Test getting application details"""
    if not app_id:
        print("❌ No application ID to retrieve")
        return
    
    print(f"\n🔍 Testing Get Application Details for ID {app_id}...")
    
    response = requests.get(
        f"{BASE_URL}/api/application/{app_id}"
    )
    print_response(response, f"GET /api/application/{app_id}")


def test_list_applications():
    """Test listing applications"""
    print("\n🔍 Testing List Applications...")
    
    response = requests.get(
        f"{BASE_URL}/api/admin",
        params={"skip": 0, "limit": 10}
    )
    print_response(response, "GET /api/admin?skip=0&limit=10")


def test_error_cases():
    """Test error handling"""
    print("\n🔍 Testing Error Cases...")
    
    # Invalid PAN (too short)
    print("\n--- Testing Invalid PAN ---")
    payload = {
        "full_name": "Jane Doe",
        "pan": "AAA",  # Invalid - too short
        "mobile": "9999999999",
        "dob": (datetime.now() - timedelta(days=25*365)).isoformat(),
        "employment_type": "SALARIED",
        "monthly_income": 50000,
        "loan_amount": 500000
    }
    response = requests.post(f"{BASE_URL}/api/apply", json=payload)
    print_response(response, "POST /api/apply (Invalid PAN)")
    
    # Invalid mobile (too short)
    print("\n--- Testing Invalid Mobile ---")
    payload = {
        "full_name": "Jane Doe",
        "pan": "AAABR5055L",
        "mobile": "999",  # Invalid - too short
        "dob": (datetime.now() - timedelta(days=25*365)).isoformat(),
        "employment_type": "SALARIED",
        "monthly_income": 50000,
        "loan_amount": 500000
    }
    response = requests.post(f"{BASE_URL}/api/apply", json=payload)
    print_response(response, "POST /api/apply (Invalid Mobile)")
    
    # Underage applicant
    print("\n--- Testing Underage Applicant ---")
    dob = datetime.now() - timedelta(days=18*365)  # 18 years old
    payload = {
        "full_name": "Young Person",
        "pan": "AAABR5055M",
        "mobile": "8888888888",
        "dob": dob.isoformat(),
        "employment_type": "SALARIED",
        "monthly_income": 50000,
        "loan_amount": 500000
    }
    response = requests.post(f"{BASE_URL}/api/apply", json=payload)
    print_response(response, "POST /api/apply (Underage)")
    
    # Loan amount exceeds limit
    print("\n--- Testing Loan Exceeds Limit ---")
    payload = {
        "full_name": "Over Ambitious",
        "pan": "AAABR5055N",
        "mobile": "7777777777",
        "dob": (datetime.now() - timedelta(days=30*365)).isoformat(),
        "employment_type": "SALARIED",
        "monthly_income": 50000,
        "loan_amount": 2000000  # 40x income (exceeds 20x limit)
    }
    response = requests.post(f"{BASE_URL}/api/apply", json=payload)
    print_response(response, "POST /api/apply (Loan Exceeds Limit)")


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("LOAN LOS PLATFORM - API TEST SUITE")
    print("="*60)
    
    try:
        # Test health
        test_health_check()
        
        # Test complete workflow
        print("\n" + "="*60)
        print("🔄 TESTING COMPLETE WORKFLOW")
        print("="*60)
        
        app_id = test_loan_application()
        
        if app_id:
            # Complete happy path only if KYC passes
            if test_kyc(app_id):
                # Try credit check only if in correct state
                if test_credit_check(app_id):
                    test_eligibility(app_id)
            
            test_get_application(app_id)
            test_list_applications()
        
        # Test error cases
        print("\n" + "="*60)
        print("🚨 TESTING ERROR HANDLING")
        print("="*60)
        test_error_cases()
        
        print("\n" + "="*60)
        print("✅ TEST SUITE COMPLETED")
        print("="*60)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to server!")
        print("Make sure the server is running: python main.py")
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")


if __name__ == "__main__":
    main()
