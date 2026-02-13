"""MCP Tools service for Task 2."""
from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.team import Team
from app.models.vote import VoteRecord
from app.models.submission import TaskSubmission
from app.schemas.task import (
    MCPRegisterTeamResponse,
    MCPVoteFoodResponse,
    MCPPlaceholderResponse,
    FoodRanking,
)

# Food choices mapping
FOOD_CHOICES = {
    1: "Pizza",
    2: "Burger",
    3: "Biryani",
    4: "Pasta"
}

POINTS_TOOL1 = 2  # Register team
POINTS_TOOL2 = 2  # Vote food
POINTS_TOOL3 = 6  # Code Breaker (3 puzzles × 2 points)

# Code Breaker puzzles and solutions
CODE_BREAKER_PUZZLES = {
    1: {
        "title": "Fibonacci Challenge",
        "description": "Calculate the 15th Fibonacci number (starting with 0, 1, 1, 2, 3, 5...)",
        "answer": "610",
        "points": 2
    },
    2: {
        "title": "Palindrome Product",
        "description": "Find the largest palindrome made from the product of two 2-digit numbers",
        "answer": "9009",
        "points": 2
    },
    3: {
        "title": "Prime Sum",
        "description": "Calculate the sum of all prime numbers below 100",
        "answer": "1060",
        "points": 2
    }
}


async def mcp_register_team(
    db: AsyncSession,
    team_id: UUID,
    team_name: str
) -> Tuple[MCPRegisterTeamResponse, bool]:
    """
    MCP Tool 1: Register team and award points.
    Returns (response, success)
    """
    # Get team
    result = await db.execute(select(Team).where(Team.id == team_id))
    team = result.scalar_one_or_none()
    
    if not team:
        return MCPRegisterTeamResponse(
            success=False,
            message="Team not found. Please check your team ID.",
            points_awarded=0,
            team_name=team_name
        ), False
    
    # Validate team name
    if team.team_name.lower() != team_name.lower():
        return MCPRegisterTeamResponse(
            success=False,
            message="Team name does not match the registered name.",
            points_awarded=0,
            team_name=team_name
        ), False
    
    # Check if already used this tool
    if team.mcp_tool1_used:
        return MCPRegisterTeamResponse(
            success=False,
            message="You've already used this MCP tool! Points were previously awarded.",
            points_awarded=0,
            team_name=team.team_name
        ), False
    
    # Award points
    team.mcp_tool1_used = True
    team.task2_score += POINTS_TOOL1
    team.total_score = team.task1_score + team.task2_score + team.task3_score
    
    # Record submission
    submission = TaskSubmission(
        team_id=team.id,
        task_number=2,
        task_type="mcp_tool1",
        submission_data={"tool": "register_team", "team_name": team_name},
        score=POINTS_TOOL1,
        max_score=POINTS_TOOL1,
        is_successful="success"
    )
    db.add(submission)
    
    # Check if task 2 is complete (all tools used)
    await check_task2_completion(db, team)
    
    await db.commit()
    
    return MCPRegisterTeamResponse(
        success=True,
        message=f"Team '{team.team_name}' successfully registered via MCP! +{POINTS_TOOL1} points!",
        points_awarded=POINTS_TOOL1,
        team_name=team.team_name
    ), True


