"""
RAG Task Solution - Automated Question Answering
This script:
1. Downloads and connects to the ChromaDB database
2. Fetches the 15 RAG questions
3. Uses RAG to find answers from company policies
4. Submits all answers to the API
"""

import requests
import chromadb
import httpx
import asyncio
from typing import List, Dict
import json

# Configuration
API_BASE_URL = "http://localhost:5000/api"
OLLAMA_BASE_URL = "http://ragmaster.swechaap.org:11434"
OLLAMA_EMBED_MODEL = "nomic-embed-text"
OLLAMA_LLM_MODEL = "qwen2:0.5b"  # or any other model you have

# Team credentials
TEAM_ID = "67534e74-9d9d-4768-bc3f-f1ed06dad88a"
TEAM_NAME = "rahul"
# Get your token from the Dashboard or RAG Task page - click "Copy" button next to Auth Token
AUTH_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI2NzUzNGU3NC05ZDlkLTQ3NjgtYmMzZi1mMWVkMDZkYWQ4OGEiLCJ0ZWFtX25hbWUiOiJyYWh1bCIsImV4cCI6MTc3MTEwNzgwMiwidHlwZSI6InRlYW0ifQ.y_yntCCgbYemABM9xgKITfL43O0b7JDUNFTbFsS4t8g"  # Replace with your actual token

# ChromaDB database path (after extracting the ZIP)
DB_PATH = "E:\\GenAI_Workshop_Contest\\Backend\\data\\company_policies_db"  # Update this path if you extracted elsewhere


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


async def generate_answer_with_llm(question: str, context: str) -> str:
    """Generate answer using LLM with retrieved context."""
    prompt = f"""Based on the following company policy documents, answer the question accurately and concisely.

Context from company policies:
{context}

Question: {question}

Answer: Provide a clear, accurate answer based ONLY on the information in the context above. Be specific and comprehensive."""

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json={
                "model": OLLAMA_LLM_MODEL,
                "prompt": prompt,
                "stream": False
            }
        )
        response.raise_for_status()
        data = response.json()
        return data["response"].strip()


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
    """Use RAG to answer a question."""
    try:
        # Get embedding for the question
        question_embedding = await get_embedding(question)
        
        # Search the database for relevant documents
        results = collection.query(
            query_embeddings=[question_embedding],
            n_results=5  # Retrieve top 5 most relevant chunks
        )
        
        # Combine retrieved documents into context
        if results and results['documents'] and results['documents'][0]:
            context_chunks = results['documents'][0]
            context = "\n\n".join(context_chunks)
            
            # Generate answer using LLM with retrieved context
            answer = await generate_answer_with_llm(question, context)
            return answer
        else:
            return "No relevant information found in the knowledge base."
            
    except Exception as e:
        print(f"   ⚠️  Error processing question: {e}")
        return f"Error: {str(e)}"


async def solve_all_questions(questions: List[Dict], collection) -> List[Dict]:
    """Process all questions and generate answers."""
    print("🤖 Generating answers using RAG...\n")
    answers = []
    
    for i, q in enumerate(questions, 1):
        question_text = q.get("question") if isinstance(q, dict) else q
        print(f"[{i}/15] Processing: {question_text[:60]}...")
        
        answer = await get_rag_answer(question_text, collection)
        answers.append({
            "question": question_text,
            "answer": answer
        })
        
        print(f"       ✓ Answer generated ({len(answer)} chars)\n")
        
        # Small delay to avoid overwhelming the API
        await asyncio.sleep(0.5)
    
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
    """Print the submission results in a nice format."""
    print("=" * 70)
    print("🎯 SUBMISSION RESULTS")
    print("=" * 70)
    
    print(f"\n📊 Overall Score: {result.get('total_score', 0):.2f} / 10.00 points")
    print(f"✨ Average Similarity: {result.get('average_similarity', 0):.2%}")
    print(f"📝 Total Questions: {result.get('total_questions', 0)}")
    
    if result.get('is_completed'):
        print("\n🎉 TASK COMPLETED! Perfect score achieved!")
    else:
        print("\n💡 You can retry to improve your score!")
    
    print("\n📋 Individual Question Scores:")
    print("-" * 70)
    
    scores = result.get('question_scores', [])
    for score in scores:
        q_num = score.get('question_number', 0)
        similarity = score.get('similarity', 0)
        points = score.get('points_earned', 0)
        max_points = score.get('max_points', 0)
        
        # Status indicator
        if similarity >= 0.9:
            status = "✅ Excellent"
        elif similarity >= 0.7:
            status = "⚠️  Good"
        else:
            status = "❌ Needs improvement"
        
        print(f"Q{q_num:2d}: {similarity:.1%} similarity | {points:.2f}/{max_points:.2f} pts | {status}")
    
    print("=" * 70)
    print()


async def main():
    """Main execution flow."""
    print("\n" + "=" * 70)
    print("🚀 RAG TASK AUTOMATED SOLVER")
    print("=" * 70)
    print()
    
    try:
        # Step 1: Fetch questions
        questions = get_questions()
        
        # Step 2: Connect to database
        collection = connect_to_database()
        
        # Step 3: Generate answers using RAG
        answers = await solve_all_questions(questions, collection)
        
        # Step 4: Submit to API
        result = submit_answers(answers)
        
        # Step 5: Display results
        print_results(result)
        
        # Optional: Save results to file
        with open('rag_submission_result.json', 'w') as f:
            json.dump(result, f, indent=2)
        print("💾 Results saved to: rag_submission_result.json\n")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("\n⚙️  Configuration:")
    print(f"   Team ID: {TEAM_ID}")
    print(f"   Team Name: {TEAM_NAME}")
    print(f"   Database Path: {DB_PATH}")
    print(f"   Embedding Model: {OLLAMA_EMBED_MODEL}")
    print(f"   LLM Model: {OLLAMA_LLM_MODEL}")
    print()
    
    # Check if token is set
    if AUTH_TOKEN == "YOUR_TOKEN_HERE":
        print("⚠️  WARNING: Please set your AUTH_TOKEN in the script!")
        print("   EASY WAY: Go to Dashboard or RAG Task page → Copy the Auth Token")
        print("   Or from browser Console: localStorage.getItem('token')")
        print()
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            exit()
    
    # Run the async main function
    asyncio.run(main())
