"""Leaderboard routes."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from app.database import get_db
from app.services import leaderboard as leaderboard_service
from app.schemas.leaderboard import LeaderboardResponse

router = APIRouter(prefix="/leaderboard", tags=["Leaderboard"])


@router.get("", response_model=LeaderboardResponse)
async def get_leaderboard(
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    """
    Get current leaderboard rankings.
    
    - **limit**: Maximum number of teams to return (default: 50)
    
    Returns teams sorted by total score (descending).
    Top 3 teams are marked with `is_top_three: true`.
    
    Client should poll this endpoint every 3 seconds for live updates.
    """
    return await leaderboard_service.get_leaderboard(db, limit)


@router.get("/live")
async def get_live_leaderboard(
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    """
    Get live leaderboard data for polling-based updates.
    
    Returns the same data as main leaderboard endpoint but with explicit timestamp.
    Client should poll this endpoint every 3 seconds to create a "live" effect.
    
    - **limit**: Maximum number of teams to return (default: 50)
    """
    leaderboard = await leaderboard_service.get_leaderboard(db, limit)
    
    # Convert to JSON-serializable format with explicit structure
    return {
        "type": "leaderboard_update",
        "entries": [
            {
                "rank": entry.rank,
                "team_id": str(entry.team_id),
                "team_name": entry.team_name,
                "total_score": entry.total_score,
                "task1_score": entry.task1_score,
                "task2_score": entry.task2_score,
                "task3_score": entry.task3_score,
                "task1_completed": entry.task1_completed,
                "task2_completed": entry.task2_completed,
                "task3_completed": entry.task3_completed,
                "is_top_three": entry.is_top_three
            }
            for entry in leaderboard.entries
        ],
        "total_teams": leaderboard.total_teams,
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/top3")
async def get_top_three(db: AsyncSession = Depends(get_db)):
    """
    Get top 3 teams for podium display.
    """
    leaderboard = await leaderboard_service.get_leaderboard(db, 3)
    
    return {
        "top_three": [
            {
                "position": entry.rank,
                "team_name": entry.team_name,
                "total_score": entry.total_score,
                "medal": ["gold", "silver", "bronze"][entry.rank - 1] if entry.rank <= 3 else None
            }
            for entry in leaderboard.entries
        ],
        "last_updated": datetime.utcnow().isoformat()
    }
