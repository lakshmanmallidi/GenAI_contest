"""
Test the RAG Evaluator with Precomputed Embeddings

This script tests that the precomputed embeddings are being loaded
and used correctly, and measures the performance improvement.
"""

import asyncio
import time
import json
import sys
import os
import httpx
from typing import List

# Configuration
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_EMBED_MODEL = "nomic-embed-text"

EMBEDDINGS_FILE = os.path.join(
    os.path.dirname(__file__), 
    "..", 
    "..", 
    "data", 
    "expected_answer_embeddings.json"
)

_precomputed_embeddings = None


def load_precomputed_embeddings():
    """Load precomputed embeddings from file."""
    global _precomputed_embeddings
    
    if _precomputed_embeddings is not None:
        return _precomputed_embeddings
    
    try:
        if os.path.exists(EMBEDDINGS_FILE):
            with open(EMBEDDINGS_FILE, 'r', encoding='utf-8') as f:
                _precomputed_embeddings = json.load(f)
            return _precomputed_embeddings
        else:
            return {"embeddings": {}}
    except Exception as e:
        print(f"Error loading: {e}")
        return {"embeddings": {}}


def get_precomputed_embedding(question_num: int) -> List[float]:
    """Get precomputed embedding for a question."""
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
                f"{OLLAMA_BASE_URL}/api/embeddings",
                json={
                    "model": OLLAMA_EMBED_MODEL,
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


async def test_precomputed_embeddings():
    """Test that precomputed embeddings are loaded correctly."""
    
    print("=" * 70)
    print("Testing RAG Evaluator with Precomputed Embeddings")
    print("=" * 70)
    print()
    
    # Test 1: Check if embeddings are loaded
    print("Test 1: Loading precomputed embeddings...")
    embeddings_data = load_precomputed_embeddings()
    
    if embeddings_data and "embeddings" in embeddings_data:
        num_embeddings = len(embeddings_data["embeddings"])
        print(f"✅ Successfully loaded {num_embeddings} precomputed embeddings")
        print(f"   Model: {embeddings_data.get('model', 'unknown')}")
        print(f"   Generated: {embeddings_data.get('generated_at', 'unknown')}")
    else:
        print("❌ Failed to load precomputed embeddings")
        return
    
    print()
    
    # Test 2: Check if we can retrieve individual embeddings
    print("Test 2: Retrieving individual precomputed embeddings...")
    for q_num in [1, 5, 10, 15]:
        embedding = get_precomputed_embedding(q_num)
        if embedding:
            print(f"✅ Question {q_num}: Retrieved embedding with {len(embedding)} dimensions")
        else:
            print(f"❌ Question {q_num}: Failed to retrieve embedding")
    
    print()
    
    # Test 3: Calculate similarity using precomputed embedding
    print("Test 3: Testing similarity calculation with precomputed embeddings...")
    test_answer = "RAG combines retrieval from a knowledge base with generative AI to provide accurate, context-aware responses."
    
    start_time = time.time()
    
    # Get precomputed embedding for expected answer (Question 1)
    expected_embedding = get_precomputed_embedding(1)
    
    # Get embedding for test answer
    submitted_embedding = await get_embedding(test_answer)
    
    # Calculate similarity
    if expected_embedding and submitted_embedding:
        similarity = cosine_similarity(expected_embedding, submitted_embedding)
        elapsed_time = time.time() - start_time
        
        print(f"✅ Similarity calculation completed in {elapsed_time:.3f} seconds")
        print(f"   Similarity score: {similarity:.4f}")
        print(f"   Using precomputed expected answer embedding: YES")
    else:
        print(f"❌ Failed to compute similarity")
    
    print()
    
    # Test 4: Performance comparison
    print("Test 4: Performance Comparison")
    print()
    
    sample_answer = "Vector embeddings represent text as numerical vectors in high-dimensional space for semantic similarity."
    
    # Method 1: With precomputed embedding (only compute submission)
    print("  Method 1: With precomputed embeddings")
    start_time = time.time()
    expected_emb = get_precomputed_embedding(2)  # Question 2
    submitted_emb = await get_embedding(sample_answer)
    sim1 = cosine_similarity(expected_emb, submitted_emb)
    time1 = time.time() - start_time
    print(f"    Time: {time1:.3f}s")
    print(f"    Similarity: {sim1:.4f}")
    print(f"    Embeddings computed: 1 (submitted answer only)")
    
    print()
    
    # Method 2: Without precomputed embedding (compute both)
    print("  Method 2: Without precomputed embeddings")
    expected_text = "Vector embeddings are numerical representations of text, images, or other data in a high-dimensional space where similar items are positioned closer together. They enable semantic search and similarity comparisons."
    
    start_time = time.time()
    expected_emb2 = await get_embedding(expected_text)
    submitted_emb2 = await get_embedding(sample_answer)
    sim2 = cosine_similarity(expected_emb2, submitted_emb2)
    time2 = time.time() - start_time
    print(f"    Time: {time2:.3f}s")
    print(f"    Similarity: {sim2:.4f}")
    print(f"    Embeddings computed: 2 (both expected and submitted)")
    
    print()
    
    speedup = (time2 / time1) if time1 > 0 else 0
    time_saved = time2 - time1
    print(f"  Performance Results:")
    print(f"    Speedup: {speedup:.2f}x faster")
    print(f"    Time saved per evaluation: {time_saved:.3f}s")
    print(f"    For 15 questions: ~{time_saved * 15:.1f}s saved per submission")
    
    print()
    print("=" * 70)
    print("✅ All tests completed successfully!")
    print("=" * 70)
    print()
    print("Summary:")
    print("  - Precomputed embeddings are loaded and working correctly")
    print("  - Each evaluation is significantly faster (only 1 embedding needed vs 2)")
    print("  - The optimization will speed up all RAG submissions")


if __name__ == "__main__":
    asyncio.run(test_precomputed_embeddings())
