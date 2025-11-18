"""
Test script for FastAPI Radio ISTIC endpoints
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_register():
    """Test user registration"""
    print("\n=== Testing Registration ===")
    data = {
        "firstName": "TestUser",
        "lastName": "Demo",
        "email": "testdemo@example.com",
        "password": "testpassword123",
        "field": "computer_science",
        "year": 2
    }
    try:
        response = requests.post(f"{BASE_URL}/api/auth/register", json=data)
        print(f"Status: {response.status_code}")
        try:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
        except:
            print(f"Response text: {response.text}")
        return response
    except Exception as e:
        print(f"Error: {e}")
        return None

def test_login():
    """Test user login"""
    print("\n=== Testing Login ===")
    data = {
        "email": "dhiaguetiti@gmail.com",
        "password": "radioistic2025"
    }
    try:
        response = requests.post(f"{BASE_URL}/api/auth/login", json=data)
        print(f"Status: {response.status_code}")
        try:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
        except:
            print(f"Response text: {response.text}")
        return response
    except Exception as e:
        print(f"Error: {e}")
        return None

def test_get_users(token):
    """Test get all users"""
    print("\n=== Testing Get Users ===")
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(f"{BASE_URL}/api/users?skip=0&limit=10", headers=headers)
        print(f"Status: {response.status_code}")
        users = response.json()
        print(f"Total users returned: {len(users)}")
        if users:
            print(f"First user: {json.dumps(users[0], indent=2)}")
        return response
    except Exception as e:
        print(f"Error: {e}")
        return None

def test_get_me(token):
    """Test get current user"""
    print("\n=== Testing Get Current User ===")
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(f"{BASE_URL}/api/auth/me", headers=headers)
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response
    except Exception as e:
        print(f"Error: {e}")
        return None

if __name__ == "__main__":
    print("=" * 50)
    print("Radio ISTIC API Tests")
    print("=" * 50)
    
    # Test registration (might fail if user exists)
    test_register()
    
    # Test login
    login_response = test_login()
    if login_response and login_response.status_code == 200:
        token = login_response.json().get("access_token")
        if token:
            # Test protected endpoints
            test_get_me(token)
            test_get_users(token)
    
    print("\n" + "=" * 50)
    print("Tests completed!")
    print("=" * 50)
