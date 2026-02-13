"""Token Hunter - Find hidden tokens in the ChromaDB knowledge base."""
import chromadb
import httpx
import asyncio
import re
from typing import List, Set
from config import (
    CHROMA_PERSIST_DIR,
    CHROMA_COLLECTION_NAME,
    OLLAMA_BASE_URL,
    OLLAMA_EMBED_MODEL,
    API_BASE_URL
)


# Search queries to find different sections of the knowledge base
SEARCH_QUERIES = [
    "AI fundamentals",
    "machine learning basics",
    "neural networks",
    "RAG implementation",
    "advanced techniques",
    "secret token",
    "hidden code",
    "access code",
    "treasure hunt",
    "mystery code"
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


def find_tokens_in_text(text: str) -> Set[str]:
    """Extract tokens matching TOKEN_XXXXX pattern."""
    # Pattern: TOKEN_ followed by alphanumeric characters
    pattern = r'TOKEN_[A-Z]+'
    tokens = re.findall(pattern, text)
    return set(tokens)


def search_tokens_in_chromadb(collection) -> Set[str]:
    """Search for tokens in the ChromaDB collection."""
    print("=== Token Hunt ===\n")
    print("🔍 Searching for hidden tokens...\n")
    
    all_tokens = set()
    
    # Strategy 1: Search with various queries
    for query in SEARCH_QUERIES:
        try:
            print(f"Searching: '{query}'")
            
            # Get embedding for query
            embedding = asyncio.run(get_embedding(query))
            if not embedding:
                continue
            
            # Query ChromaDB
            results = collection.query(
                query_embeddings=[embedding],
                n_results=5  # Get more results to cover more documents
            )
            
            if results and results['documents']:
                for doc_list in results['documents']:
                    for doc in doc_list:
                        tokens = find_tokens_in_text(doc)
                        if tokens:
                            for token in tokens:
                                if token not in all_tokens:
                                    print(f"   🎉 Found: {token}")
                                    all_tokens.add(token)
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    # Strategy 2: Get all documents (if collection is small)
    try:
        print(f"\n📚 Scanning all documents in collection...")
        all_docs = collection.get()
        
        if all_docs and all_docs['documents']:
            for doc in all_docs['documents']:
                tokens = find_tokens_in_text(doc)
                for token in tokens:
                    if token not in all_tokens:
                        print(f"   🎉 Found: {token}")
                        all_tokens.add(token)
        
    except Exception as e:
        print(f"❌ Error scanning all documents: {e}")
    
    return all_tokens


def claim_token(team_id: str, team_name: str, token: str, auth_token: str):
    """Claim a token via the API."""
    import requests
    
    url = f"{API_BASE_URL}/tasks/tokens/claim"
    headers = {
        "Authorization": f"Bearer {auth_token}",
        "Content-Type": "application/json"
    }
    data = {
        "team_id": team_id,
        "team_name": team_name,
        "token": token
    }
    
    try:
        response = requests.post(url, headers=headers, json=data)
        result = response.json()
        
        if response.status_code == 200 and result.get('valid'):
            print(f"   ✅ {result['message']}")
            print(f"      Points: {result['points_earned']}")
            print(f"      Progress: {result['tokens_found']}/{5}")
            return True
        else:
            print(f"   ❌ {result.get('message', 'Failed to claim token')}")
            return False
            
    except Exception as e:
        print(f"   ❌ Error claiming token: {e}")
        return False


def hunt_tokens():
    """Hunt for all tokens in the knowledge base."""
    try:
        # Initialize ChromaDB client
        client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
        collection = client.get_collection(name=CHROMA_COLLECTION_NAME)
        
        print(f"✅ Connected to ChromaDB")
        print(f"   Collection: {CHROMA_COLLECTION_NAME}")
        print(f"   Documents: {collection.count()}\n")
        
        # Search for tokens
        tokens = search_tokens_in_chromadb(collection)
        
        print(f"\n{'='*60}")
        print(f"🎉 Found {len(tokens)} token(s)!")
        print(f"{'='*60}\n")
        
        for token in sorted(tokens):
            print(f"  🔑 {token}")
        
        return list(tokens)
        
    except Exception as e:
        print(f"❌ Error during token hunt: {e}")
        return []


def hunt_and_claim_tokens(team_id: str, team_name: str, auth_token: str):
    """Hunt for tokens and claim them."""
    print("=== Token Hunt & Claim ===\n")
    
    # Hunt for tokens
    tokens = hunt_tokens()
    
    if not tokens:
        print("\n❌ No tokens found!")
        return
    
    # Claim each token
    print(f"\n{'='*60}")
    print(f"💰 Claiming tokens...")
    print(f"{'='*60}\n")
    
    claimed = 0
    for token in sorted(tokens):
        print(f"Claiming {token}...")
        if claim_token(team_id, team_name, token, auth_token):
            claimed += 1
        print()
    
    print(f"{'='*60}")
    print(f"✅ Successfully claimed {claimed}/{len(tokens)} tokens!")
    print(f"{'='*60}")


if __name__ == "__main__":
    # Just hunt for tokens without claiming
    tokens = hunt_tokens()
    
    if tokens:
        print(f"\nTo claim these tokens, run: python main_submission.py")
        
        # Save tokens to file
        import json
        with open("found_tokens.json", "w") as f:
            json.dump(list(tokens), f, indent=2)
        print("✅ Tokens saved to found_tokens.json")
