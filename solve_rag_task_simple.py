"""
RAG Task Solution - Simple Version (No LLM Required)
This version just retrieves relevant context and submits it as-is.
Works without needing a local LLM.
"""

import requests
import chromadb
import httpx
import asyncio
from typing import List, Dict
import json

# Configuration
API_BASE_URL = "http://localhost:5000/api"
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_EMBED_MODEL = "nomic-embed-text"

# Team credentials
TEAM_ID = "67534e74-9d9d-4768-bc3f-f1ed06dad88a"
TEAM_NAME = "rahul"
# Get your token from the Dashboard or RAG Task page - click "Copy" button next to Auth Token
AUTH_TOKEN = "YOUR_TOKEN_HERE"  # Replace with your actual token

# ChromaDB database path
DB_PATH = "./company_policies_db"


async def get_embedding(text: str) -> List[float]:
    """Get embedding for text using Ollama."""
    async with httpx.AsyncClient(timeout=60.0) as client:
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


def get_questions() -> List[Dict]:
    """Fetch the 15 RAG questions from the API."""
    print("📥 Fetching questions from API...")
    response = requests.get(f"{API_BASE_URL}/tasks/rag/questions")
    response.raise_for_status()
    data = response.json()
    questions = data.get("questions", [])
    print(f"✅ Retrieved {len(questions)} questions\n")
    return questions


def connect_to_database():
    """Connect to the ChromaDB database."""
    print("🔌 Connecting to ChromaDB database...")
    try:
        client = chromadb.PersistentClient(path=DB_PATH)
        collection = client.get_collection("company_policies")
        doc_count = collection.count()
        print(f"✅ Connected! Database contains {doc_count} document chunks\n")
        return collection
    except Exception as e:
        print(f"❌ Error connecting to database: {e}")
        print(f"   Make sure you've downloaded and extracted the database to: {DB_PATH}")
        raise


async def get_rag_answer(question: str, collection) -> str:
    """Use RAG to answer a question - simple retrieval only."""
    try:
        # Get embedding for the question
        question_embedding = await get_embedding(question)
        
        # Search the database for relevant documents
        results = collection.query(
            query_embeddings=[question_embedding],
            n_results=5  # Retrieve top 5 most relevant chunks
        )
        
        # Combine retrieved documents into an answer
        if results and results['documents'] and results['documents'][0]:
            context_chunks = results['documents'][0]
            
            # Combine and clean up the chunks
            answer = "\n\n".join(context_chunks[:3])  # Use top 3 chunks
            
            # Truncate if too long (keep it reasonable)
            if len(answer) > 1000:
                answer = answer[:1000] + "..."
            
            return answer
        else:
            return "No relevant information found in the knowledge base."
            
    except Exception as e:
        print(f"   ⚠️  Error processing question: {e}")
        return f"Error: {str(e)}"


async def solve_all_questions(questions: List[Dict], collection) -> List[Dict]:
    """Process all questions and generate answers."""
    print("🔍 Retrieving answers from knowledge base...\n")
    answers = []
    
    for i, q in enumerate(questions, 1):
        question_text = q.get("question") if isinstance(q, dict) else q
        print(f"[{i}/15] Processing: {question_text[:60]}...")
        
        answer = await get_rag_answer(question_text, collection)
        answers.append({
            "question": question_text,
            "answer": answer
        })
        
        print(f"       ✓ Answer retrieved ({len(answer)} chars)\n")
        
        # Small delay
        await asyncio.sleep(0.3)
    
    return answers


def submit_answers(answers: List[Dict]) -> Dict:
    """Submit all answers to the API."""
    print("📤 Submitting answers to API...")
    
    url = f"{API_BASE_URL}/tasks/rag/submit"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {AUTH_TOKEN}"
    }
    
    data = {
        "team_id": TEAM_ID,
        "team_name": TEAM_NAME,
        "answers": answers
    }
    
    try:
        response = requests.post(url, json=data, headers=headers)
        response.raise_for_status()
        result = response.json()
        print("✅ Submission successful!\n")
        return result
    except requests.exceptions.HTTPError as e:
        print(f"❌ Submission failed: {e}")
        print(f"   Response: {e.response.text}")
        raise


def print_results(result: Dict):
    """Print the submission results."""
    print("=" * 70)
    print("🎯 SUBMISSION RESULTS")
    print("=" * 70)
    
    print(f"\n📊 Overall Score: {result.get('total_score', 0):.2f} / 10.00 points")
    print(f"✨ Average Similarity: {result.get('average_similarity', 0):.2%}")
    
    if result.get('is_completed'):
        print("\n🎉 TASK COMPLETED!")
    else:
        print("\n💡 Try the full version with LLM for better scores!")
    
    print("\n📋 Question Scores:")
    print("-" * 70)
    
    scores = result.get('question_scores', [])
    for score in scores:
        q_num = score.get('question_number', 0)
        similarity = score.get('similarity', 0)
        points = score.get('points_earned', 0)
        
        status = "✅" if similarity >= 0.9 else "⚠️" if similarity >= 0.7 else "❌"
        print(f"Q{q_num:2d}: {similarity:.1%} | {points:.2f} pts | {status}")
    
    print("=" * 70)


async def main():
    """Main execution flow."""
    print("\n" + "=" * 70)
    print("🚀 RAG TASK SOLVER - SIMPLE VERSION (NO LLM)")
    print("=" * 70)
    print()
    
    try:
        # Step 1: Fetch questions
        questions = get_questions()
        
        # Step 2: Connect to database
        collection = connect_to_database()
        
        # Step 3: Retrieve answers (no LLM)
        answers = await solve_all_questions(questions, collection)
        
        # Step 4: Submit to API
        result = submit_answers(answers)
        
        # Step 5: Display results
        print_results(result)
        
        # Save results
        with open('rag_submission_simple.json', 'w') as f:
            json.dump(result, f, indent=2)
        print("\n💾 Results saved to: rag_submission_simple.json\n")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("\n⚙️  Configuration:")
    print(f"   Team ID: {TEAM_ID}")
    print(f"   Team Name: {TEAM_NAME}")
    print(f"   Database Path: {DB_PATH}")
    print(f"   Using: Simple retrieval (no LLM processing)")
    print()
    
    if AUTH_TOKEN == "YOUR_TOKEN_HERE":
        print("⚠️  WARNING: Please set your AUTH_TOKEN!")
        print("   Get it from browser: localStorage.getItem('token')")
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            exit()
    
    asyncio.run(main())
