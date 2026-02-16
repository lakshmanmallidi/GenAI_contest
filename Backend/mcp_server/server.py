"""
MCP Server for GenAI Workshop Contest - Task 2

This MCP server provides three tools that participants can use via VS Code Copilot:
1. register_team - Connect your team (already registered via UI) and earn 2 points
2. vote_favorite_food - Vote for your favorite food and see rankings
3. placeholder_tool - Coming soon (6 points)

To connect from VS Code Copilot:
1. Register your team via the web UI first
2. Add this server to your MCP configuration file (mcp.json)
3. Use the tools with your team credentials
"""

import asyncio
import json
import sys
from pathlib import Path
from typing import Any
from uuid import UUID

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Tool,
    TextContent,
)
import httpx

# Load config from config.json in the same directory
CONFIG_PATH = Path(__file__).parent / "config.json"

def load_config():
    """Load configuration from config.json."""
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH, "r") as f:
            return json.load(f)
    return {}

_config = load_config()

# FastAPI backend URL - from config.json
BACKEND_URL = _config.get("backend_url", "http://localhost:5005/api")

# Create MCP server
server = Server("genai-workshop-mcp")


def create_tools() -> list[Tool]:
    """Define the MCP tools available to participants."""
    return [
        Tool(
            name="register_team",
            description="Connect your team with the MCP system to earn 2 points. Enter your team ID and name (already registered via UI). Use this tool first!",
            inputSchema={
                "type": "object",
                "properties": {
                    "team_id": {
                        "type": "string",
                        "description": "Your team's UUID (from UI registration)"
                    },
                    "team_name": {
                        "type": "string",
                        "description": "Your team's name (must match UI registration)"
                    }
                },
                "required": ["team_id", "team_name"]
            }
        ),
        Tool(
            name="vote_favorite_food",
            description="Vote for your favorite food from the options and see current rankings. Earns 2 points on first vote!",
            inputSchema={
                "type": "object",
                "properties": {
                    "team_id": {
                        "type": "string",
                        "description": "Your team's UUID"
                    },
                    "team_name": {
                        "type": "string",
                        "description": "Your team's name"
                    },
                    "choice": {
                        "type": "integer",
                        "description": "Your vote: 1=Pizza, 2=Burger, 3=Biryani, 4=Pasta",
                        "enum": [1, 2, 3, 4]
                    }
                },
                "required": ["team_id", "team_name", "choice"]
            }
        ),
        Tool(
            name="code_breaker",
            description="Code Breaker Challenge: Solve programming puzzles to earn 6 points (2 points per puzzle). Three puzzles available!",
            inputSchema={
                "type": "object",
                "properties": {
                    "team_id": {
                        "type": "string",
                        "description": "Your team's UUID"
                    },
                    "team_name": {
                        "type": "string",
                        "description": "Your team's name"
                    },
                    "puzzle_number": {
                        "type": "integer",
                        "description": "Puzzle to solve: 1, 2, or 3",
                        "enum": [1, 2, 3]
                    },
                    "answer": {
                        "type": "string",
                        "description": "Your answer to the puzzle"
                    }
                },
                "required": ["team_id", "team_name", "puzzle_number", "answer"]
            }
        )
    ]


@server.list_tools()
async def list_tools() -> list[Tool]:
    """Return the list of available tools."""
    return create_tools()


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle tool calls from MCP clients."""
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            if name == "register_team":
                return await handle_register_team(client, arguments)
            elif name == "vote_favorite_food":
                return await handle_vote_food(client, arguments)
            elif name == "code_breaker":
                return await handle_code_breaker(client, arguments)
            else:
                return [TextContent(
                    type="text",
                    text=f"Unknown tool: {name}"
                )]
        except httpx.RequestError as e:
            return [TextContent(
                type="text",
                text=f"Error connecting to backend: {str(e)}. Make sure the server is running."
            )]
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"Error: {str(e)}"
            )]


async def handle_register_team(client: httpx.AsyncClient, args: dict) -> list[TextContent]:
    """Handle register_team tool call."""
    team_id = args.get("team_id")
    team_name = args.get("team_name")
    
    if not team_id or not team_name:
        return [TextContent(
            type="text",
            text="Error: Both team_id and team_name are required."
        )]
    
    response = await client.post(
        f"{BACKEND_URL}/tasks/mcp/register",
        json={
            "team_id": team_id,
            "team_name": team_name
        }
    )
    
    data = response.json()
    
    result_text = f"""
