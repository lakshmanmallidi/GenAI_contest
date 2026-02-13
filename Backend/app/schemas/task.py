"""Task-related schemas."""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import datetime


# ================== Task 1: RAG Evaluation ==================

class QuestionAnswer(BaseModel):
    """Schema for a single question-answer pair."""
    question: str = Field(..., min_length=1)
    answer: str = Field(..., min_length=1)


class RAGSubmissionRequest(BaseModel):
    """Schema for RAG task submission."""
    team_id: UUID
    team_name: str
    answers: List[QuestionAnswer] = Field(..., min_length=1, max_length=15)


class QuestionScore(BaseModel):
    """Schema for individual question scoring result."""
    question_number: int
    question: str
    submitted_answer: str
    similarity_score: float
    points_earned: float
    feedback: str


class RAGSubmissionResponse(BaseModel):
    """Schema for RAG task submission response."""
    success: bool
    team_id: UUID
    total_points: float
    max_points: int = 10
    breakdown: List[QuestionScore]
    message: str
    already_completed: bool = False


# ================== Task 2: MCP Tools ==================

class MCPToolRequest(BaseModel):
    """Base schema for MCP tool requests."""
    team_id: UUID
    team_name: str


class MCPRegisterTeamRequest(MCPToolRequest):
    """Schema for MCP Tool 1: Register Team."""
    pass


class MCPRegisterTeamResponse(BaseModel):
    """Schema for MCP Tool 1 response."""
    success: bool
    message: str
    points_awarded: int
    team_name: str


class MCPVoteFoodRequest(MCPToolRequest):
    """Schema for MCP Tool 2: Vote Favorite Food."""
    choice: int = Field(..., ge=1, le=4, description="1=Pizza, 2=Burger, 3=Biryani, 4=Pasta")


class FoodRanking(BaseModel):
    """Schema for food ranking."""
    food_name: str
    votes: int
    rank: int


class MCPVoteFoodResponse(BaseModel):
    """Schema for MCP Tool 2 response."""
    success: bool
    message: str
    points_awarded: int
    your_vote: str
    rankings: List[FoodRanking]
    total_votes: int


class MCPPlaceholderRequest(MCPToolRequest):
    """Schema for MCP Tool 3: Code Breaker Challenge."""
    puzzle_number: int  # 1, 2, or 3
    answer: str  # The solution to the puzzle


class MCPPlaceholderResponse(BaseModel):
    """Schema for MCP Tool 3 response."""
    success: bool
    message: str
    points_awarded: int = 0
    puzzles_solved: List[int] = []
    total_points: int = 0


# ================== Task 3: Token Hunt ==================

class TokenClaimRequest(BaseModel):
    """Schema for token claim request."""
    team_id: UUID
    team_name: str
    token: str = Field(..., min_length=1, max_length=50)


class TokenClaimResponse(BaseModel):
    """Schema for token claim response."""
    valid: bool
    message: str
    points_earned: int
    tokens_found: int
    tokens_remaining: int
    total_possible: int = 5


# ================== General Task Schemas ==================

class TaskStatusResponse(BaseModel):
    """Schema for task status."""
    task_number: int
    task_name: str
    description: str
    max_points: int
    current_points: int
    is_completed: bool
    is_locked: bool
    attempts: int
    # MCP-specific fields (optional, only for task 2)
    register_completed: Optional[bool] = None
    vote_completed: Optional[bool] = None
    placeholder_completed: Optional[bool] = None


class AllTasksStatusResponse(BaseModel):
    """Schema for all tasks status."""
    team_id: UUID
    team_name: str
    total_score: int
    max_total_score: int = 30
    tasks: List[TaskStatusResponse]


class SubmissionHistoryItem(BaseModel):
    """Schema for submission history item."""
    id: UUID
    task_number: int
    task_type: str
    score: int
    status: str
    submitted_at: datetime
    
    class Config:
        from_attributes = True


class SubmissionHistoryResponse(BaseModel):
    """Schema for submission history."""
    team_id: UUID
    submissions: List[SubmissionHistoryItem]
    total_count: int
