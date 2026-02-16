"""RAG Evaluation service for Task 1."""
import httpx
from typing import List, Tuple, Dict, Optional
from uuid import UUID
import json
import os

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models.team import Team
from app.models.submission import TaskSubmission
from app.schemas.task import (
    RAGSubmissionRequest,
    RAGSubmissionResponse,
    QuestionAnswer,
    QuestionScore,
)

settings = get_settings()

# Path to precomputed embeddings file
EMBEDDINGS_FILE = os.path.join(
    os.path.dirname(__file__), 
    "..", 
    "..", 
    "data", 
    "expected_answer_embeddings.json"
)

# Cache for precomputed embeddings
_precomputed_embeddings: Optional[Dict] = None

# Cache for expected answers loaded from precomputed file
_expected_answers: Optional[Dict] = None


def load_precomputed_embeddings() -> Dict:
    """
    Load precomputed embeddings from file.
    This is called once at startup to cache all expected answer embeddings.
    """
    global _precomputed_embeddings, _expected_answers
    
    if _precomputed_embeddings is not None:
        return _precomputed_embeddings
    
    try:
        if os.path.exists(EMBEDDINGS_FILE):
            with open(EMBEDDINGS_FILE, 'r', encoding='utf-8') as f:
                _precomputed_embeddings = json.load(f)
            
            # Build EXPECTED_ANSWERS from the loaded embeddings
            _expected_answers = {}
            embeddings_data = _precomputed_embeddings.get('embeddings', {})
            for question_num_str, data in embeddings_data.items():
                question_num = int(question_num_str)
                _expected_answers[question_num] = {
                    "question": data.get("question", ""),
                    "answer": data.get("answer", "")
                }
            
            print(f"✅ Loaded {len(_expected_answers)} precomputed answer embeddings")
            print(f"   Model: {_precomputed_embeddings.get('model_embedding', 'unknown')}")
            return _precomputed_embeddings
        else:
            print(f"⚠️  Precomputed embeddings file not found: {EMBEDDINGS_FILE}")
            print("   Embeddings will be computed on-the-fly (slower)")
            _expected_answers = {}
            return {"embeddings": {}}
    except Exception as e:
        print(f"⚠️  Error loading precomputed embeddings: {e}")
        print("   Embeddings will be computed on-the-fly (slower)")
        _expected_answers = {}
        return {"embeddings": {}}


def get_precomputed_embedding(question_num: int) -> Optional[List[float]]:
    """
    Get precomputed embedding for an expected answer.
    Returns None if not available.
    """
    embeddings_data = load_precomputed_embeddings()
    embeddings = embeddings_data.get("embeddings", {})
    
    question_data = embeddings.get(str(question_num))
    if question_data:
        return question_data.get("embedding")
    
    return None


