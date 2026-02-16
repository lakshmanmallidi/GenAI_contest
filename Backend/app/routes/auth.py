"""Authentication routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.database import get_db
from app.services import auth as auth_service
from app.schemas.auth import (
    TeamRegisterRequest,
    TeamRegisterResponse,
    TeamLoginRequest,
    TeamLoginResponse,
    TeamMeResponse,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])
security = HTTPBearer()


async def get_current_team(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> dict:
    """Dependency to get current authenticated team from token."""
    token = credentials.credentials
    payload = auth_service.verify_token(token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    if payload.get("type") != "team":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type"
        )
    
    team_id = payload.get("sub")  # Keep as string for SQLite
    team = await auth_service.get_team_by_id(db, team_id)
    
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )
    
    return {"team": team, "payload": payload}


@router.post("/register", response_model=TeamRegisterResponse)
async def register_team(
    request: TeamRegisterRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Register a new team with participants.
    
    - **team_name**: Name of the team (2-100 characters)
    - **participants**: List of 1-3 participants with names
    
    Returns the team details including the **team_code** needed for login.
    """
    try:
        response = await auth_service.register_team(db, request)
        return response
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to register team: {str(e)}"
        )


@router.post("/login", response_model=TeamLoginResponse)
async def login_team(
    request: TeamLoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Login with team code.
    
    - **team_code**: The 6-character code received during registration
    
    Returns a JWT access token for authenticated requests.
    """
    response = await auth_service.login_team(db, request)
    
    if not response:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid team code"
        )
    
    return response


@router.get("/me", response_model=TeamMeResponse)
async def get_current_team_info(
    current: dict = Depends(get_current_team),
    db: AsyncSession = Depends(get_db)
):
    """
    Get current team's information including scores.
    
    Requires authentication via Bearer token.
    """
    team = current["team"]
    response = await auth_service.get_team_info(db, team.id)
    
    if not response:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )
    
    return response


@router.get("/verify")
async def verify_token(
    current: dict = Depends(get_current_team)
):
    """
    Verify if the current token is valid.
    """
    return {
        "valid": True,
        "team_id": str(current["team"].id),
        "team_name": current["team"].team_name
    }