async def mcp_vote_food(
    db: AsyncSession,
    team_id: UUID,
    team_name: str,
    choice: int
) -> Tuple[MCPVoteFoodResponse, bool]:
    """
    MCP Tool 2: Vote for favorite food and award points.
    Returns (response, success)
    """
    # Validate choice
    if choice not in FOOD_CHOICES:
        return MCPVoteFoodResponse(
            success=False,
            message="Invalid choice. Please choose 1 (Pizza), 2 (Burger), 3 (Biryani), or 4 (Pasta).",
            points_awarded=0,
            your_vote="Invalid",
            rankings=[],
            total_votes=0
        ), False
    
    # Get team
    result = await db.execute(select(Team).where(Team.id == team_id))
    team = result.scalar_one_or_none()
    
    if not team:
        return MCPVoteFoodResponse(
            success=False,
            message="Team not found.",
            points_awarded=0,
            your_vote="N/A",
            rankings=[],
            total_votes=0
        ), False
    
    # Validate team name
    if team.team_name.lower() != team_name.lower():
        return MCPVoteFoodResponse(
            success=False,
            message="Team name does not match.",
            points_awarded=0,
            your_vote="N/A",
            rankings=[],
            total_votes=0
        ), False
    
    # Check if team has already voted - prevent duplicate votes
    existing_vote_result = await db.execute(
        select(VoteRecord).where(VoteRecord.team_id == team_id)
    )
    existing_vote = existing_vote_result.first()
    if existing_vote is not None:
        # Get rankings to show in response
        rankings = await get_food_rankings(db)
        total_votes = sum(r.votes for r in rankings)
        
        return MCPVoteFoodResponse(
            success=False,
            message="You have already voted! Each team can only vote once.",
            points_awarded=0,
            your_vote="Already voted",
            rankings=rankings,
            total_votes=total_votes
        ), False
    
    points_awarded = 0
    
    # Check if already used tool (should align with vote check above)
    if not team.mcp_tool2_used:
        team.mcp_tool2_used = True
        team.task2_score += POINTS_TOOL2
        team.total_score = team.task1_score + team.task2_score + team.task3_score
        points_awarded = POINTS_TOOL2
    
    # Record vote
    vote = VoteRecord(
        team_id=team.id,
        food_choice=choice,
        food_name=FOOD_CHOICES[choice]
    )
    db.add(vote)
    
    # Record submission
    submission = TaskSubmission(
        team_id=team.id,
        task_number=2,
        task_type="mcp_tool2",
        submission_data={"tool": "vote_food", "choice": choice, "food": FOOD_CHOICES[choice]},
        score=points_awarded,
        max_score=POINTS_TOOL2,
        is_successful="success"
    )
    db.add(submission)
    
    await db.flush()
    
    # Get rankings
    rankings = await get_food_rankings(db)
    total_votes = sum(r.votes for r in rankings)
    
    # Check if task 2 is complete
    await check_task2_completion(db, team)
    
    await db.commit()
    
    message = f"Voted for {FOOD_CHOICES[choice]}!"
    if points_awarded > 0:
        message += f" +{points_awarded} points!"
    else:
        message += " (Already received voting points)"
    
    return MCPVoteFoodResponse(
        success=True,
        message=message,
        points_awarded=points_awarded,
        your_vote=FOOD_CHOICES[choice],
        rankings=rankings,
        total_votes=total_votes
    ), True


