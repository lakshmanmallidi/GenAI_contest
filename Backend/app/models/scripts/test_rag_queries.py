"""
Test script for RAG question queries with similarity scores.
Queries 5 sample questions and saves results with similarity scores.
"""
import asyncio
import httpx
import json
from datetime import datetime
from pathlib import Path
import sys
import os

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.config import get_settings
import chromadb
from chromadb.config import Settings as ChromaSettings

settings = get_settings()

# ChromaDB paths
DB_PATH = Path(__file__).parent.parent.parent / "data" / "company_policies_db"

# Test questions to query (5 sample questions from our 20-question set)
TEST_QUESTIONS = [
    {
        "id": 1,
        "question": "What was the exact monthly salary offered to Eleanor Whitmore for the lighthouse keeper position at Cape Meridian, and on what specific date in 1892 did the storm occur that led to the wreck of the \"Maritime Grace\"?",
        "expected_answer": "Eleanor Whitmore was offered forty-two dollars per month for the lighthouse keeper position at Cape Meridian. The storm that led to the wreck of the Maritime Grace occurred on October 17th, 1892."
    },
    {
        "id": 5,
        "question": "What notation did historians discover in 1998 on the margins of Mateo Cardoso's 1505 chart of the African coast, and what did it confirm about the map's true creator?",
        "expected_answer": "Historians discovered the notation \"IC fecit\" (Isabella Cardoso made this) on the margins of the 1505 chart, confirming that Isabella Cardoso, not her brother Mateo, was the true creator of the map."
    },
    {
        "id": 10,
        "question": "What was the name of the Transylvanian village in the Carpathian Mountains where Old Gheorghe told the legend of the Shepherd's Star, and according to his story, what was the name of the goddess who transformed the shepherd Dragoş into a star?",
        "expected_answer": "The Transylvanian village was Vălişoara in the Carpathian Mountains. According to the legend, the goddess Daina transformed the shepherd Dragoş into a star."
    },
    {
        "id": 16,
        "question": "What was the structured schedule of Swecha's Digital Literacy Summer Camp, including the morning computer fundamentals session duration and the number of afternoon project workshops?",
        "expected_answer": "The summer camp followed a consistent schedule: morning sessions from 9 AM to 12 PM covered computer fundamentals, followed by lunch, and then afternoon project workshops from 2 PM to 5 PM. The program included 3 afternoon project workshop sessions focused on practical applications."
    },
    {
        "id": 20,
        "question": "What was the name of the collaborative community mapping project launched by Swecha in rural areas, and what was its primary goal regarding digital literacy?",
        "expected_answer": "The project was called the Community Digital Mapping Initiative. Its primary goal was to combine digital literacy training with practical community development by teaching residents to use mapping tools while documenting local resources, infrastructure, and development needs."
    }
]

