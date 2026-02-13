"""Leaderboard service for real-time rankings."""
from typing import List
from datetime import datetime
from uuid import UUID

from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.team import Team
from app.models.submission import TaskSubmission
from app.models.token_claim import TokenClaim
from app.models.vote import VoteRecord
from app.schemas.leaderboard import (
    LeaderboardEntry,
    LeaderboardResponse,
    AdminTeamDetail,
    AdminDashboardStats,
    AdminSubmissionDetail,
)


async def get_leaderboard(db: AsyncSession, limit: int = 50) -> LeaderboardResponse:
    """Get current leaderboard rankings."""
    result = await db.execute(
        select(Team)
        .order_by(desc(Team.total_score), Team.created_at)
        .limit(limit)
    )
    teams = result.scalars().all()
    
    entries = []
    for rank, team in enumerate(teams, 1):
        entries.append(LeaderboardEntry(
            rank=rank,
            team_id=team.id,
            team_name=team.team_name,
            total_score=team.total_score,
            task1_score=team.task1_score,
            task2_score=team.task2_score,
            task3_score=team.task3_score,
            task1_completed=team.task1_completed,
            task2_completed=team.task2_completed,
            task3_completed=team.task3_completed,
            is_top_three=rank <= 3
        ))
    
    # Get total team count
    count_result = await db.execute(select(func.count(Team.id)))
    total_teams = count_result.scalar() or 0
    
    return LeaderboardResponse(
        entries=entries,
        total_teams=total_teams,
        last_updated=datetime.utcnow()
    )


async def get_team_rank(db: AsyncSession, team_id: UUID) -> int:
    """Get a specific team's current rank."""
    result = await db.execute(
        select(Team)
        .order_by(desc(Team.total_score), Team.created_at)
    )
    teams = result.scalars().all()
    
    for rank, team in enumerate(teams, 1):
        if team.id == team_id:
            return rank
    
    return 0


# ================== Admin Services ==================

async def get_admin_teams(db: AsyncSession) -> List[AdminTeamDetail]:
    """Get all teams with admin details."""
    from sqlalchemy.orm import selectinload
    
    result = await db.execute(
        select(Team)
        .options(selectinload(Team.participants))
        .options(selectinload(Team.submissions))
        .options(selectinload(Team.token_claims))
        .order_by(desc(Team.total_score))
    )
    teams = result.scalars().all()
    
    admin_teams = []
    for team in teams:
        admin_teams.append(AdminTeamDetail(
            id=team.id,
            team_name=team.team_name,
            team_code=team.team_code,
            total_score=team.total_score,
            task1_score=team.task1_score,
            task2_score=team.task2_score,
            task3_score=team.task3_score,
            task1_completed=team.task1_completed,
            task2_completed=team.task2_completed,
            task3_completed=team.task3_completed,
            participant_names=[p.name for p in team.participants],
            submission_count=len(team.submissions),
            tokens_claimed=len(team.token_claims),
            created_at=team.created_at
        ))
    
    return admin_teams


async def get_admin_dashboard_stats(db: AsyncSession) -> AdminDashboardStats:
    """Get admin dashboard statistics."""
    # Total teams
    teams_result = await db.execute(select(func.count(Team.id)))
    total_teams = teams_result.scalar() or 0
    
    # Total participants
    from app.models.participant import Participant
    participants_result = await db.execute(select(func.count(Participant.id)))
    total_participants = participants_result.scalar() or 0
    
    # Total submissions
    submissions_result = await db.execute(select(func.count(TaskSubmission.id)))
    total_submissions = submissions_result.scalar() or 0
    
    # Total tokens claimed
    tokens_result = await db.execute(select(func.count(TokenClaim.id)))
    total_tokens_claimed = tokens_result.scalar() or 0
    
    # Average score
    avg_result = await db.execute(select(func.avg(Team.total_score)))
    average_score = float(avg_result.scalar() or 0)
    
    # Task completion rates
    if total_teams > 0:
        task1_complete = await db.execute(
            select(func.count(Team.id)).where(Team.task1_completed == True)
        )
        task2_complete = await db.execute(
            select(func.count(Team.id)).where(Team.task2_completed == True)
        )
        task3_complete = await db.execute(
            select(func.count(Team.id)).where(Team.task3_completed == True)
        )
        
        task1_rate = (task1_complete.scalar() or 0) / total_teams * 100
        task2_rate = (task2_complete.scalar() or 0) / total_teams * 100
        task3_rate = (task3_complete.scalar() or 0) / total_teams * 100
    else:
        task1_rate = task2_rate = task3_rate = 0.0
    
    # Top score
    top_result = await db.execute(select(func.max(Team.total_score)))
    top_score = top_result.scalar() or 0
    
    # Food vote distribution
    food_votes = {}
    for choice in [1, 2, 3, 4]:
        food_names = {1: "Pizza", 2: "Burger", 3: "Biryani", 4: "Pasta"}
        count_result = await db.execute(
            select(func.count(VoteRecord.id)).where(VoteRecord.food_choice == choice)
        )
        food_votes[food_names[choice]] = count_result.scalar() or 0
    
    return AdminDashboardStats(
        total_teams=total_teams,
        total_participants=total_participants,
        total_submissions=total_submissions,
        total_tokens_claimed=total_tokens_claimed,
        average_score=round(average_score, 2),
        task1_completion_rate=round(task1_rate, 1),
        task2_completion_rate=round(task2_rate, 1),
        task3_completion_rate=round(task3_rate, 1),
        top_score=top_score,
        food_vote_distribution=food_votes
    )


async def get_admin_submissions(
    db: AsyncSession,
    task_number: int = None,
    limit: int = 100
) -> List[AdminSubmissionDetail]:
    """Get submissions for admin review."""
    from sqlalchemy.orm import selectinload
    
    query = select(TaskSubmission).options(
        selectinload(TaskSubmission.team)
    ).order_by(desc(TaskSubmission.submitted_at))
    
    if task_number:
        query = query.where(TaskSubmission.task_number == task_number)
    
    query = query.limit(limit)
    
    result = await db.execute(query)
    submissions = result.scalars().all()
    
    return [
        AdminSubmissionDetail(
            id=sub.id,
            team_name=sub.team.team_name,
            team_id=sub.team_id,
            task_number=sub.task_number,
            task_type=sub.task_type,
            score=sub.score,
            status=sub.is_successful,
            submitted_at=sub.submitted_at,
            submission_data=sub.submission_data
        )
        for sub in submissions
    ]


async def reset_team_scores(
    db: AsyncSession,
    team_id: UUID,
    reset_scores: bool = True,
    reset_submissions: bool = False,
    reset_tokens: bool = False
) -> bool:
    """Reset team scores and optionally submissions/tokens."""
    result = await db.execute(select(Team).where(Team.id == team_id))
    team = result.scalar_one_or_none()
    
    if not team:
        return False
    
    if reset_scores:
        team.total_score = 0
        team.task1_score = 0
        team.task2_score = 0
        team.task3_score = 0
        team.task1_completed = False
        team.task2_completed = False
        team.task3_completed = False
        team.mcp_tool1_used = False
        team.mcp_tool2_used = False
        team.mcp_tool3_used = False
    
    if reset_submissions:
        await db.execute(
            TaskSubmission.__table__.delete().where(TaskSubmission.team_id == team_id)
        )
    
    if reset_tokens:
        await db.execute(
            TokenClaim.__table__.delete().where(TokenClaim.team_id == team_id)
        )
    
    await db.commit()
    return True
