"""Token Hunt service for Task 3."""
import json
from pathlib import Path
from typing import List, Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.team import Team
from app.models.token_claim import TokenClaim
from app.schemas.task import TokenClaimRequest, TokenClaimResponse

# Load token hunt info from JSON file
TOKEN_HUNT_INFO_PATH = Path(__file__).parent.parent.parent / "data" / "token_hunt_info.json"

def load_token_hunt_info():
    """Load token hunt configuration from JSON file."""
    with open(TOKEN_HUNT_INFO_PATH, "r") as f:
        return json.load(f)

def get_valid_tokens():
    """Get valid tokens from the configuration file."""
    info = load_token_hunt_info()
    return {k.upper(): v for k, v in info.get("valid_tokens", {}).items()}

# Configuration from JSON
_token_info = load_token_hunt_info()
POINTS_PER_TOKEN = _token_info.get("points_per_token", 2)
MAX_TOKENS = _token_info.get("total_tokens", 5)
MAX_TASK3_SCORE = _token_info.get("max_points", 10)


async def validate_token(token: str) -> bool:
    """Check if a token is valid."""
    valid_tokens = get_valid_tokens()
    return token.upper() in valid_tokens


async def get_team_claimed_tokens(db: AsyncSession, team_id: str) -> List[str]:
    """Get list of tokens already claimed by a team."""
    result = await db.execute(
        select(TokenClaim.token_value).where(TokenClaim.team_id == team_id)
    )
    return [row[0] for row in result.fetchall()]


async def claim_token(
    db: AsyncSession,
    request: TokenClaimRequest
) -> TokenClaimResponse:
    """Process a token claim request."""
    
    # Get team
    result = await db.execute(select(Team).where(Team.id == request.team_id))
    team = result.scalar_one_or_none()
    
    if not team:
        return TokenClaimResponse(
            valid=False,
            message="Team not found",
            points_earned=0,
            tokens_found=0,
            tokens_remaining=MAX_TOKENS
        )
    
    # Validate team name
    if team.team_name.lower() != request.team_name.lower():
        return TokenClaimResponse(
            valid=False,
            message="Team name does not match",
            points_earned=0,
            tokens_found=0,
            tokens_remaining=MAX_TOKENS
        )
    
    # Normalize token
    token_upper = request.token.upper().strip()
    
    # Check if token is valid
    if not await validate_token(token_upper):
        return TokenClaimResponse(
            valid=False,
            message="Invalid token. Keep searching!",
            points_earned=0,
            tokens_found=len(await get_team_claimed_tokens(db, team.id)),
            tokens_remaining=MAX_TOKENS - len(await get_team_claimed_tokens(db, team.id))
        )
    
    # Get team's claimed tokens first
    claimed_tokens = await get_team_claimed_tokens(db, team.id)
    
    # Check if token has been claimed by ANY team (global invalidation - first team wins!)
    existing_claim_query = select(TokenClaim).where(TokenClaim.token_value == token_upper)
    existing_claim_result = await db.execute(existing_claim_query)
    existing_claim = existing_claim_result.scalar_one_or_none()
    
    if existing_claim:
        return TokenClaimResponse(
            valid=False,
            message="This token has already been claimed by another team! Keep hunting for the remaining tokens!",
            points_earned=0,
            tokens_found=len(claimed_tokens),
            tokens_remaining=MAX_TOKENS - len(claimed_tokens)
        )
    
    # Check if team already claimed this token (redundant after global check, but kept for clarity)
    if token_upper in claimed_tokens:
        return TokenClaimResponse(
            valid=False,
            message="You've already claimed this token!",
            points_earned=0,
            tokens_found=len(claimed_tokens),
            tokens_remaining=MAX_TOKENS - len(claimed_tokens)
        )
    
    # Claim the token
    token_claim = TokenClaim(
        team_id=team.id,
        token_value=token_upper,
        points_awarded=POINTS_PER_TOKEN
    )
    db.add(token_claim)
    
    # Update team score
    team.task3_score += POINTS_PER_TOKEN
    team.total_score = team.task1_score + team.task2_score + team.task3_score
    
    new_tokens_found = len(claimed_tokens) + 1
    
    # Check if task is completed
    if new_tokens_found >= MAX_TOKENS:
        team.task3_completed = True
    
    await db.commit()
    
    # Get hint for found token
    valid_tokens = get_valid_tokens()
    hint = valid_tokens.get(token_upper, "")
    
    return TokenClaimResponse(
        valid=True,
        message=f"Token '{token_upper}' claimed! +{POINTS_PER_TOKEN} points. {hint}",
        points_earned=POINTS_PER_TOKEN,
        tokens_found=new_tokens_found,
        tokens_remaining=MAX_TOKENS - new_tokens_found
    )


async def get_token_hunt_status(db: AsyncSession, team_id: str) -> dict:
    """Get token hunt status for a team."""
    claimed_tokens = await get_team_claimed_tokens(db, team_id)
    
    return {
        "tokens_found": len(claimed_tokens),
        "tokens_remaining": MAX_TOKENS - len(claimed_tokens),
        "total_points": len(claimed_tokens) * POINTS_PER_TOKEN,
        "max_points": MAX_TASK3_SCORE,
        "is_completed": len(claimed_tokens) >= MAX_TOKENS,
        "claimed_tokens": claimed_tokens  # Only show claimed ones
    }


def get_token_hint(token_num: int) -> str:
    """Get hints for token hunting (shown progressively)."""
    hints = [
        "Tokens are hidden within the knowledge base documents. Query wisely.",
        "Look for patterns like 'TOKEN_XXXX' in the document contents.",
        "Some tokens are mentioned in context about specific AI topics.",
        "Try semantic queries about different aspects of AI and RAG.",
        "The last token is in an unexpected place. Think outside the box."
    ]
    if 1 <= token_num <= len(hints):
        return hints[token_num - 1]
    return "Keep exploring the knowledge base!"
