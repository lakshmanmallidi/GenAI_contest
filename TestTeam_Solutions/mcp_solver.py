"""MCP Task Solver - Register team and vote for favorite food."""
import requests
from config import API_BASE_URL


def register_with_mcp(team_id: str, team_name: str, auth_token: str):
    """Register team using MCP tool (via REST endpoint)."""
    url = f"{API_BASE_URL}/tasks/mcp/register"
    headers = {
        "Authorization": f"Bearer {auth_token}",
        "Content-Type": "application/json"
    }
    data = {
        "team_id": team_id,
        "team_name": team_name
    }
    
    try:
        response = requests.post(url, headers=headers, json=data)
        result = response.json()
        
        print("=== MCP Tool: Register Team ===")
        print(f"Status: {result.get('message', 'Unknown')}")
        
        if result.get('success'):
            print(f"✅ Registration successful!")
            print(f"   Points earned: {result.get('points_earned', 0)}")
            print(f"   Total MCP points: {result.get('total_points', 0)}")
            return True
        else:
            print(f"ℹ️  {result.get('message')}")
            return False
            
    except Exception as e:
        print(f"❌ Error during MCP registration: {e}")
        return False


def vote_favorite_food(team_id: str, team_name: str, choice: int, auth_token: str):
    """Vote for favorite food using MCP tool."""
    url = f"{API_BASE_URL}/tasks/mcp/vote"
    headers = {
        "Authorization": f"Bearer {auth_token}",
        "Content-Type": "application/json"
    }
    data = {
        "team_id": team_id,
        "team_name": team_name,
        "choice": choice
    }
    
    food_choices = {1: "Pizza", 2: "Burger", 3: "Biryani", 4: "Pasta"}
    
    try:
        response = requests.post(url, headers=headers, json=data)
        result = response.json()
        
        print(f"\n=== MCP Tool: Vote Favorite Food ===")
        print(f"Your choice: {choice} - {food_choices.get(choice, 'Unknown')}")
        print(f"Status: {result.get('message', 'Unknown')}")
        
        if result.get('success'):
            print(f"✅ Vote recorded successfully!")
            print(f"   Points earned: {result.get('points_earned', 0)}")
            print(f"   Total MCP points: {result.get('total_points', 0)}")
            
            if result.get('rankings'):
                print(f"\n   📊 Current Rankings:")
                for rank in result['rankings']:
                    print(f"      {rank['food']}: {rank['votes']} vote(s)")
            
            return True
        else:
            print(f"ℹ️  {result.get('message')}")
            return False
            
    except Exception as e:
        print(f"❌ Error during voting: {e}")
        return False


def get_food_rankings():
    """Get current food vote rankings."""
    url = f"{API_BASE_URL}/tasks/mcp/rankings"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            result = response.json()
            return result.get('rankings', [])
        return []
    except Exception as e:
        print(f"❌ Error getting rankings: {e}")
        return []


def solve_mcp_task(team_id: str, team_name: str, auth_token: str, food_choice: int = 3):
    """Complete the MCP task.
    
    Args:
        team_id: Team UUID
        team_name: Team name
        auth_token: Authentication token
        food_choice: Food choice (1=Pizza, 2=Burger, 3=Biryani, 4=Pasta)
    """
    print("\n" + "="*60)
    print("MCP TASK SOLVER")
    print("="*60 + "\n")
    
    points_earned = 0
    
    # Step 1: Register team
    print("Step 1: Register Team with MCP")
    print("-" * 60)
    if register_with_mcp(team_id, team_name, auth_token):
        points_earned += 2
    
    # Step 2: Vote for favorite food
    print("\nStep 2: Vote for Favorite Food")
    print("-" * 60)
    if vote_favorite_food(team_id, team_name, food_choice, auth_token):
        points_earned += 2
    
    # Summary
    print("\n" + "="*60)
    print(f"MCP TASK COMPLETED")
    print(f"Total Points Earned: {points_earned}/4")
    print("="*60)
    
    return points_earned


if __name__ == "__main__":
    print("MCP Task Solver")
    print("=" * 60)
    print("\nThis script requires authentication.")
    print("Please run: python main_submission.py")
    print("\nOr use auth_helper.py to get credentials first.")
    
    # Show food choices
    print("\n📊 Food Choices:")
    print("  1. Pizza 🍕")
    print("  2. Burger 🍔")
    print("  3. Biryani 🍛")
    print("  4. Pasta 🍝")
    
    # Show current rankings
    rankings = get_food_rankings()
    if rankings:
        print("\n📊 Current Rankings:")
        for rank in rankings:
            print(f"  {rank['food']}: {rank['votes']} vote(s)")
