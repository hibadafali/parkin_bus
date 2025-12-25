import requests
import json

BASE_URL = "http://localhost:5000/api/v1"

print("=" * 60)
print("Testing Bus Parking Management System API")
print("=" * 60)

# Test 1: Login as admin
print("\n1. Testing Login (Admin)...")
login_data = {
    "email": "admin@busparking.com",
    "password": "admin123"
}
response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
print(f"Status: {response.status_code}")
if response.status_code == 200:
    result = response.json()
    token = result['access_token']
    print("Login successful!")
    print(f"User: {result['user']['nom']} {result['user']['prenom']}")
    print(f"Role: {result['user']['role']}")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test 2: Get user profile
    print("\n2. Testing /me endpoint...")
    response = requests.get(f"{BASE_URL}/me", headers=headers)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print(f"Profile retrieved: {response.json()}")
    
    # Test 3: Get parking slots
    print("\n3. Testing /slots endpoint...")
    response = requests.get(f"{BASE_URL}/slots")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        slots = response.json()
        print(f"Found {len(slots)} parking slots")
    
    # Test 4: Bus entry
    print("\n4. Testing /entry endpoint...")
    entry_data = {"plate_number": "ABC123"}
    response = requests.post(f"{BASE_URL}/entry", json=entry_data)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print(f"Bus entry recorded: {response.json()}")
    else:
        print(f"Entry failed: {response.text}")
    
    # Test 5: Check slots again
    print("\n5. Checking slots after entry...")
    response = requests.get(f"{BASE_URL}/slots")
    if response.status_code == 200:
        slots = response.json()
        occupied = [s for s in slots if s['is_occupied']]
        print(f"Occupied slots: {len(occupied)}")
        if occupied:
            print(f"Slot {occupied[0]['number']}: {occupied[0]['bus_plate']}")
    
    # Test 6: Bus exit
    print("\n6. Testing /exit endpoint...")
    exit_data = {"plate_number": "ABC123"}
    response = requests.post(f"{BASE_URL}/exit", json=exit_data)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print("Bus exit recorded!")
        print(f"Duration: {result.get('duration_hours', 0)} hours")
        print(f"Fee: {result.get('fee', 0)} MAD")
    else:
        print(f"Exit failed: {response.text}")
    
else:
    print(f"Login failed: {response.json()}")

print("\n" + "=" * 60)
print("All tests completed!")
print("=" * 60)
