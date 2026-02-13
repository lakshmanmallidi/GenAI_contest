"""TaskSubmission model for tracking task attempts."""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, JSON, Float
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class TaskSubmission(Base):
    """TaskSubmission model for tracking all task submission attempts."""
    
    __tablename__ = "task_submissions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    team_id = Column(UUID(as_uuid=True), ForeignKey("teams.id", ondelete="CASCADE"), nullable=False)
    
    task_number = Column(Integer, nullable=False)  # 1, 2, or 3
    task_type = Column(String(50), nullable=False)  # 'rag', 'mcp_tool1', 'mcp_tool2', 'mcp_tool3', 'token'
    
    # Submission data
    submission_data = Column(JSON, nullable=True)
    
    # Scoring
    score = Column(Integer, default=0)
    max_score = Column(Integer, default=0)
    similarity_score = Column(Float, nullable=True)  # For RAG tasks
    
    # Status
    is_successful = Column(String(20), default="pending")  # pending, partial, success, failed
    error_message = Column(String(500), nullable=True)
    
    # Timestamps
    submitted_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    team = relationship("Team", back_populates="submissions")
    
    def __repr__(self):
        return f"<TaskSubmission(team_id={self.team_id}, task={self.task_number}, score={self.score})>"
