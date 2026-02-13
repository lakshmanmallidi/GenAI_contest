import requests

# Get team info first to check what we have
print("Getting team info from browser storage...")
print("\nOption 1: Use the token from your browser")
print("In the browser console, type: localStorage.getItem('token')")
print("\nOption 2: Try login with different team codes\n")

# Try multiple possible team codes
possible_codes = ["M2QXRJ"]

for team_code in possible_codes:
    login_url = "http://localhost:5000/api/auth/login"
    login_data = {
        "team_code": team_code  # Only team_code is required for login
    }
    
    print(f"Trying team_code: {team_code}...")
    try:
        login_response = requests.post(login_url, json=login_data, timeout=5)
    except requests.exceptions.RequestException as e:
        print(f"  ✗ Connection error: {e}")
        continue
    
    print(f"  Status code: {login_response.status_code}")
    
    if login_response.status_code == 200:
        response_data = login_response.json()
        print(f"✓ Successfully logged in with code: {team_code}")
        
        token = response_data.get("access_token")
        team_id = response_data.get("team_id")  # Direct field, not nested
        team_name = response_data.get("team_name")
        
        print(f"  Token: {token[:20] if token else 'None'}...")
        print(f"  Team ID: {team_id}")
        print(f"  Team Name: {team_name}")
        
        if not team_id:
            print("  ERROR: No team_id in response! Cannot proceed.")
            break
        
        # Now claim a token
        claim_url = "http://localhost:5000/api/tasks/tokens/claim"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}"
        }
        
        # Test with TOKEN_X7K9P2
        claim_data = {
            "team_id": str(team_id),  # Convert UUID to string
            "team_name": team_name,
            "token": "TOKEN_X7K9P2"
        }
        
        print("\n  Attempting to claim TOKEN_X7K9P2...")
        claim_response = requests.post(claim_url, json=claim_data, headers=headers)
        print(f"  Status: {claim_response.status_code}")
        print(f"  Response: {claim_response.json()}")
        
        # Try TOKEN_Q4M8N1
        claim_data["token"] = "TOKEN_Q4M8N1"
        print("\n  Attempting to claim TOKEN_Q4M8N1...")
        claim_response = requests.post(claim_url, json=claim_data, headers=headers)
        print(f"  Response: {claim_response.json()}")
        
        # Try TOKEN_R5J3W6
        claim_data["token"] = "TOKEN_R5J3W6"
        print("\n  Attempting to claim TOKEN_R5J3W6...")
        claim_response = requests.post(claim_url, json=claim_data, headers=headers)
        print(f"  Response: {claim_response.json()}")
        
        break
    else:   
        print(f"  ✗ Failed")
else:
    print("\nCouldn't login with any of the tried codes.")
