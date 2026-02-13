"""Team schemas."""
from pydantic import BaseModel
from typing import List, Optional
from uuid import UUID
from datetime import datetime


class TeamBase(BaseModel):
    """Base team schema."""
    team_name: str
    team_code: str


class TeamScore(BaseModel):
    """Schema for team score information."""
    total_score: int
    task1_score: int
    task2_score: int
    task3_score: int


class TeamStatus(BaseModel):
    """Schema for team task completion status."""
    task1_completed: bool
    task2_completed: bool
    task3_completed: bool


class TeamDetail(TeamBase, TeamScore, TeamStatus):
    """Detailed team schema."""
    id: UUID
    created_at: datetime
    updated_at: datetime
    participant_count: int
    
    class Config:
        from_attributes = True


class TeamListResponse(BaseModel):
    """Schema for list of teams."""
    teams: List[TeamDetail]
    total_count: int


class TeamUpdateRequest(BaseModel):
    """Schema for updating team (admin)."""
    team_name: Optional[str] = None
    total_score: Optional[int] = None
    task1_score: Optional[int] = None
    task2_score: Optional[int] = None
    task3_score: Optional[int] = None
    task1_completed: Optional[bool] = None
    task2_completed: Optional[bool] = None
    task3_completed: Optional[bool] = None
