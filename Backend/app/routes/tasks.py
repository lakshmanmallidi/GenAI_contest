"""Task routes for all three challenges."""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import zipfile
import io
import os
import json
from pathlib import Path

from app.database import get_db
from app.services import rag_evaluator
from app.services import token_hunter
from app.services import mcp_tools
from app.schemas.task import (
    RAGSubmissionRequest,
    RAGSubmissionResponse,
    TokenClaimRequest,
    TokenClaimResponse,
    MCPRegisterTeamRequest,
    MCPRegisterTeamResponse,
    MCPVoteFoodRequest,
    MCPVoteFoodResponse,
    MCPPlaceholderRequest,
    MCPPlaceholderResponse,
    TaskStatusResponse,
    AllTasksStatusResponse,
)
from app.routes.auth import get_current_team

router = APIRouter(prefix="/tasks", tags=["Tasks"])


# ================== Task 1: RAG Evaluation ==================

@router.get("/rag/questions")
async def get_rag_questions():
    """
    Get the list of RAG questions to answer.
    
    Returns 20 questions about historical stories and Swecha activities that participants need to answer.
    Use these questions with your RAG system to find answers from the knowledge base.
    """
    questions = rag_evaluator.get_rag_questions()
    return {
        "task_number": 1,
        "task_name": "RAG Knowledge Evaluation",
        "description": "Answer these 20 questions using your RAG implementation",
        "max_points": 10,
        "questions": questions,
        "submission_format": {
            "team_id": "your-team-uuid",
            "team_name": "Your Team Name",
            "answers": [
                {"question": "Question text", "answer": "Your answer"}
            ]
        }
    }


