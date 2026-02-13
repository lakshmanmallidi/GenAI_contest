"""Main submission script - Completes all 3 tasks in the GenAI Workshop Contest."""
import asyncio
import sys
from typing import Optional
from auth_helper import login_team, register_team, check_team_status
from rag_solver import solve_rag_task, submit_rag_answers
from mcp_solver import solve_mcp_task
from token_hunter import hunt_and_claim_tokens
from config import TEAM_NAME


def print_banner():
    """Print a nice banner."""
    banner = """
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║     GenAI Workshop Contest - Team Solution Submission        ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_section(title: str):
    """Print a section header."""
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60 + "\n")


def authenticate() -> Optional[dict]:
    """Authenticate team (login or register)."""
    print_section("STEP 1: AUTHENTICATION")
    
    # Get team credentials
    team_name = input(f"Enter team name (default: {TEAM_NAME}): ").strip() or TEAM_NAME
    password = input("Enter password (default: password123): ").strip() or "password123"
    
    print(f"\nAttempting to login as '{team_name}'...")
    result = login_team(team_name, password)
    
    if not result:
        print("\n⚠️  Team not found. Would you like to register a new team?")
        choice = input("Register new team? (y/n): ").strip().lower()
        
        if choice == 'y':
            print("\nRegistering new team...")
            result = register_team(team_name, password)
        else:
            print("❌ Authentication cancelled.")
            return None
    
    if result:
        print("\n✅ Authentication successful!")
        print(f"   Team: {result['team_name']}")
        print(f"   Team ID: {result['team_id']}")
        return result
    
    return None


def run_rag_task(team_info: dict) -> bool:
    """Run and submit RAG task."""
    print_section("TASK 1: RAG EVALUATION (10 points)")
    
    print("🔍 Solving RAG questions using ChromaDB...")
    print("   This may take a minute...\n")
    
    answers = solve_rag_task()
    
    if not answers:
        print("❌ Failed to generate RAG answers")
        return False
    
    print(f"\n✅ Generated {len(answers)}/15 answers")
    
    # Submit answers
    print("\n📤 Submitting RAG answers...")
    result = submit_rag_answers(
        team_info['team_id'],
        team_info['team_name'],
        answers,
        team_info['access_token']
    )
    
    return result is not None


def run_mcp_task(team_info: dict) -> bool:
    """Run MCP task (register and vote)."""
    print_section("TASK 2: MCP TOOLS CHALLENGE (4 points)")
    
    print("🍕 MCP Task: Team registration and food voting\n")
    print("Food choices:")
    print("  1. Pizza 🍕")
    print("  2. Burger 🍔")
    print("  3. Biryani 🍛")
    print("  4. Pasta 🍝")
    
    choice = input("\nSelect your favorite food (1-4, default: 1): ").strip()
    food_choice = int(choice) if choice in ['1', '2', '3', '4'] else 1
    
    points = solve_mcp_task(
        team_info['team_id'],
        team_info['team_name'],
        team_info['access_token'],
        food_choice
    )
    
    return points > 0


def run_token_hunt(team_info: dict) -> bool:
    """Run token hunt task."""
    print_section("TASK 3: TOKEN HUNT (10 points)")
    
    print("🔎 Hunting for hidden tokens in the knowledge base...")
    print("   Searching through ChromaDB documents...\n")
    
    try:
        hunt_and_claim_tokens(
            team_info['team_id'],
            team_info['team_name'],
            team_info['access_token']
        )
        return True
    except Exception as e:
        print(f"❌ Error during token hunt: {e}")
        return False


def show_final_status(team_info: dict):
    """Show final team status and scores."""
    print_section("FINAL RESULTS")
    
    print("📊 Fetching final scores...\n")
    status = check_team_status(team_info['access_token'])
    
    if status:
        print(f"Team: {status.get('team_name')}")
        print(f"Total Score: {status.get('total_score', 0)} points")
        print(f"\nTask Breakdown:")
        
        # RAG Task
        rag_score = status.get('rag_score', 0)
        print(f"  ✓ RAG Task: {rag_score}/10 points")
        
        # MCP Task
        mcp_score = status.get('mcp_score', 0)
        print(f"  ✓ MCP Task: {mcp_score}/4 points")
        
        # Token Hunt
        token_score = status.get('token_score', 0)
        print(f"  ✓ Token Hunt: {token_score}/10 points")
        
        # Completion percentage
        total_possible = 24  # 10+4+10
        percentage = (status.get('total_score', 0) / total_possible) * 100
        print(f"\n🎉 Completion: {percentage:.1f}%")
        
        if percentage == 100:
            print("\n🏆 PERFECT SCORE! Congratulations!")
        elif percentage >= 80:
            print("\n🌟 Excellent work!")
        elif percentage >= 60:
            print("\n👍 Good job!")
        else:
            print("\n💪 Keep going!")
    else:
        print("❌ Could not fetch final status")


def main():
    """Main execution flow."""
    print_banner()
    
    # Step 1: Authenticate
    team_info = authenticate()
    if not team_info:
        print("\n❌ Authentication failed. Exiting.")
        sys.exit(1)
    
    # Ask which tasks to run
    print_section("TASK SELECTION")
    print("Which tasks would you like to complete?")
    print("  1. All tasks (recommended)")
    print("  2. RAG Task only")
    print("  3. MCP Task only")
    print("  4. Token Hunt only")
    print("  5. Custom selection")
    
    choice = input("\nSelect option (default: 1): ").strip() or "1"
    
    run_all = choice == "1"
    run_rag = run_all or choice == "2"
    run_mcp = run_all or choice == "3"
    run_token = run_all or choice == "4"
    
    if choice == "5":
        run_rag = input("Run RAG Task? (y/n): ").strip().lower() == 'y'
        run_mcp = input("Run MCP Task? (y/n): ").strip().lower() == 'y'
        run_token = input("Run Token Hunt? (y/n): ").strip().lower() == 'y'
    
    # Execute selected tasks
    print("\n" + "="*60)
    print(" STARTING TASK EXECUTION")
    print("="*60)
    
    results = {
        'rag': None,
        'mcp': None,
        'token': None
    }
    
    # Task 1: RAG
    if run_rag:
        results['rag'] = run_rag_task(team_info)
        input("\nPress Enter to continue to next task...")
    
    # Task 2: MCP
    if run_mcp:
        results['mcp'] = run_mcp_task(team_info)
        input("\nPress Enter to continue to next task...")
    
    # Task 3: Token Hunt
    if run_token:
        results['token'] = run_token_hunt(team_info)
    
    # Show final results
    show_final_status(team_info)
    
    # Summary
    print("\n" + "="*60)
    print(" SUBMISSION SUMMARY")
    print("="*60)
    
    if run_rag:
        status = "✅ Completed" if results['rag'] else "❌ Failed"
        print(f"  RAG Task: {status}")
    
    if run_mcp:
        status = "✅ Completed" if results['mcp'] else "❌ Failed"
        print(f"  MCP Task: {status}")
    
    if run_token:
        status = "✅ Completed" if results['token'] else "❌ Failed"
        print(f"  Token Hunt: {status}")
    
    print("\n✨ All done! Check the leaderboard to see your ranking.")
    print("="*60 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Submission cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
