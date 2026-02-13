"""Authentication helper for team login/registration."""
import requests
import json
from config import API_BASE_URL, TEAM_NAME


def register_team(team_name: str, password: str) -> dict:
    """Register a new team."""
    url = f"{API_BASE_URL}/auth/register"
    data = {
        "team_name": team_name,
        "password": password
    }
    
    try:
        response = requests.post(url, json=data)
        if response.status_code == 201:
            result = response.json()
            print(f"✅ Team registered successfully!")
            print(f"   Team: {result['team_name']}")
            print(f"   Team ID: {result['team_id']}")
            return result
        else:
            print(f"❌ Registration failed: {response.json().get('detail', 'Unknown error')}")
            return None
    except Exception as e:
        print(f"❌ Error during registration: {e}")
        return None


def login_team(team_name: str, password: str) -> dict:
    """Login with existing team credentials."""
    url = f"{API_BASE_URL}/auth/login"
    data = {
        "team_name": team_name,
        "password": password
    }
    
    try:
        response = requests.post(url, json=data)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Login successful!")
            print(f"   Team: {result['team_name']}")
            print(f"   Team ID: {result['team_id']}")
            return result
        else:
            print(f"❌ Login failed: {response.json().get('detail', 'Unknown error')}")
            return None
    except Exception as e:
        print(f"❌ Error during login: {e}")
        return None


def get_auth_headers(token: str) -> dict:
    """Get authorization headers."""
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }


def check_team_status(token: str) -> dict:
    """Check current team status and scores."""
    url = f"{API_BASE_URL}/tasks/status"
    headers = get_auth_headers(token)
    
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        print(f"❌ Error checking status: {e}")
        return None


if __name__ == "__main__":
    print("=== Team Authentication Test ===\n")
    
    # Try to login first, if fails then register
    team_name = input("Enter team name (default: TestTeam): ").strip() or TEAM_NAME
    password = input("Enter password (default: password123): ").strip() or "password123"
    
    print("\nAttempting login...")
    result = login_team(team_name, password)
    
    if not result:
        print("\nTeam not found. Registering new team...")
        result = register_team(team_name, password)
    
    if result:
        print("\n=== Team Information ===")
        print(f"Team Name: {result['team_name']}")
        print(f"Team ID: {result['team_id']}")
        print(f"Token: {result['access_token'][:50]}...")
        
        # Check status
        print("\n=== Checking Task Status ===")
        status = check_team_status(result['access_token'])
        if status:
            print(json.dumps(status, indent=2))
