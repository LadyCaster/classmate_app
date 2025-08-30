import requests
import json

# Test login
def test_login():
    url = "http://localhost:8000/auth/login"
    data = {
        "username": "Daria",
        "password": "2435qswd"
    }
    
    response = requests.post(url, data=data)
    print(f"Login Status: {response.status_code}")
    
    if response.status_code == 200:
        token_data = response.json()
        print(f"Login Response: {json.dumps(token_data, indent=2)}")
        
        # Test /me endpoint
        token = token_data.get("access_token")
        if token:
            headers = {"Authorization": f"Bearer {token}"}
            me_response = requests.get("http://localhost:8000/users/me", headers=headers)
            print(f"\n/me Status: {me_response.status_code}")
            if me_response.status_code == 200:
                user_data = me_response.json()
                print(f"/me Response: {json.dumps(user_data, indent=2)}")
            else:
                print(f"/me Error: {me_response.text}")
    else:
        print(f"Login Error: {response.text}")

if __name__ == "__main__":
    test_login()
