"""VoteRecord model for MCP Tool 2 (favorite food voting)."""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class VoteRecord(Base):
    """VoteRecord model for tracking food votes from MCP Tool 2."""
    
    __tablename__ = "vote_records"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    team_id = Column(UUID(as_uuid=True), ForeignKey("teams.id", ondelete="CASCADE"), nullable=False)
    
    # Food choices: 1=Pizza, 2=Burger, 3=Biryani, 4=Pasta
    food_choice = Column(Integer, nullable=False)
    food_name = Column(String(50), nullable=False)
    
    # Timestamps
    voted_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    team = relationship("Team", back_populates="votes")
    
    def __repr__(self):
        return f"<VoteRecord(team_id={self.team_id}, choice={self.food_choice})>"
