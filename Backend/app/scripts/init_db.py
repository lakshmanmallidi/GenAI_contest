"""
Database initialization script.
Creates all tables in Supabase PostgreSQL.

Run: python -m app.scripts.init_db
"""

import asyncio
from app.database import Base, async_engine, sync_engine
from app.models import Team, Participant, TaskSubmission, TokenClaim, VoteRecord


def init_db_sync():
    """Initialize database tables synchronously."""
    print("🔧 Creating database tables...")
    
    # Import all models to register them with Base
    from app.models.team import Team
    from app.models.participant import Participant
    from app.models.submission import TaskSubmission
    from app.models.token_claim import TokenClaim
    from app.models.vote import VoteRecord
    
    # Create all tables
    Base.metadata.create_all(bind=sync_engine)
    
    print("✅ Database tables created successfully!")
    print("\nTables created:")
    for table in Base.metadata.tables:
        print(f"  - {table}")


async def init_db_async():
    """Initialize database tables asynchronously."""
    print("🔧 Creating database tables...")
    
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    print("✅ Database tables created successfully!")


if __name__ == "__main__":
    init_db_sync()
