import requests
import json

# Test registration endpoint
def test_registration():
    url = "http://localhost:8000/auth/register"
    
    # Test data
    test_user = {
        "username": "testuser123",
        "email": "testuser123@example.com",
        "full_name": "Test User",
        "password": "testpassword123",
        "role": "STUDENT",
        "grade_level": "10",
        "class_name": "10A"
    }
    
    print(f"Testing registration endpoint: {url}")
    print(f"Request data: {json.dumps(test_user, indent=2)}")
    
    try:
        response = requests.post(url, json=test_user, timeout=10)
        
        print(f"\nResponse Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        try:
            response_json = response.json()
            print(f"Response JSON: {json.dumps(response_json, indent=2)}")
        except:
            print(f"Response Text: {response.text}")
            
    except requests.exceptions.Timeout:
        print("ERROR: Request timed out - the server is not responding")
    except requests.exceptions.ConnectionError:
        print("ERROR: Could not connect to the server")
    except Exception as e:
        print(f"ERROR: {str(e)}")

if __name__ == "__main__":
    test_registration()
