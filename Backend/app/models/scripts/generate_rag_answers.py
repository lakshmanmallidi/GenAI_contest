"""
Generate RAG Answers and Precompute Embeddings

This script:
1. Loads all 20 RAG questions
2. For each question, uses RAG to retrieve relevant context
3. Generates answers using the qwen model with retrieved context
4. Computes embeddings for generated answers using embeddinggemma
5. Saves answers and embeddings for evaluation

Run: python -m app.scripts.generate_rag_answers
"""

import os
import sys
import json
import asyncio
import httpx
from pathlib import Path
from typing import List, Dict, Any
import chromadb
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.config import Settings

# Initialize settings
settings = Settings()

# Paths
QUESTIONS_PATH = Path(__file__).parent.parent.parent / "data" / "rag_questions.json"
OUTPUT_PATH = Path(__file__).parent.parent.parent / "data" / "expected_answer_embeddings.json"
DB_PATH = Path(__file__).parent.parent.parent / "data" / "company_policies_db"

# Configuration
OLLAMA_BASE_URL = settings.ollama_base_url
OLLAMA_EMBED_MODEL = settings.ollama_embed_model
OLLAMA_LLM_MODEL = settings.ollama_llm_model
COLLECTION_NAME = "company_policies"

# RAG settings
TOP_K_RESULTS = 5


async def get_embedding(text: str, max_retries: int = 3) -> List[float]:
    """Get embedding for text using Ollama with retry logic."""
    for attempt in range(max_retries):
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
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
            if attempt < max_retries - 1:
                print(f"      Retry {attempt + 1}/{max_retries} after error: {str(e)}")
                await asyncio.sleep(2)
            else:
                raise Exception(f"Failed to get embedding after {max_retries} attempts: {str(e)}")


async def generate_answer_with_llm(question: str, context: str, max_retries: int = 3) -> str:
    """Generate answer using Ollama LLM with retrieved context."""
    
    # Create prompt with context
    prompt = f"""Based on the following context, answer the question accurately and concisely.

Context:
{context}

Question: {question}

Answer (provide specific details from the context):"""

    for attempt in range(max_retries):
        try:
            async with httpx.AsyncClient(timeout=180.0) as client:
                response = await client.post(
                    f"{OLLAMA_BASE_URL}/api/generate",
                    json={
                        "model": OLLAMA_LLM_MODEL,
                        "prompt": prompt,
                        "stream": False,
                        "options": {
                            "temperature": 0.1,  # Low temperature for factual answers
                            "top_p": 0.9,
                            "num_predict": 256  # Limit response length
                        }
                    }
                )
                response.raise_for_status()
                data = response.json()
                answer = data.get("response", "").strip()
                return answer
        except Exception as e:
            if attempt < max_retries - 1:
                print(f"      Retry {attempt + 1}/{max_retries} after error: {str(e)}")
                await asyncio.sleep(2)
            else:
                raise Exception(f"Failed to generate answer after {max_retries} attempts: {str(e)}")


