"""Authentication service for team management."""
import secrets
import string
from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID

from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.config import get_settings
from app.models.team import Team
from app.models.participant import Participant
from app.schemas.auth import (
    TeamRegisterRequest,
    TeamRegisterResponse,
    TeamLoginRequest,
    TeamLoginResponse,
    TeamMeResponse,
    ParticipantResponse,
)

settings = get_settings()


def generate_team_code(length: int = 6) -> str:
    """Generate a unique alphanumeric team code."""
    characters = string.ascii_uppercase + string.digits
    return ''.join(secrets.choice(characters) for _ in range(length))


def create_access_token(team_id: UUID, team_name: str) -> str:
    """Create JWT access token for a team."""
    expire = datetime.utcnow() + timedelta(hours=settings.jwt_expiration_hours)
    to_encode = {
        "sub": str(team_id),
        "team_name": team_name,
        "exp": expire,
        "type": "team"
    }
    return jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_admin_token() -> str:
    """Create JWT access token for admin."""
    expire = datetime.utcnow() + timedelta(hours=settings.jwt_expiration_hours)
    to_encode = {
        "sub": "admin",
        "exp": expire,
        "type": "admin"
    }
    return jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def verify_token(token: str) -> Optional[dict]:
    """Verify and decode JWT token."""
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        return payload
    except JWTError:
        return None


async def get_team_by_id(db: AsyncSession, team_id: UUID) -> Optional[Team]:
    """Get team by ID with participants loaded."""
    result = await db.execute(
        select(Team)
        .options(selectinload(Team.participants))
        .where(Team.id == team_id)
    )
    return result.scalar_one_or_none()


async def get_team_by_code(db: AsyncSession, team_code: str) -> Optional[Team]:
    """Get team by team code."""
    result = await db.execute(
        select(Team)
        .options(selectinload(Team.participants))
        .where(Team.team_code == team_code.upper())
    )
    return result.scalar_one_or_none()


async def register_team(db: AsyncSession, request: TeamRegisterRequest) -> TeamRegisterResponse:
    """Register a new team with participants."""
    # Generate unique team code
    while True:
        team_code = generate_team_code()
        existing = await db.execute(select(Team).where(Team.team_code == team_code))
        if not existing.scalar_one_or_none():
            break
    
    # Create team
    team = Team(
        team_name=request.team_name,
        team_code=team_code,
        total_score=0,
    )
    db.add(team)
    await db.flush()  # Get team ID
    
    # Create participants
    participant_names = []
    for p in request.participants:
        participant = Participant(
            team_id=team.id,
            name=p.name,
            email=p.email
        )
        db.add(participant)
        participant_names.append(p.name)
    
    await db.commit()
    await db.refresh(team)
    
    return TeamRegisterResponse(
        id=team.id,
        team_name=team.team_name,
        team_code=team.team_code,
        message="Team registered successfully! Save your team code - you'll need it to login.",
        participants=participant_names
    )


async def login_team(db: AsyncSession, request: TeamLoginRequest) -> Optional[TeamLoginResponse]:
    """Authenticate team by team code."""
    team = await get_team_by_code(db, request.team_code)
    if not team:
        return None
    
    token = create_access_token(team.id, team.team_name)
    
    return TeamLoginResponse(
        access_token=token,
        token_type="bearer",
        team_id=team.id,
        team_name=team.team_name
    )


async def get_team_info(db: AsyncSession, team_id: UUID) -> Optional[TeamMeResponse]:
    """Get current team information."""
    team = await get_team_by_id(db, team_id)
    if not team:
        return None
    
    participants = [
        ParticipantResponse(id=p.id, name=p.name, email=p.email)
        for p in team.participants
    ]
    
    return TeamMeResponse(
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
        participants=participants,
        created_at=team.created_at
    )


async def validate_team(db: AsyncSession, team_id: UUID, team_name: str) -> Optional[Team]:
    """Validate that team exists and name matches."""
    team = await get_team_by_id(db, team_id)
    if not team:
        return None
    if team.team_name.lower() != team_name.lower():
        return None
    return team
