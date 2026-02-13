"""Authentication schemas."""
from pydantic import BaseModel, Field
from typing import List, Optional
from uuid import UUID
from datetime import datetime


class ParticipantCreate(BaseModel):
    """Schema for creating a participant."""
    name: str = Field(..., min_length=1, max_length=100)
    email: Optional[str] = Field(None, max_length=255)


class TeamRegisterRequest(BaseModel):
    """Schema for team registration request."""
    team_name: str = Field(..., min_length=2, max_length=100)
    participants: List[ParticipantCreate] = Field(..., min_length=1, max_length=3)


class TeamRegisterResponse(BaseModel):
    """Schema for team registration response."""
    id: UUID
    team_name: str
    team_code: str
    message: str
    participants: List[str]
    
    class Config:
        from_attributes = True


class TeamLoginRequest(BaseModel):
    """Schema for team login request."""
    team_code: str = Field(..., min_length=6, max_length=10)


class TeamLoginResponse(BaseModel):
    """Schema for team login response."""
    access_token: str
    token_type: str = "bearer"
    team_id: UUID
    team_name: str


class ParticipantResponse(BaseModel):
    """Schema for participant response."""
    id: UUID
    name: str
    email: Optional[str]
    
    class Config:
        from_attributes = True


class TeamMeResponse(BaseModel):
    """Schema for current team info response."""
    id: UUID
    team_name: str
    team_code: str
    total_score: int
    task1_score: int
    task2_score: int
    task3_score: int
    task1_completed: bool
    task2_completed: bool
    task3_completed: bool
    participants: List[ParticipantResponse]
    created_at: datetime
    
    class Config:
        from_attributes = True