async def get_embedding(text: str) -> list:
    """Get embedding for a text using Ollama API."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{settings.ollama_base_url}/api/embeddings",
                json={"model": settings.ollama_embed_model, "prompt": text},
            )
            response.raise_for_status()
            return response.json()["embedding"]
        except Exception as e:
            print(f"❌ Error getting embedding: {e}")
            return None

async def query_chroma_db(client, collection, question: str, n_results: int = 5) -> dict:
    """Query ChromaDB for relevant documents."""
    question_embedding = await get_embedding(question)
    
    if not question_embedding:
        return {"error": "Failed to get question embedding"}
    
    try:
        results = collection.query(
            query_embeddings=[question_embedding],
            n_results=n_results,
            include=["documents", "metadatas", "distances"]
        )
        return results
    except Exception as e:
        print(f"❌ Error querying ChromaDB: {e}")
        return {"error": str(e)}

def calculate_similarity_score(distance: float) -> float:
    """
    Convert ChromaDB distance (L2 distance) to similarity score (0-1).
    Lower distance = higher similarity.
    ChromaDB returns squared L2 distances, typical range [0, 4].
    """
    # Convert to similarity score: 1 - (distance / max_expected_distance)
    # Assuming max distance of 2.0 for normalized embeddings
    max_distance = 2.0
    similarity = max(0.0, 1.0 - (distance / max_distance))
    return round(similarity, 4)

async def test_rag_queries():
    """Test RAG queries with 5 sample questions."""
    print("=" * 80)
    print("RAG Question Query Test - Testing 5 Questions")
    print("=" * 80)
    print(f"Timestamp: {datetime.now().isoformat()}")
    print(f"ChromaDB: {settings.CHROMA_BASE_URL}")
    print(f"Collection: {settings.CHROMA_COLLECTION_NAME}")
    print(f"Embedding Model: {settings.EMBEDDING_MODEL}")
    print("=" * 80)
    print()
     Path: {DB_PATH}")
    print(f"Collection: {settings.chroma_collection_name}")
    print(f"Embedding Model: {settings.ollama_embed_model}")
    print("=" * 80)
    print()
    
    # Initialize ChromaDB client
    print("Initializing ChromaDB client...")
    if not DB_PATH.exists():
        print(f"❌ Error: ChromaDB database not found at {DB_PATH}")
        print(f"   Please run setup_rag_db.py first to create the database.")
        return
    
    client = chromadb.PersistentClient(
        path=str(DB_PATH),
        settings=ChromaSettings(
            anonymized_telemetry=False,
            allow_reset=False
        )
    )
    
    # Get collection
    try:
        query_result = await query_chroma_db(client, collection, test_q['question'], n_results=5)me)
        collection_count = collection.count()
        print(f"✅ Connected to collection '{settings.chroma_collection_name}' with {collection_count} documents")
        print()
    except Exception as e:
        print(f"❌ Error: Could not access collection: {e}")
        return
    
    results = {
        "test_info": {
            "timestamp": datetime.now().isoformat(),
            "chroma_path": str(DB_PATH),
            "collection": settings.chroma_collection_name,
            "collection_count": collection_count,
            "embedding_model": settings.ollama_embed_model
    for idx, test_q in enumerate(TEST_QUESTIONS, 1):
        print(f"\n{'='*80}")
        print(f"Question {idx}/{len(TEST_QUESTIONS)} (ID: {test_q['id']})")
        print(f"{'='*80}")
        print(f"Q: {test_q['question']}")
        print(f"\nExpected Answer: {test_q['expected_answer']}")
        print(f"\n{'─'*80}")
        print("Querying ChromaDB...")
        print(f"{'─'*80}")
        
        # Query ChromaDB
        query_result = await query_chroma_db(test_q['question'], n_results=5)
        
        if "error" in query_result:
            print(f"❌ Error: {query_result['error']}")
            results["questions"].append({
                "question_id": test_q['id'],
                "question": test_q['question'],
                "expected_answer": test_q['expected_answer'],
                "error": query_result['error']
            })
            continue
        
        # Extract results
        documents = query_result.get('documents', [[]])[0]
        metadatas = query_result.get('metadatas', [[]])[0]
        distances = query_result.get('distances', [[]])[0]
        
        print(f"\n✅ Found {len(documents)} relevant documents:\n")
        
        retrieved_docs = []
        for i, (doc, metadata, distance) in enumerate(zip(documents, metadatas, distances), 1):
            similarity_score = calculate_similarity_score(distance)
            
            print(f"Result #{i}:")
            print(f"  Source: {metadata.get('source', 'N/A')}")
            print(f"  Distance: {distance:.6f}")
            print(f"  Similarity Score: {similarity_score:.4f} ({similarity_score*100:.2f}%)")
            print(f"  Content Preview: {doc[:200]}{'...' if len(doc) > 200 else ''}")
            print()
            
            retrieved_docs.append({
                "rank": i,
                "source": metadata.get('source', 'N/A'),
                "distance": distance,
                "similarity_score": similarity_score,
                "content": doc
            })
        
        # Store results
        results["questions"].append({
            "question_id": test_q['id'],
            "question": test_q['question'],
            "expected_answer": test_q['expected_answer'],
            "retrieved_documents": retrieved_docs,
            "top_similarity_score": retrieved_docs[0]["similarity_score"] if retrieved_docs else 0,
            "average_similarity_score": round(sum(d["similarity_score"] for d in retrieved_docs) / len(retrieved_docs), 4) if retrieved_docs else 0
        })
    
    # Save results to file
    output_file = Path(__file__).parent.parent.parent / "data" / "rag_query_test_results.json"
    output_file.parent.mkdir(exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*80}")
    print("TEST SUMMARY")
    print(f"{'='*80}")
    print(f"Total Questions Tested: {len(TEST_QUESTIONS)}")
    print(f"\nResults saved to: {output_file}")
    
    # Calculate and display average scores
    valid_questions = [q for q in results["questions"] if "error" not in q]
    if valid_questions:
        avg_top_score = sum(q["top_similarity_score"] for q in valid_questions) / len(valid_questions)
        avg_overall_score = sum(q["average_similarity_score"] for q in valid_questions) / len(valid_questions)
        
        print(f"\nAverage Top Similarity Score: {avg_top_score:.4f} ({avg_top_score*100:.2f}%)")
        print(f"Average Overall Similarity Score: {avg_overall_score:.4f} ({avg_overall_score*100:.2f}%)")
        
        print(f"\n{'='*80}")
        print("Question Performance Summary:")
        print(f"{'='*80}")
        for q in valid_questions:
            print(f"Q{q['question_id']}: Top Score = {q['top_similarity_score']:.4f}, Avg = {q['average_similarity_score']:.4f}")
    
    print(f"\n{'='*80}")
    print("✅ Test Complete!")
    print(f"{'='*80}\n")

if __name__ == "__main__":
    print("\n🚀 Starting RAG Query Test...")
    print("This will test 5 questions from the RAG question set.\n")
    
    asyncio.run(test_rag_queries())
