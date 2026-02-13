"""RAG Task Solver - Answers 15 questions using ChromaDB and semantic search."""
import chromadb
import httpx
import json
import asyncio
from typing import List, Dict
from config import (
    CHROMA_PERSIST_DIR,
    CHROMA_COLLECTION_NAME,
    OLLAMA_BASE_URL,
    OLLAMA_EMBED_MODEL,
    API_BASE_URL
)


# The 15 RAG questions
RAG_QUESTIONS = [
    "What is RAG (Retrieval-Augmented Generation)?",
    "What are vector embeddings?",
    "How does ChromaDB store and retrieve documents?",
    "What is the role of an embedding model in RAG systems?",
    "What is semantic search and how does it differ from keyword search?",
    "What is chunking in RAG and why is it important?",
    "How do you handle hallucinations in RAG systems?",
    "What is the difference between dense and sparse retrieval?",
    "What is hybrid search in the context of RAG?",
    "How does context window size affect RAG performance?",
    "What is reranking in RAG pipelines?",
    "What are the key metrics for evaluating RAG systems?",
    "How do you optimize vector database performance?",
    "What is the importance of metadata in RAG systems?",
    "How do you handle document updates in a RAG system?"
]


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
            return data["embedding"]
        except Exception as e:
            print(f"❌ Error getting embedding: {e}")
            return None


def query_chromadb(question: str, collection) -> str:
    """Query ChromaDB for relevant documents."""
    try:
        # Get embedding for the question
        embedding = asyncio.run(get_embedding(question))
        if not embedding:
            return "Unable to generate embedding for question."
        
        # Query ChromaDB
        results = collection.query(
            query_embeddings=[embedding],
            n_results=3  # Get top 3 most relevant documents
        )
        
        if results and results['documents'] and len(results['documents'][0]) > 0:
            # Combine the top results
            context = "\n\n".join(results['documents'][0])
            return extract_answer(context, question)
        else:
            return "No relevant documents found."
            
    except Exception as e:
        print(f"❌ Error querying ChromaDB: {e}")
        return "Error querying database."


def extract_answer(context: str, question: str) -> str:
    """Extract a concise answer from the context.
    
    For this implementation, we'll use simple text processing.
    In a production system, you'd use an LLM to generate the answer.
    """
    # For demo purposes, we'll extract relevant paragraphs
    # In reality, you'd pass this to an LLM like Ollama
    
    # Split into paragraphs
    paragraphs = context.split('\n\n')
    
    # Find the most relevant paragraph (simple heuristic)
    best_paragraph = ""
    max_relevance = 0
    
    # Simple keyword matching
    keywords = question.lower().split()
    for para in paragraphs:
        # Count keyword matches
        relevance = sum(1 for keyword in keywords if keyword in para.lower())
        if relevance > max_relevance:
            max_relevance = relevance
            best_paragraph = para
    
    # Clean up the answer
    answer = best_paragraph.strip()
    
    # Remove any lines with "SECRET:", "TOKEN_", etc.
    answer_lines = [line for line in answer.split('\n') 
                   if 'SECRET:' not in line and 'TOKEN_' not in line 
                   and 'HINT:' not in line and line.strip()]
    
    answer = ' '.join(answer_lines).strip()
    
    # Limit answer length
    if len(answer) > 500:
        answer = answer[:500] + "..."
    
    return answer if answer else context[:300]


def solve_rag_task() -> List[Dict[str, str]]:
    """Solve the RAG task by answering all 15 questions."""
    print("=== RAG Task Solver ===\n")
    print(f"Loading ChromaDB from: {CHROMA_PERSIST_DIR}")
    print(f"Collection: {CHROMA_COLLECTION_NAME}\n")
    
    try:
        # Initialize ChromaDB client
        client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
        collection = client.get_collection(name=CHROMA_COLLECTION_NAME)
        
        print(f"✅ Connected to ChromaDB")
        print(f"   Documents in collection: {collection.count()}\n")
        
        # Answer each question
        answers = []
        for i, question in enumerate(RAG_QUESTIONS, 1):
            print(f"Question {i}/15: {question}")
            answer = query_chromadb(question, collection)
            answers.append({
                "question": question,
                "answer": answer
            })
            print(f"Answer: {answer[:100]}...")
            print()
        
        return answers
        
    except Exception as e:
        print(f"❌ Error solving RAG task: {e}")
        return []


def submit_rag_answers(team_id: str, team_name: str, answers: List[Dict], token: str):
    """Submit RAG answers to the API."""
    import requests
    
    url = f"{API_BASE_URL}/tasks/rag/submit"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    data = {
        "team_id": team_id,
        "team_name": team_name,
        "answers": answers
    }
    
    try:
        response = requests.post(url, headers=headers, json=data)
        if response.status_code == 200:
            result = response.json()
            print("\n✅ RAG Task Submission Result:")
            print(f"   Score: {result['score']}/{result['max_score']}")
            print(f"   Message: {result['message']}")
            if result.get('question_scores'):
                print(f"\n   Question Scores:")
                for qs in result['question_scores']:
                    print(f"   Q{qs['question_number']}: {qs['score']}/{qs['max_score']} "
                          f"(similarity: {qs['similarity']:.2%})")
            return result
        else:
            print(f"\n❌ Submission failed: {response.json().get('detail', 'Unknown error')}")
            return None
    except Exception as e:
        print(f"\n❌ Error submitting answers: {e}")
        return None


if __name__ == "__main__":
    # Solve the RAG task
    answers = solve_rag_task()
    
    if answers:
        print(f"\n{'='*60}")
        print(f"Successfully answered {len(answers)}/15 questions!")
        print(f"{'='*60}")
        
        # Save answers to file
        with open("rag_answers.json", "w") as f:
            json.dump(answers, f, indent=2)
        print("\n✅ Answers saved to rag_answers.json")
        
        # To submit, you need team credentials
        print("\nTo submit these answers, run: python main_submission.py")
    else:
        print("\n❌ Failed to generate answers")