async def mcp_placeholder_tool(
    db: AsyncSession,
    team_id: UUID,
    team_name: str,
    puzzle_number: int,
    answer: str
) -> Tuple[MCPPlaceholderResponse, bool]:
    """
    MCP Tool 3: Code Breaker Challenge - Solve programming puzzles.
    Returns (response, success)
    """
    # Get team
    result = await db.execute(select(Team).where(Team.id == team_id))
    team = result.scalar_one_or_none()
    
    if not team:
        return MCPPlaceholderResponse(
            success=False,
            message="Team not found.",
            points_awarded=0,
            puzzles_solved=[],
            total_points=0
        ), False
    
    # Validate team name
    if team.team_name.lower() != team_name.lower():
        return MCPPlaceholderResponse(
            success=False,
            message="Team name does not match.",
            points_awarded=0,
            puzzles_solved=[],
            total_points=0
        ), False
    
    # Validate puzzle number
    if puzzle_number not in CODE_BREAKER_PUZZLES:
        return MCPPlaceholderResponse(
            success=False,
            message=f"Invalid puzzle number. Choose 1, 2, or 3.",
            points_awarded=0,
            puzzles_solved=[],
            total_points=0
        ), False
    
    # Check which puzzles have been solved
    solved_result = await db.execute(
        select(TaskSubmission).where(
            TaskSubmission.team_id == team_id,
            TaskSubmission.task_type == "mcp_tool3",
            TaskSubmission.is_successful == "success"
        )
    )
    solved_submissions = solved_result.scalars().all()
    puzzles_solved = [int(sub.submission_data.get("puzzle_number", 0)) for sub in solved_submissions]
    
    # Check if this puzzle was already solved
    if puzzle_number in puzzles_solved:
        return MCPPlaceholderResponse(
            success=False,
            message=f"Puzzle {puzzle_number} already solved! Try another puzzle.",
            points_awarded=0,
            puzzles_solved=sorted(puzzles_solved),
            total_points=len(puzzles_solved) * 2
        ), False
    
    # Validate answer
    puzzle = CODE_BREAKER_PUZZLES[puzzle_number]
    is_correct = answer.strip() == puzzle["answer"]
    
    if not is_correct:
        # Record failed attempt
        submission = TaskSubmission(
            team_id=team.id,
            task_number=2,
            task_type="mcp_tool3",
            submission_data={
                "tool": "code_breaker",
                "puzzle_number": puzzle_number,
                "answer": answer,
                "correct_answer": puzzle["answer"]
            },
            score=0,
            max_score=puzzle["points"],
            is_successful="failed"
        )
        db.add(submission)
        await db.commit()
        
        return MCPPlaceholderResponse(
            success=False,
            message=f"Incorrect answer for Puzzle {puzzle_number}. Try again!",
            points_awarded=0,
            puzzles_solved=sorted(puzzles_solved),
            total_points=len(puzzles_solved) * 2
        ), False
    
    # Correct answer - award points
    points_awarded = puzzle["points"]
    team.task2_score += points_awarded
    team.total_score = team.task1_score + team.task2_score + team.task3_score
    
    # Record successful submission
    submission = TaskSubmission(
        team_id=team.id,
        task_number=2,
        task_type="mcp_tool3",
        submission_data={
            "tool": "code_breaker",
            "puzzle_number": puzzle_number,
            "answer": answer,
            "puzzle_title": puzzle["title"]
        },
        score=points_awarded,
        max_score=puzzle["points"],
        is_successful="success"
    )
    db.add(submission)
    
    puzzles_solved.append(puzzle_number)
    
    # Check if all puzzles solved
    if len(puzzles_solved) == len(CODE_BREAKER_PUZZLES):
        team.mcp_tool3_used = True
        await check_task2_completion(db, team)
    
    await db.commit()
    
    return MCPPlaceholderResponse(
        success=True,
        message=f"Correct! Puzzle {puzzle_number} solved: {puzzle['title']}. +{points_awarded} points!",
        points_awarded=points_awarded,
        puzzles_solved=sorted(puzzles_solved),
        total_points=len(puzzles_solved) * 2
    ), True


async def get_food_rankings(db: AsyncSession) -> List[FoodRanking]:
    """Get current food vote rankings."""
    rankings = []
    
    for choice, food_name in FOOD_CHOICES.items():
        count_result = await db.execute(
            select(func.count(VoteRecord.id)).where(VoteRecord.food_choice == choice)
        )
        votes = count_result.scalar() or 0
        rankings.append({"food_name": food_name, "votes": votes})
    
    # Sort by votes descending
    rankings.sort(key=lambda x: x["votes"], reverse=True)
    
    # Add ranks
    result = []
    for rank, r in enumerate(rankings, 1):
        result.append(FoodRanking(
            food_name=r["food_name"],
            votes=r["votes"],
            rank=rank
        ))
    
    return result


async def check_task2_completion(db: AsyncSession, team: Team) -> None:
    """Check if Task 2 is complete (all tools used)."""
    # Task 2 is complete when tool1 and tool2 are used
    # (tool3 is placeholder for now)
    if team.mcp_tool1_used and team.mcp_tool2_used:
        team.task2_completed = True