@router.post("/rag/submit", response_model=RAGSubmissionResponse)
async def submit_rag_answers(
    request: RAGSubmissionRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Submit answers for the RAG evaluation task.
    
    - **team_id**: Your team's UUID
    - **team_name**: Your team name (must match registered name)
    - **answers**: List of 20 question-answer pairs
    
    Each answer is evaluated for semantic similarity against expected answers.
    Partial scoring is applied based on similarity:
    - 90%+ similarity: Full points
    - 70-90%: Partial points
    - Below 70%: Minimal or no points
    
    If you've already achieved full score, no more submissions are allowed.
    If you have partial score, you can retry to improve.
    """
    try:
        response = await rag_evaluator.evaluate_rag_submission(db, request)
        return response
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Evaluation failed: {str(e)}"
        )


@router.get("/rag/download-database")
async def download_rag_database():
    """
    Download the ChromaDB database with company policy documents.
    
    This database contains embedded company policy documents that you'll use
    to answer the RAG task questions. The database is in ChromaDB format
    and uses embeddinggemma embeddings via Ollama.
    
    Returns a ZIP file containing:
    - ChromaDB persistent storage files
    - README with usage instructions
    """
    try:
        # Path to the database directory
        db_path = Path(__file__).parent.parent.parent / "data" / "chroma_db"
        
        if not db_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Database not found. Please contact support."
            )
        
        # Create a ZIP file in memory
        zip_buffer = io.BytesIO()
        
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            # Walk through all files in the database directory
            for root, dirs, files in os.walk(db_path):
                for file in files:
                    file_path = Path(root) / file
                    # Calculate the archive name (relative path)
                    arcname = file_path.relative_to(db_path.parent)
                    zip_file.write(file_path, arcname)
        
        # Reset buffer position to the beginning
        zip_buffer.seek(0)
        
        # Return as streaming response
        return StreamingResponse(
            zip_buffer,
            media_type="application/zip",
            headers={
                "Content-Disposition": "attachment; filename=chroma_db.zip"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create database download: {str(e)}"
        )


# ================== Task 2: MCP Tools ==================

@router.get("/mcp/info")
async def get_mcp_info():
    """
    Get information about the MCP tools challenge.
    
    This task requires connecting to our MCP server via VS Code Copilot.
    """
    return {
        "task_number": 2,
        "task_name": "MCP Tool Calling Challenge",
        "description": "Connect to our MCP server and use the provided tools",
        "max_points": 10,
        "mcp_server_config": "Configure in VS Code .vscode/mcp.json",
        "connection_type": "stdio (local process, not HTTP)",
        "download_url": "/api/tasks/mcp/download",
        "tools": [
            {
                "name": "register_team",
                "description": "Register your team to earn 2 points",
                "parameters": {"team_id": "uuid", "team_name": "string"},
                "points": 2
            },
            {
                "name": "vote_favorite_food",
                "description": "Vote for your favorite food and see rankings",
                "parameters": {"team_id": "uuid", "team_name": "string", "choice": "1-4"},
                "points": 2,
                "choices": {1: "Pizza", 2: "Burger", 3: "Biryani", 4: "Pasta"}
            },
            {
                "name": "placeholder_tool",
                "description": "Code Breaker Challenge - Solve 3 programming puzzles",
                "parameters": {
                    "puzzle_number": "1, 2, or 3",
                    "answer": "Your solution"
                },
                "points": 6,
                "puzzles": 3
            }
        ],
        "instructions": [
            "1. Download the MCP server using the download_url endpoint",
            "2. Extract the zip file and install dependencies (pip install -r requirements.txt)",
            "3. Configure your VS Code Copilot to connect to the MCP server",
            "4. Use the MCP tools with your team credentials",
            "5. Each tool awards points on first successful use"
        ]
    }


@router.get("/mcp/download")
async def download_mcp_server(request: Request):
    """
    Download the MCP server as a zip file.
    
    This endpoint provides the MCP server code that teams need to run locally
    and connect to via VS Code Copilot for Task 2.
    
    The config.json is dynamically generated with the correct backend URL.
    """
    try:
        # Get the path to the mcp_server directory
        backend_dir = Path(__file__).parent.parent.parent
        mcp_server_dir = backend_dir / "mcp_server"
        
        if not mcp_server_dir.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="MCP server directory not found"
            )
        
        # Generate backend URL from request
        # Get the base URL from the request
        base_url = str(request.base_url).rstrip('/')
        backend_api_url = f"{base_url}/api"
        
        # Create dynamic config
        dynamic_config = {
            "backend_url": backend_api_url,
            "server_name": "genai-workshop-mcp",
            "version": "1.0.0"
        }
        
        # Create an in-memory zip file
        zip_buffer = io.BytesIO()
        
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            # Walk through the mcp_server directory
            for root, dirs, files in os.walk(mcp_server_dir):
                # Skip virtual environment directories and __pycache__
                dirs[:] = [d for d in dirs if d not in ['venv', 'venv1', '__pycache__', '.venv']]
                
                for file in files:
                    # Skip .pyc files and existing config.json (we'll add our own)
                    if file.endswith('.pyc'):
                        continue
                    if file == 'config.json':
                        continue
                    
                    file_path = Path(root) / file
                    # Get relative path from mcp_server directory
                    arcname = file_path.relative_to(mcp_server_dir.parent)
                    zip_file.write(file_path, arcname)
            
            # Add dynamically generated config.json
            config_json_str = json.dumps(dynamic_config, indent=2)
            zip_file.writestr("mcp_server/config.json", config_json_str)
        
        # Seek to the beginning of the BytesIO buffer
        zip_buffer.seek(0)
        
        # Return the zip file as a streaming response
        return StreamingResponse(
            io.BytesIO(zip_buffer.getvalue()),
            media_type="application/zip",
            headers={
                "Content-Disposition": "attachment; filename=mcp_context.zip"
            }
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create zip file: {str(e)}"
        )


@router.post("/mcp/register", response_model=MCPRegisterTeamResponse)
async def mcp_register_team_endpoint(
    request: MCPRegisterTeamRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    MCP Tool 1: Register team (can also be called via REST for testing).
    
    This endpoint mirrors the MCP tool functionality.
    For actual points, use the MCP server in VS Code.
    """
    response, success = await mcp_tools.mcp_register_team(
        db, request.team_id, request.team_name
    )
    return response


@router.post("/mcp/vote", response_model=MCPVoteFoodResponse)
async def mcp_vote_food_endpoint(
    request: MCPVoteFoodRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    MCP Tool 2: Vote for favorite food (can also be called via REST for testing).
    
    - **choice**: 1=Pizza, 2=Burger, 3=Biryani, 4=Pasta
    
    This endpoint mirrors the MCP tool functionality.
    """
    response, success = await mcp_tools.mcp_vote_food(
        db, request.team_id, request.team_name, request.choice
    )
    return response


@router.get("/mcp/rankings")
async def get_food_rankings(db: AsyncSession = Depends(get_db)):
    """
    Get current food vote rankings.
    """
    rankings = await mcp_tools.get_food_rankings(db)
    total_votes = sum(r.votes for r in rankings)
    
    return {
        "rankings": [r.model_dump() for r in rankings],
        "total_votes": total_votes
    }


@router.post("/mcp/codebreaker", response_model=MCPPlaceholderResponse)
async def mcp_code_breaker_endpoint(
    request: MCPPlaceholderRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    MCP Tool 3: Code Breaker Challenge - Solve programming puzzles.
    
    - **puzzle_number**: 1, 2, or 3
    - **answer**: Your solution to the puzzle
    
    Solve all 3 puzzles to earn 6 points total (2 points each).
    """
    response, success = await mcp_tools.mcp_placeholder_tool(
        db, request.team_id, request.team_name, request.puzzle_number, request.answer
    )
    return response


@router.get("/mcp/codebreaker/info")
async def get_code_breaker_info(
    team_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get information about the Code Breaker challenge and solved puzzles.
    """
    from app.models.submission import TaskSubmission
    from sqlalchemy import select
    
    # Get solved puzzles
    solved_result = await db.execute(
        select(TaskSubmission).where(
            TaskSubmission.team_id == team_id,
            TaskSubmission.task_type == "mcp_tool3",
            TaskSubmission.is_successful == "success"
        )
    )
    solved_submissions = solved_result.scalars().all()
    puzzles_solved = [int(sub.submission_data.get("puzzle_number", 0)) for sub in solved_submissions]
    
    # Get puzzle info (hide answers)
    from app.services.mcp_tools import CODE_BREAKER_PUZZLES
    puzzles = []
    for num, puzzle_data in CODE_BREAKER_PUZZLES.items():
        puzzles.append({
            "puzzle_number": num,
            "title": puzzle_data["title"],
            "description": puzzle_data["description"],
            "points": puzzle_data["points"],
            "solved": num in puzzles_solved
        })
    
    return {
        "task_name": "Code Breaker Challenge",
        "description": "Solve programming puzzles using your coding skills",
        "total_puzzles": len(CODE_BREAKER_PUZZLES),
        "puzzles_solved": len(puzzles_solved),
        "total_points": len(puzzles_solved) * 2,
        "max_points": 6,
        "puzzles": puzzles
    }


# ================== Task 3: Token Hunt ==================

@router.get("/tokens/info")
async def get_token_hunt_info():
    """
    Get information about the Token Hunt challenge.
    
    This is a treasure hunt! Find hidden tokens in the knowledge base.
    """
    return {
        "task_number": 3,
        "task_name": "Hidden Token Hunt",
        "description": "Find secret tokens hidden in the knowledge base",
        "max_points": 10,
        "total_tokens": 5,
        "points_per_token": 2,
        "hints": [
            "Tokens are hidden within the ChromaDB knowledge base",
            "Use semantic queries to explore the documents",
            "Look for patterns like TOKEN_XXXX",
            "Some tokens are in unexpected places..."
        ],
        "submission_format": {
            "team_id": "your-team-uuid",
            "team_name": "Your Team Name",
            "token": "TOKEN_XXXXX"
        }
    }


@router.post("/tokens/claim", response_model=TokenClaimResponse)
async def claim_token(
    request: TokenClaimRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Claim a discovered token.
    
    - **team_id**: Your team's UUID
    - **team_name**: Your team name (must match)
    - **token**: The token you found (format: TOKEN_XXXXX)
    
    Each valid token awards 2 points. You can claim up to 5 tokens.
    A token can only be claimed once per team.
    """
    try:
        response = await token_hunter.claim_token(db, request)
        return response
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Token claim failed: {str(e)}"
        )


@router.get("/tokens/status")
async def get_token_status(
    current: dict = Depends(get_current_team),
    db: AsyncSession = Depends(get_db)
):
    """
    Get your team's token hunt status.
    
    Requires authentication.
    """
    team = current["team"]
    status = await token_hunter.get_token_hunt_status(db, team.id)
    return status


@router.get("/tokens/hint/{hint_number}")
async def get_token_hint(hint_number: int):
    """
    Get a hint for finding tokens.
    """
    hint = token_hunter.get_token_hint(hint_number)
    return {"hint_number": hint_number, "hint": hint}


# ================== Task Status ==================

@router.get("/status", response_model=AllTasksStatusResponse)
async def get_all_tasks_status(
    current: dict = Depends(get_current_team),
    db: AsyncSession = Depends(get_db)
):
    """
    Get status of all tasks for the current team.
    
    Requires authentication.
    """
    team = current["team"]
    
    # Get submission counts
    from sqlalchemy import select, func
    from app.models.submission import TaskSubmission
    
    submission_counts = {}
    for task_num in [1, 2, 3]:
        result = await db.execute(
            select(func.count(TaskSubmission.id))
            .where(TaskSubmission.team_id == team.id)
            .where(TaskSubmission.task_number == task_num)
        )
        submission_counts[task_num] = result.scalar() or 0
    
    tasks = [
        TaskStatusResponse(
            task_number=1,
            task_name="RAG Knowledge Evaluation",
            description="Answer 20 questions using your RAG system",
            max_points=10,
            current_points=team.task1_score,
            is_completed=team.task1_completed,
            is_locked=False,
            attempts=submission_counts[1]
        ),
        TaskStatusResponse(
            task_number=2,
            task_name="MCP Tool Calling",
            description="Connect to MCP server and use the provided tools",
            max_points=10,
            current_points=team.task2_score,
            is_completed=team.task2_completed,
            is_locked=False,
            attempts=submission_counts[2],
            register_completed=team.mcp_tool1_used,
            vote_completed=team.mcp_tool2_used,
            placeholder_completed=team.mcp_tool3_used
        ),
        TaskStatusResponse(
            task_number=3,
            task_name="Hidden Token Hunt",
            description="Find secret tokens hidden in the knowledge base",
            max_points=10,
            current_points=team.task3_score,
            is_completed=team.task3_completed,
            is_locked=False,
            attempts=submission_counts[3]
        ),
    ]
    
    return AllTasksStatusResponse(
        team_id=team.id,
        team_name=team.team_name,
        total_score=team.total_score,
        tasks=tasks
    )