def retrieve_context(collection, question: str, top_k: int = TOP_K_RESULTS) -> str:
    """Retrieve relevant context from ChromaDB for the question."""
    try:
        # Get embedding for the question (sync call to Ollama)
        import requests
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/embeddings",
            json={
                "model": OLLAMA_EMBED_MODEL,
                "prompt": question
            },
            timeout=60
        )
        response.raise_for_status()
        question_embedding = response.json()["embedding"]
        
        # Query ChromaDB
        results = collection.query(
            query_embeddings=[question_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"]
        )
        
        # Combine retrieved documents into context
        if results and results["documents"] and results["documents"][0]:
            documents = results["documents"][0]
            context_parts = []
            for i, doc in enumerate(documents):
                context_parts.append(f"[Context {i+1}]\n{doc}\n")
            
            context = "\n".join(context_parts)
            return context
        else:
            return "No relevant context found."
            
    except Exception as e:
        print(f"      Error retrieving context: {e}")
        return "Error retrieving context."


async def generate_rag_answers():
    """Generate RAG answers and compute embeddings for all questions."""
    
    print("=" * 70)
    print("Generating RAG Answers and Precomputing Embeddings")
    print("=" * 70)
    print()
    
    # Load questions
    print("Step 1: Loading questions...")
    try:
        with open(QUESTIONS_PATH, 'r', encoding='utf-8') as f:
            questions_data = json.load(f)
        questions = questions_data["questions"]
        print(f"  [OK] Loaded {len(questions)} questions")
    except Exception as e:
        print(f"  [ERROR] Failed to load questions: {e}")
        sys.exit(1)
    
    print()
    
    # Initialize ChromaDB
    print("Step 2: Initializing ChromaDB...")
    try:
        chroma_client = chromadb.PersistentClient(path=str(DB_PATH))
        collection = chroma_client.get_collection(name=COLLECTION_NAME)
        doc_count = collection.count()
        print(f"  [OK] Connected to ChromaDB")
        print(f"     Collection: {COLLECTION_NAME}")
        print(f"     Documents: {doc_count}")
    except Exception as e:
        print(f"  [ERROR] Failed to initialize ChromaDB: {e}")
        sys.exit(1)
    
    print()
    
    # Verify Ollama is accessible
    print("Step 3: Verifying Ollama connection...")
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            response.raise_for_status()
        print(f"  [OK] Ollama is accessible")
        print(f"     Embedding model: {OLLAMA_EMBED_MODEL}")
        print(f"     LLM model: {OLLAMA_LLM_MODEL}")
    except Exception as e:
        print(f"  [ERROR] Cannot connect to Ollama: {e}")
        sys.exit(1)
    
    print()
    print("=" * 70)
    print(f"Step 4: Processing {len(questions)} questions with RAG + LLM...")
    print("=" * 70)
    print()
    
    results = {
        "model_embedding": OLLAMA_EMBED_MODEL,
        "model_llm": OLLAMA_LLM_MODEL,
        "generated_at": None,
        "embeddings": {}
    }
    
    total = len(questions)
    for idx, q_data in enumerate(questions, 1):
        question_num = q_data["number"]
        question = q_data["question"]
        
        print(f"  [{idx}/{total}] Question {question_num}:")
        print(f"    Question: {question[:80]}...")
        
        try:
            # Step 1: Retrieve context using RAG
            print(f"    [SEARCH] Retrieving context from RAG...")
            context = retrieve_context(collection, question, top_k=TOP_K_RESULTS)
            context_preview = context[:150].replace('\n', ' ')
            print(f"       Context: {context_preview}...")
            
            # Step 2: Generate answer using LLM
            print(f"    [LLM] Generating answer with {OLLAMA_LLM_MODEL}...")
            answer = await generate_answer_with_llm(question, context)
            print(f"       Answer: {answer[:100]}...")
            
            # Step 3: Compute embedding for the answer
            print(f"    [EMBED] Computing embedding with {OLLAMA_EMBED_MODEL}...")
            embedding = await get_embedding(answer)
            
            # Store results
            results["embeddings"][str(question_num)] = {
                "question": question,
                "answer": answer,
                "embedding": embedding,
                "embedding_dimension": len(embedding),
                "context_used": context[:500]  # Store partial context for reference
            }
            
            print(f"    [OK] Complete (embedding dim: {len(embedding)})")
            
        except Exception as e:
            print(f"    [ERROR] Failed: {e}")
            # Store error information
            results["embeddings"][str(question_num)] = {
                "question": question,
                "answer": f"ERROR: {str(e)}",
                "embedding": None,
                "error": str(e)
            }
        
        print()
    
    print("=" * 70)
    print("Step 5: Saving results to file...")
    print("=" * 70)
    print()
    
    # Add timestamp
    results["generated_at"] = datetime.now().isoformat()
    
    # Ensure data directory exists
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    # Save to JSON file
    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    file_size_mb = OUTPUT_PATH.stat().st_size / (1024 * 1024)
    successful = sum(1 for v in results["embeddings"].values() if v.get("embedding") is not None)
    
    print(f"  [OK] Results saved to: {OUTPUT_PATH}")
    print(f"     File size: {file_size_mb:.2f} MB")
    print(f"     Total questions: {len(results['embeddings'])}")
    print(f"     Successful: {successful}")
    print(f"     Failed: {len(results['embeddings']) - successful}")
    print()
    
    print("=" * 70)
    print("Step 6: Verifying saved data...")
    print("=" * 70)
    print()
    
    # Verify by loading the file
    try:
        with open(OUTPUT_PATH, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        
        print(f"  [OK] Successfully loaded and verified")
        print(f"     Embedding model: {loaded_data['model_embedding']}")
        print(f"     LLM model: {loaded_data['model_llm']}")
        print(f"     Generated at: {loaded_data['generated_at']}")
        
        # Show sample answer
        sample_key = "1"
        if sample_key in loaded_data['embeddings']:
            sample = loaded_data['embeddings'][sample_key]
            print(f"\n  Sample (Question 1):")
            print(f"    Q: {sample['question'][:60]}...")
            print(f"    A: {sample['answer'][:80]}...")
            if sample.get('embedding'):
                print(f"    Embedding dim: {sample['embedding_dimension']}")
        
    except Exception as e:
        print(f"  [ERROR] Failed to verify saved data: {e}")
        sys.exit(1)
    
    print()
    print("=" * 70)
    print("[SUCCESS] Generation Complete!")
    print("=" * 70)
    print()
    print("The RAG-generated answers and embeddings are ready for evaluation.")
    print()


if __name__ == "__main__":
    asyncio.run(generate_rag_answers())
