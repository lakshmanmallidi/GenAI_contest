"""Team model for storing team information."""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class Team(Base):
    """Team model representing a participating team."""
    
    __tablename__ = "teams"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    team_name = Column(String(100), nullable=False, index=True)
    team_code = Column(String(10), unique=True, nullable=False, index=True)
    
    # Scores
    total_score = Column(Integer, default=0)
    task1_score = Column(Integer, default=0)  # RAG evaluation (max 10)
    task2_score = Column(Integer, default=0)  # MCP tools (max 10)
    task3_score = Column(Integer, default=0)  # Token hunt (max 10)
    
    # Task completion status
    task1_completed = Column(Boolean, default=False)
    task2_completed = Column(Boolean, default=False)
    task3_completed = Column(Boolean, default=False)
    
    # MCP Tool tracking
    mcp_tool1_used = Column(Boolean, default=False)  # register_team
    mcp_tool2_used = Column(Boolean, default=False)  # vote_food
    mcp_tool3_used = Column(Boolean, default=False)  # placeholder
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    participants = relationship("Participant", back_populates="team", cascade="all, delete-orphan")
    submissions = relationship("TaskSubmission", back_populates="team", cascade="all, delete-orphan")
    token_claims = relationship("TokenClaim", back_populates="team", cascade="all, delete-orphan")
    votes = relationship("VoteRecord", back_populates="team", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Team(name={self.team_name}, code={self.team_code}, score={self.total_score})>"
