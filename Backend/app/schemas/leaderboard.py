"""Leaderboard schemas."""
from pydantic import BaseModel
from typing import List, Optional
from uuid import UUID
from datetime import datetime


class LeaderboardEntry(BaseModel):
    """Schema for a single leaderboard entry."""
    rank: int
    team_id: UUID
    team_name: str
    total_score: int
    task1_score: int
    task2_score: int
    task3_score: int
    task1_completed: bool
    task2_completed: bool
    task3_completed: bool
    is_top_three: bool = False
    
    class Config:
        from_attributes = True


class LeaderboardResponse(BaseModel):
    """Schema for leaderboard response."""
    entries: List[LeaderboardEntry]
    total_teams: int
    last_updated: datetime


# ================== Admin Schemas ==================

class AdminLoginRequest(BaseModel):
    """Schema for admin login."""
    secret_key: str


class AdminLoginResponse(BaseModel):
    """Schema for admin login response."""
    success: bool
    message: str
    access_token: Optional[str] = None


class AdminTeamDetail(BaseModel):
    """Schema for admin team detail view."""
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
    participant_names: List[str]
    submission_count: int
    tokens_claimed: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class AdminDashboardStats(BaseModel):
    """Schema for admin dashboard statistics."""
    total_teams: int
    total_participants: int
    total_submissions: int
    total_tokens_claimed: int
    average_score: float
    task1_completion_rate: float
    task2_completion_rate: float
    task3_completion_rate: float
    top_score: int
    food_vote_distribution: dict


class AdminSubmissionDetail(BaseModel):
    """Schema for admin submission detail."""
    id: UUID
    team_name: str
    team_id: UUID
    task_number: int
    task_type: str
    score: int
    status: str
    submitted_at: datetime
    submission_data: Optional[dict] = None
    
    class Config:
        from_attributes = True


class AdminResetTeamRequest(BaseModel):
    """Schema for resetting team scores."""
    reset_scores: bool = True
    reset_submissions: bool = False
    reset_tokens: bool = False
