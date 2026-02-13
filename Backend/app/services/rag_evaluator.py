"""RAG Evaluation service for Task 1."""
import httpx
from typing import List, Tuple
from uuid import UUID
import json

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

# Expected answers for the 15 RAG questions
# These are the "ground truth" answers that will be compared against
EXPECTED_ANSWERS = {
    1: {
        "question": "What is RAG (Retrieval-Augmented Generation)?",
        "answer": "RAG is a technique that combines retrieval-based methods with generative AI models. It retrieves relevant documents from a knowledge base and uses them as context for the language model to generate more accurate and grounded responses."
    },
    2: {
        "question": "What are vector embeddings?",
        "answer": "Vector embeddings are numerical representations of text, images, or other data in a high-dimensional space where similar items are positioned closer together. They enable semantic search and similarity comparisons."
    },
    3: {
        "question": "How does ChromaDB store and retrieve documents?",
        "answer": "ChromaDB stores documents along with their vector embeddings in a database. When querying, it converts the query to an embedding and performs similarity search to find the most relevant documents based on cosine similarity or other distance metrics."
    },
    4: {
        "question": "What is the role of an embedding model in RAG systems?",
        "answer": "The embedding model converts text into dense vector representations. It transforms both documents during indexing and queries during retrieval into the same vector space, enabling semantic similarity search."
    },
    5: {
        "question": "What is semantic search and how does it differ from keyword search?",
        "answer": "Semantic search understands the meaning and intent behind a query, finding relevant results even without exact keyword matches. Keyword search only matches exact words or phrases, missing semantically similar content."
    },
    6: {
        "question": "What is chunking in RAG and why is it important?",
        "answer": "Chunking is the process of splitting large documents into smaller, manageable pieces for embedding and retrieval. It's important because embedding models have token limits and smaller chunks provide more focused, relevant context."
    },
    7: {
        "question": "How do you handle hallucinations in RAG systems?",
        "answer": "Hallucinations can be reduced by improving retrieval quality, using better prompts that instruct the model to only use provided context, implementing fact-checking mechanisms, and setting appropriate temperature values."
    },
    8: {
        "question": "What is the difference between dense and sparse retrieval?",
        "answer": "Dense retrieval uses neural network embeddings for semantic similarity matching. Sparse retrieval uses traditional methods like TF-IDF or BM25 with exact token matching. Dense retrieval captures semantic meaning while sparse is better for exact terms."
    },
    9: {
        "question": "What is hybrid search in the context of RAG?",
        "answer": "Hybrid search combines dense and sparse retrieval methods to leverage benefits of both. It merges results from semantic embedding search and keyword-based search to improve overall retrieval accuracy."
    },
    10: {
        "question": "How does context window size affect RAG performance?",
        "answer": "Context window size determines how much retrieved content can be passed to the LLM. Larger windows allow more context but may dilute relevance. Smaller windows are more focused but may miss important information. Balance is key."
    },
    11: {
        "question": "What is reranking in RAG pipelines?",
        "answer": "Reranking is a second-stage retrieval step that uses a more sophisticated model to re-order initially retrieved documents based on relevance. It improves precision by promoting the most relevant documents to the top."
    },
    12: {
        "question": "What are the key metrics for evaluating RAG systems?",
        "answer": "Key metrics include retrieval accuracy (precision, recall, MRR), generation quality (BLEU, ROUGE), faithfulness to retrieved context, answer relevance, and latency. Ground truth comparison and human evaluation are also important."
    },
    13: {
        "question": "How do you optimize vector database performance?",
        "answer": "Optimization strategies include using appropriate index types (HNSW, IVF), tuning parameters like ef_search and nprobe, implementing caching, batching queries, choosing optimal embedding dimensions, and using quantization."
    },
    14: {
        "question": "What is the importance of metadata in RAG systems?",
        "answer": "Metadata enables filtering and faceted search, improves retrieval accuracy by adding context, allows for access control, helps track document sources for citations, and enables time-based or category-based filtering."
    },
    15: {
        "question": "How do you handle document updates in a RAG system?",
        "answer": "Document updates require re-embedding modified content, implementing versioning, maintaining document IDs for updates vs new inserts, using incremental indexing when possible, and ensuring consistency between source and vector store."
    }
}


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
    norm1 = sum(a * a for a in vec1) ** 0.5
    norm2 = sum(b * b for b in vec2) ** 0.5
    
    if norm1 == 0 or norm2 == 0:
        return 0.0
    
    return dot_product / (norm1 * norm2)


async def evaluate_answer(question_num: int, submitted_answer: str) -> Tuple[float, float, str]:
    """
    Evaluate a single answer against expected answer.
    Returns: (similarity_score, points_earned, feedback)
    """
    if question_num not in EXPECTED_ANSWERS:
        return 0.0, 0.0, "Invalid question number"
    
    expected = EXPECTED_ANSWERS[question_num]["answer"]
    
    # Get embeddings
    expected_embedding = await get_embedding(expected)
    submitted_embedding = await get_embedding(submitted_answer)
    
    if not expected_embedding or not submitted_embedding:
        # Fallback to simple text comparison if embeddings fail
        similarity = simple_similarity(expected, submitted_answer)
    else:
        similarity = cosine_similarity(expected_embedding, submitted_embedding)
    
    # Calculate points (max ~0.67 per question, total 10 for 15 questions)
    max_points_per_question = 10.0 / 15.0  # ~0.667
    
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
        if question_num > 15:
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
    return [
        {"number": num, "question": data["question"]}
        for num, data in EXPECTED_ANSWERS.items()
    ]