async def get_embedding(text: str) -> List[float]:
    """Get embedding for text using Ollama."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{settings.ollama_base_url}/api/embeddings",
                json={
                    "model": settings.ollama_embed_model,
                    "prompt": text
                }
            )
            response.raise_for_status()
            data = response.json()
            return data.get("embedding", [])
        except Exception as e:
            print(f"Error getting embedding: {e}")
            return []


def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """Calculate cosine similarity between two vectors."""
    if not vec1 or not vec2 or len(vec1) != len(vec2):
        return 0.0
    
    dot_product = sum(a * b for a, b in zip(vec1, vec2))
    magnitude1 = sum(a * a for a in vec1) ** 0.5
    magnitude2 = sum(b * b for b in vec2) ** 0.5
    
    if magnitude1 == 0 or magnitude2 == 0:
        return 0.0
    
    return dot_product / (magnitude1 * magnitude2)


def get_expected_answers() -> Dict:
    """Get expected answers dictionary. Loads from precomputed file if available."""
    global _expected_answers
    
    if _expected_answers is None:
        load_precomputed_embeddings()
    
    return _expected_answers or {}


async def evaluate_answer(question_num: int, submitted_answer: str) -> Tuple[float, float, str]:
    """
    Evaluate a single answer against expected answer.
    Uses precomputed embeddings for expected answers to speed up evaluation.
    Returns: (similarity_score, points_earned, feedback)
    """
    expected_answers = get_expected_answers()
    
    if question_num not in expected_answers:
        return 0.0, 0.0, "Invalid question number"
    
    expected = expected_answers
    
    return dot_product / (norm1 * norm2)


async def evaluate_answer(question_num: int, submitted_answer: str) -> Tuple[float, float, str]:
    """
    Evaluate a single answer against expected answer.
    Uses precomputed embeddings for expected answers to speed up evaluation.
    Returns: (similarity_score, points_earned, feedback)
    """
    expected_answers = get_expected_answers()
    if question_num not in expected_answers:
        return 0.0, 0.0, "Invalid question number"
    
    expected = expected_answers[question_num]["answer"]
    
    # Try to get precomputed embedding for expected answer
    expected_embedding = get_precomputed_embedding(question_num)
    
    # If precomputed embedding not available, compute it on-the-fly
    if expected_embedding is None:
        print(f"  Computing embedding for expected answer {question_num} on-the-fly...")
        expected_embedding = await get_embedding(expected)
    
    # Always compute embedding for submitted answer (can't precompute these)
    submitted_embedding = await get_embedding(submitted_answer)
    
    if not expected_embedding or not submitted_embedding:
        # Fallback to simple text comparison if embeddings fail
        similarity = simple_similarity(expected, submitted_answer)
    else:
        similarity = cosine_similarity(expected_embedding, submitted_embedding)
    
    # Calculate points (max 0.5 per question, total 10 for 20 questions)
    max_points_per_question = 10.0 / 20.0  # 0.5
    
    if similarity >= 0.90:
        points = max_points_per_question
        feedback = "Excellent! Very accurate answer."
    elif similarity >= 0.80:
        points = max_points_per_question * 0.85
        feedback = "Good answer with strong understanding."
    elif similarity >= 0.70:
        points = max_points_per_question * 0.70
        feedback = "Decent answer, but missing some key points."
    elif similarity >= 0.60:
        points = max_points_per_question * 0.50
        feedback = "Partial understanding demonstrated."
    elif similarity >= 0.50:
        points = max_points_per_question * 0.30
        feedback = "Basic understanding, but needs improvement."
    else:
        points = 0.0
        feedback = "Answer does not match expected understanding."
    
    return similarity, points, feedback


def simple_similarity(text1: str, text2: str) -> float:
    """Simple word overlap similarity as fallback."""
    words1 = set(text1.lower().split())
    words2 = set(text2.lower().split())
    
    if not words1 or not words2:
        return 0.0
    
    intersection = words1 & words2
    union = words1 | words2
    
    return len(intersection) / len(union)


async def evaluate_rag_submission(
    db: AsyncSession,
    request: RAGSubmissionRequest
) -> RAGSubmissionResponse:
    """Evaluate RAG submission and update team score."""
    
    # Get team
    result = await db.execute(select(Team).where(Team.id == request.team_id))
    team = result.scalar_one_or_none()
    
    if not team:
        return RAGSubmissionResponse(
            success=False,
            team_id=request.team_id,
            total_points=0,
            breakdown=[],
            message="Team not found",
            already_completed=False
        )
    
    # Check if already completed with full score
    if team.task1_completed and team.task1_score >= 10:
        return RAGSubmissionResponse(
            success=False,
            team_id=request.team_id,
            total_points=team.task1_score,
            breakdown=[],
            message="Task 1 already completed with full score. No more attempts allowed.",
            already_completed=True
        )
    
    # Evaluate each answer
    breakdown = []
    total_points = 0.0
    
    for i, qa in enumerate(request.answers, 1):
        question_num = i
        if question_num > 20:
            break
            
        similarity, points, feedback = await evaluate_answer(question_num, qa.answer)
        
        breakdown.append(QuestionScore(
            question_number=question_num,
            question=qa.question,
            submitted_answer=qa.answer[:200] + "..." if len(qa.answer) > 200 else qa.answer,
            similarity_score=round(similarity, 4),
            points_earned=round(points, 2),
            feedback=feedback
        ))
        
        total_points += points
    
    # Round total
    total_points = round(total_points, 2)
    
    # Only update if new score is higher
    if total_points > team.task1_score:
        team.task1_score = int(total_points)
        team.total_score = team.task1_score + team.task2_score + team.task3_score
        
        if total_points >= 10:
            team.task1_completed = True
    
    # Record submission
    submission = TaskSubmission(
        team_id=team.id,
        task_number=1,
        task_type="rag",
        submission_data={"answers": [qa.model_dump() for qa in request.answers]},
        score=int(total_points),
        max_score=10,
        similarity_score=total_points / 10,
        is_successful="success" if total_points >= 8 else "partial" if total_points >= 5 else "failed"
    )
    db.add(submission)
    
    await db.commit()
    
    return RAGSubmissionResponse(
        success=True,
        team_id=request.team_id,
        total_points=total_points,
        breakdown=breakdown,
        message=f"Submission evaluated! You earned {total_points:.2f} out of 10 points.",
        already_completed=team.task1_completed
    )


def get_rag_questions() -> List[dict]:
    """Get the list of RAG questions for participants."""
    expected_answers = get_expected_answers()
    return [
        {"number": num, "question": data["question"]}
        for num, data in expected_answers.items()
    ]


# Preload embeddings when this module is imported
# This ensures they're cached and ready for use
def init_embeddings():
    """Initialize by loading precomputed embeddings into cache."""
    load_precomputed_embeddings()


# Auto-initialize on import
init_embeddings()
