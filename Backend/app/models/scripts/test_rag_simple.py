"""
Simple test script for RAG question queries with similarity scores.
Queries 5 sample questions and saves results with similarity scores.
"""
import asyncio
import httpx
import json
from datetime import datetime
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.config import get_settings
import chromadb

settings = get_settings()

# ChromaDB path
DB_PATH = Path(__file__).parent.parent.parent / "data" / "company_policies_db"
COLLECTION_NAME = "company_policies"  # Collection name in ChromaDB

# Test questions (5 sample questions)
TEST_QUESTIONS = [
    {
        "id": 1,
        "question": "What was the exact monthly salary offered to Eleanor Whitmore for the lighthouse keeper position at Cape Meridian?",
        "expected": "forty-two dollars per month"
    },
    {
        "id": 5,
        "question": "What notation did historians discover in 1998 on the margins of Mateo Cardoso's 1505 chart?",
        "expected": "IC fecit (Isabella Cardoso made this)"
    },
    {
        "id": 10,
        "question": "What was the name of the Transylvanian village in the Carpathian Mountains?",
        "expected": "Vălişoara"
    },
    {
        "id": 16,
        "question": "What was the schedule of Swecha's Digital Literacy Summer Camp?",
        "expected": "9 AM to 12 PM computer fundamentals, 2 PM to 5 PM project workshops"
    },
    {
        "id": 20,
        "question": "What was the name of Swecha's collaborative community mapping project?",
        "expected": "Community Digital Mapping Initiative"
    }
]

async def get_embedding(text: str) -> list:
    """Get embedding using Ollama API."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{settings.ollama_base_url}/api/embeddings",
                json={"model": settings.ollama_embed_model, "prompt": text},
            )
            response.raise_for_status()
            return response.json()["embedding"]
        except Exception as e:
            print(f"ERROR getting embedding: {e}")
            return None

def calculate_similarity(distance: float) -> float:
    """Convert L2 distance to similarity score (0-1)."""
    max_distance = 2.0
    return round(max(0.0, 1.0 - (distance / max_distance)), 4)

async def test_rag_queries():
    """Test RAG queries with 5 sample questions."""
    print("\n" + "="*80)
    print("RAG Question Query Test - 5 Sample Questions")
    print("="*80)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Database: {DB_PATH}")
    print(f"Collection: {COLLECTION_NAME}")
    print(f"Embedding Model: {settings.ollama_embed_model}")
    print("="*80 + "\n")
    
    # Check database exists
    if not DB_PATH.exists():
        print(f"ERROR: Database not found at {DB_PATH}")
        print("   Run setup_rag_db.py first to create the database.")
        return
    
    # Initialize ChromaDB
    print("Initializing ChromaDB client...")
    try:
        client = chromadb.PersistentClient(
            path=str(DB_PATH),
            settings=chromadb.Settings(
                anonymized_telemetry=False,
                allow_reset=False
            )
        )
        collection = client.get_collection(name=COLLECTION_NAME)
        doc_count = collection.count()
        print(f"CONNECTED to collection with {doc_count} documents\n")
    except Exception as e:
        print(f"ERROR accessing ChromaDB: {e}")
        return
    
    results = {
        "test_info": {
            "timestamp": datetime.now().isoformat(),
            "database_path": str(DB_PATH),
            "collection": COLLECTION_NAME,
            "document_count": doc_count,
            "embedding_model": settings.ollama_embed_model,
            "questions_tested": len(TEST_QUESTIONS)
        },
        "questions": []
    }
    
    # Test each question
    for idx, test_q in enumerate(TEST_QUESTIONS, 1):
        print(f"\n{'-'*80}")
        print(f"Question {idx}/{len(TEST_QUESTIONS)} (ID: {test_q['id']})")
        print(f"{'-'*80}")
        print(f"Q: {test_q['question']}")
        print(f"Expected: {test_q['expected']}")
        print(f"\nQuerying ChromaDB...")
        
        # Get question embedding
        q_embedding = await get_embedding(test_q['question'])
        
        if not q_embedding:
            print("ERROR: Failed to get question embedding\n")
            results["questions"].append({
                "question_id": test_q['id'],
                "question": test_q['question'],
                "error": "Failed to get embedding"
            })
            continue
        
        # Query ChromaDB
        try:
            query_results = collection.query(
                query_embeddings=[q_embedding],
                n_results=5,
                include=["documents", "metadatas", "distances"]
            )
            
            documents = query_results['documents'][0]
            metadatas = query_results['metadatas'][0]
            distances = query_results['distances'][0]
            
            print(f"FOUND {len(documents)} relevant documents:\n")
            
            retrieved_docs = []
            for i, (doc, metadata, distance) in enumerate(zip(documents, metadatas, distances), 1):
                similarity = calculate_similarity(distance)
                source = metadata.get('source', 'N/A')
                
                print(f"  #{i} - Source: {source}")
                print(f"       Distance: {distance:.6f}")
                print(f"       Similarity: {similarity:.4f} ({similarity*100:.2f}%)")
                print(f"       Content: {doc[:150]}...")
                print()
                
                retrieved_docs.append({
                    "rank": i,
                    "source": source,
                    "distance": float(distance),
                    "similarity_score": similarity,
                    "content": doc
                })
            
            # Store results
            top_score = retrieved_docs[0]["similarity_score"] if retrieved_docs else 0
            avg_score = round(sum(d["similarity_score"] for d in retrieved_docs) / len(retrieved_docs), 4) if retrieved_docs else 0
            
            results["questions"].append({
                "question_id": test_q['id'],
                "question": test_q['question'],
                "expected_answer": test_q['expected'],
                "retrieved_documents": retrieved_docs,
                "top_similarity_score": top_score,
                "average_similarity_score": avg_score
            })
            
        except Exception as e:
            print(f"ERROR querying: {e}\n")
            results["questions"].append({
                "question_id": test_q['id'],
                "question": test_q['question'],
                "error": str(e)
            })
    
    # Save results
    output_file = Path(__file__).parent.parent.parent / "data" / "rag_query_test_results.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    # Print summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    
    valid_qs = [q for q in results["questions"] if "error" not in q]
    print(f"Total Questions: {len(TEST_QUESTIONS)}")
    print(f"Successful: {len(valid_qs)}")
    print(f"Failed: {len(TEST_QUESTIONS) - len(valid_qs)}")
    
    if valid_qs:
        avg_top = sum(q["top_similarity_score"] for q in valid_qs) / len(valid_qs)
        avg_overall = sum(q["average_similarity_score"] for q in valid_qs) / len(valid_qs)
        
        print(f"\nPerformance Metrics:")
        print(f"   Average Top Similarity: {avg_top:.4f} ({avg_top*100:.2f}%)")
        print(f"   Average Overall Similarity: {avg_overall:.4f} ({avg_overall*100:.2f}%)")
        
        print(f"\nQuestion Scores:")
        for q in valid_qs:
            print(f"   Q{q['question_id']}: Top={q['top_similarity_score']:.4f}, Avg={q['average_similarity_score']:.4f}")
    
    print(f"\nResults saved to: {output_file}")
    print("="*80 + "\n")

if __name__ == "__main__":
    print("\nStarting RAG Query Test...\n")
    asyncio.run(test_rag_queries())
