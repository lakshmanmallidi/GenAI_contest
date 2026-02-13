"""Admin routes for managing the workshop."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import List

from app.database import get_db
from app.config import get_settings
from app.services import auth as auth_service
from app.services import leaderboard as leaderboard_service
from app.schemas.leaderboard import (
    AdminLoginRequest,
    AdminLoginResponse,
    AdminTeamDetail,
    AdminDashboardStats,
    AdminSubmissionDetail,
    AdminResetTeamRequest,
)

router = APIRouter(prefix="/admin", tags=["Admin"])
security = HTTPBearer()
settings = get_settings()


async def verify_admin(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> bool:
    """Verify admin authentication."""
    token = credentials.credentials
    payload = auth_service.verify_token(token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    if payload.get("type") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return True


@router.post("/login", response_model=AdminLoginResponse)
async def admin_login(request: AdminLoginRequest):
    """
    Admin login with secret key.
    
    - **secret_key**: The admin secret key from .env
    """
    if request.secret_key != settings.admin_secret_key:
        return AdminLoginResponse(
            success=False,
            message="Invalid admin secret key"
        )
    
    token = auth_service.create_admin_token()
    
    return AdminLoginResponse(
        success=True,
        message="Admin authenticated successfully",
        access_token=token
    )


@router.get("/dashboard", response_model=AdminDashboardStats)
async def get_dashboard_stats(
    admin: bool = Depends(verify_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Get admin dashboard statistics.
    
    Returns overview of teams, submissions, completion rates, etc.
    """
    return await leaderboard_service.get_admin_dashboard_stats(db)


@router.get("/teams", response_model=List[AdminTeamDetail])
async def get_all_teams(
    admin: bool = Depends(verify_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all teams with detailed information.
    
    Includes participant names, submission counts, and scores.
    """
    return await leaderboard_service.get_admin_teams(db)


@router.get("/teams/{team_id}")
async def get_team_detail(
    team_id: UUID,
    admin: bool = Depends(verify_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed information for a specific team.
    """
    team = await auth_service.get_team_by_id(db, team_id)
    
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )
    
    # Get team's submissions
    from sqlalchemy import select
    from app.models.submission import TaskSubmission
    from app.models.token_claim import TokenClaim
    
    submissions_result = await db.execute(
        select(TaskSubmission).where(TaskSubmission.team_id == team_id)
    )
    submissions = submissions_result.scalars().all()
    
    tokens_result = await db.execute(
        select(TokenClaim).where(TokenClaim.team_id == team_id)
    )
    tokens = tokens_result.scalars().all()
    
    return {
        "id": team.id,
        "team_name": team.team_name,
        "team_code": team.team_code,
        "total_score": team.total_score,
        "task1_score": team.task1_score,
        "task2_score": team.task2_score,
        "task3_score": team.task3_score,
        "task1_completed": team.task1_completed,
        "task2_completed": team.task2_completed,
        "task3_completed": team.task3_completed,
        "mcp_tool1_used": team.mcp_tool1_used,
        "mcp_tool2_used": team.mcp_tool2_used,
        "mcp_tool3_used": team.mcp_tool3_used,
        "participants": [{"name": p.name, "email": p.email} for p in team.participants],
        "submissions": [
            {
                "id": s.id,
                "task_number": s.task_number,
                "task_type": s.task_type,
                "score": s.score,
                "status": s.is_successful,
                "submitted_at": s.submitted_at
            }
            for s in submissions
        ],
        "claimed_tokens": [t.token_value for t in tokens],
        "created_at": team.created_at
    }


@router.get("/submissions", response_model=List[AdminSubmissionDetail])
async def get_all_submissions(
    task_number: int = None,
    limit: int = 100,
    admin: bool = Depends(verify_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all submissions.
    
    - **task_number**: Filter by task (1, 2, or 3)
    - **limit**: Maximum number of results
    """
    return await leaderboard_service.get_admin_submissions(db, task_number, limit)


@router.post("/teams/{team_id}/reset")
async def reset_team(
    team_id: UUID,
    request: AdminResetTeamRequest,
    admin: bool = Depends(verify_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Reset a team's scores and/or submissions.
    
    - **reset_scores**: Reset all scores to 0 (default: true)
    - **reset_submissions**: Delete all submission records
    - **reset_tokens**: Delete all claimed tokens
    """
    success = await leaderboard_service.reset_team_scores(
        db,
        team_id,
        request.reset_scores,
        request.reset_submissions,
        request.reset_tokens
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )
    
    return {"success": True, "message": "Team reset successfully"}


@router.delete("/teams/{team_id}")
async def delete_team(
    team_id: UUID,
    admin: bool = Depends(verify_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a team and all associated data.
    """
    from sqlalchemy import select
    from app.models.team import Team
    
    result = await db.execute(select(Team).where(Team.id == team_id))
    team = result.scalar_one_or_none()
    
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )
    
    await db.delete(team)
    await db.commit()
    
    return {"success": True, "message": f"Team '{team.team_name}' deleted"}


@router.get("/announcements")
async def get_announcements(
    admin: bool = Depends(verify_admin)
):
    """
    Get current announcements.
    
    Note: In polling-based architecture, use this to store/retrieve announcements
    from database if real-time broadcasting is needed.
    """
    return {
        "success": True,
        "announcements": [],
        "message": "Announcements feature - implement with database storage if needed"
    }
