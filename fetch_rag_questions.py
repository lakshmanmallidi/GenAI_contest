"""
Quick script to fetch and display the RAG questions
"""
import requests
import json

API_BASE_URL = "http://localhost:5000/api"

def fetch_questions():
    """Fetch the 15 RAG questions from the API."""
    print("\n📥 Fetching RAG questions...\n")
    
    try:
        response = requests.get(f"{API_BASE_URL}/tasks/rag/questions")
        response.raise_for_status()
        data = response.json()
        
        print("=" * 70)
        print(f"Task: {data.get('task_name', 'RAG Task')}")
        print(f"Description: {data.get('description', '')}")
        print(f"Max Points: {data.get('max_points', 10)}")
        print("=" * 70)
        print()
        
        questions = data.get("questions", [])
        print(f"Total Questions: {len(questions)}\n")
        
        for i, q in enumerate(questions, 1):
            question_text = q.get("question") if isinstance(q, dict) else q
            question_num = q.get("number", i) if isinstance(q, dict) else i
            print(f"Q{question_num:2d}. {question_text}")
        
        print()
        
        # Save to file
        with open('rag_questions.json', 'w') as f:
            json.dump(questions, f, indent=2)
        print("💾 Questions saved to: rag_questions.json\n")
        
        return questions
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error fetching questions: {e}")
        return []


if __name__ == "__main__":
    fetch_questions()
