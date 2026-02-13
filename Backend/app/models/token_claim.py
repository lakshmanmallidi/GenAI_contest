"""TokenClaim model for tracking discovered tokens in Task 3."""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class TokenClaim(Base):
    """TokenClaim model for tracking token discoveries in the treasure hunt."""
    
    __tablename__ = "token_claims"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    team_id = Column(UUID(as_uuid=True), ForeignKey("teams.id", ondelete="CASCADE"), nullable=False)
    
    token_value = Column(String(50), nullable=False)
    points_awarded = Column(Integer, default=2)
    
    # Timestamps
    claimed_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    team = relationship("Team", back_populates="token_claims")
    
    def __repr__(self):
        return f"<TokenClaim(team_id={self.team_id}, token={self.token_value})>"
