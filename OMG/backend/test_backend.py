"""
Quick diagnostic script to test CSPRO backend
"""
import requests
import json

BASE_URL = "http://localhost:5000"

print("=" * 60)
print("CSPRO Backend Diagnostic Test")
print("=" * 60)

# Test 1: Check if server is running
print("\n[TEST 1] Checking if server is running...")
try:
    response = requests.get(BASE_URL)
    print(f"✅ Server is running (Status: {response.status_code})")
except Exception as e:
    print(f"❌ Server is not running: {e}")
    exit(1)

# Test 2: Test login with admin credentials
print("\n[TEST 2] Testing admin login...")
session = requests.Session()
try:
    response = session.post(
        f"{BASE_URL}/api/login",
        json={"username": "admin", "password": "admin123"},
        headers={"Content-Type": "application/json"}
    )
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.json().get('success'):
        print("✅ Admin login successful!")
    else:
        print("❌ Admin login failed!")
except Exception as e:
    print(f"❌ Login request failed: {e}")

# Test 3: Check current user
print("\n[TEST 3] Checking current user...")
try:
    response = session.get(f"{BASE_URL}/api/current-user")
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        print("✅ Session is maintained!")
    else:
        print("❌ Not authenticated")
except Exception as e:
    print(f"❌ Request failed: {e}")

# Test 4: Test dashboard stats
print("\n[TEST 4] Testing dashboard stats...")
try:
    response = session.get(f"{BASE_URL}/api/dashboard/stats")
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        print("✅ Dashboard stats working!")
    else:
        print("❌ Dashboard stats failed")
except Exception as e:
    print(f"❌ Request failed: {e}")

# Test 5: Test user login
print("\n[TEST 5] Testing user login...")
session2 = requests.Session()
try:
    response = session2.post(
        f"{BASE_URL}/api/login",
        json={"username": "user", "password": "user123"},
        headers={"Content-Type": "application/json"}
    )
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.json().get('success'):
        print("✅ User login successful!")
    else:
        print("❌ User login failed!")
except Exception as e:
    print(f"❌ Login request failed: {e}")

print("\n" + "=" * 60)
print("Diagnostic test complete!")
print("=" * 60)