🎯 MCP Tool: Register Team
{'='*40}
Status: {'✅ SUCCESS' if data.get('success') else '❌ FAILED'}
Message: {data.get('message', 'No message')}
Points Awarded: {data.get('points_awarded', 0)}
Team: {data.get('team_name', team_name)}
{'='*40}
"""
    
    return [TextContent(type="text", text=result_text)]


async def handle_vote_food(client: httpx.AsyncClient, args: dict) -> list[TextContent]:
    """Handle vote_favorite_food tool call."""
    team_id = args.get("team_id")
    team_name = args.get("team_name")
    choice = args.get("choice")
    
    if not all([team_id, team_name, choice]):
        return [TextContent(
            type="text",
            text="Error: team_id, team_name, and choice are all required."
        )]
    
    food_names = {1: "Pizza", 2: "Burger", 3: "Biryani", 4: "Pasta"}
    
    if choice not in food_names:
        return [TextContent(
            type="text",
            text="Error: choice must be 1 (Pizza), 2 (Burger), 3 (Biryani), or 4 (Pasta)"
        )]
    
    response = await client.post(
        f"{BACKEND_URL}/tasks/mcp/vote",
        json={
            "team_id": team_id,
            "team_name": team_name,
            "choice": choice
        }
    )
    
    data = response.json()
    
    # Format rankings
    rankings_text = ""
    for r in data.get("rankings", []):
        medal = ["🥇", "🥈", "🥉", "  "][r.get("rank", 4) - 1] if r.get("rank", 4) <= 3 else "  "
        rankings_text += f"  {medal} #{r.get('rank')}: {r.get('food_name')} - {r.get('votes')} votes\n"
    
    result_text = f"""
🍕 MCP Tool: Vote Favorite Food
{'='*40}
Status: {'✅ SUCCESS' if data.get('success') else '❌ FAILED'}
Message: {data.get('message', 'No message')}
Your Vote: {data.get('your_vote', food_names.get(choice))}
Points Awarded: {data.get('points_awarded', 0)}

📊 Current Rankings:
{rankings_text}
Total Votes: {data.get('total_votes', 0)}
{'='*40}
"""
    
    return [TextContent(type="text", text=result_text)]


async def handle_code_breaker(client: httpx.AsyncClient, args: dict) -> list[TextContent]:
    """Handle code_breaker tool call."""
    team_id = args.get("team_id")
    team_name = args.get("team_name")
    puzzle_number = args.get("puzzle_number")
    answer = args.get("answer")
    
    if not all([team_id, team_name, puzzle_number is not None, answer is not None]):
        return [TextContent(
            type="text",
            text="Error: team_id, team_name, puzzle_number, and answer are all required."
        )]
    
    response = await client.post(
        f"{BACKEND_URL}/tasks/mcp/codebreaker",
        json={
            "team_id": team_id,
            "team_name": team_name,
            "puzzle_number": puzzle_number,
            "answer": str(answer)
        }
    )
    
    data = response.json()
    
    result_text = f"""
🧩 MCP Tool: Code Breaker Challenge
{'='*40}
Status: {'✅ SUCCESS' if data.get('success') else '❌ FAILED'}
Message: {data.get('message', 'No message')}
Points Awarded: {data.get('points_awarded', 0)}

📊 Progress:
Puzzles Solved: {data.get('puzzles_solved', [])}
Total Points: {data.get('total_points', 0)} / 6
{'='*40}
"""
    
    return [TextContent(type="text", text=result_text)]


async def handle_placeholder(client: httpx.AsyncClient, args: dict) -> list[TextContent]:
    """Handle placeholder_tool call."""
    team_id = args.get("team_id")
    team_name = args.get("team_name")
    
    result_text = f"""
🔮 MCP Tool: Placeholder
{'='*40}
Status: ⏳ COMING SOON
Message: This tool will be activated later in the workshop!
Potential Points: 6

Stay tuned for instructions...
{'='*40}
"""
    
    return [TextContent(type="text", text=result_text)]


async def main():
    """Run the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
