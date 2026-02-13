"""
ChromaDB Setup Script for Company Policy Documents

This script:
1. Loads company policy documents from text files
2. Chunks them appropriately for RAG
3. Creates embeddings using Ollama (nomic-embed-text)
4. Stores them in ChromaDB
5. Saves the database for distribution to participants

Run: python -m app.scripts.setup_company_policies_db
"""

import os
import sys
import httpx
import chromadb
from chromadb.config import Settings
from typing import List, Dict
import asyncio

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config import get_settings

settings = get_settings()

# ChromaDB storage path
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "company_policies_db")

async def get_embedding(text: str, max_retries: int = 3) -> List[float]:
    """Get embedding for text using Ollama with retry logic."""
    for attempt in range(max_retries):
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    f"{settings.ollama_base_url}/api/embeddings",
                    json={
                        "model": settings.ollama_embed_model,
                        "prompt": text
                    }
                )
                response.raise_for_status()
                data = response.json()
                return data["embedding"]
        except Exception as e:
            if attempt < max_retries - 1:
                print(f"    Retry {attempt + 1}/{max_retries} after error: {str(e)}")
                await asyncio.sleep(2)
            else:
                print(f"    Error getting embedding after {max_retries} attempts: {str(e)}")
                raise


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
    """
    Split text into overlapping chunks.
    
    Args:
        text: The text to chunk
        chunk_size: Target size of each chunk in characters
        overlap: Number of overlapping characters between chunks
    
    Returns:
        List of text chunks
    """
    # Split by paragraphs first
    paragraphs = text.split('\n\n')
    
    chunks = []
    current_chunk = ""
    
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
            
        # If adding this paragraph exceeds chunk size and we have content
        if len(current_chunk) + len(para) > chunk_size and current_chunk:
            chunks.append(current_chunk.strip())
            # Start new chunk with overlap from previous chunk
            if overlap > 0 and len(current_chunk) > overlap:
                current_chunk = current_chunk[-overlap:] + "\n\n" + para
            else:
                current_chunk = para
        else:
            if current_chunk:
                current_chunk += "\n\n" + para
            else:
                current_chunk = para
    
    # Add the last chunk
    if current_chunk:
        chunks.append(current_chunk.strip())
    
    return chunks


def load_policy_documents() -> List[Dict]:
    """Load company policy documents from the data/company_policies folder."""
    policies_dir = os.path.join(
        os.path.dirname(__file__), "..", "..", "data", "company_policies"
    )
    
    if not os.path.exists(policies_dir):
        raise FileNotFoundError(f"Policies directory not found: {policies_dir}")
    
    documents = []
    
    # Get all .txt files in the policies directory
    txt_files = [f for f in os.listdir(policies_dir) if f.endswith('.txt')]
    
    if not txt_files:
        raise FileNotFoundError(f"No .txt files found in {policies_dir}")
    
    print(f"Found {len(txt_files)} policy documents")
    
    for filename in txt_files:
        filepath = os.path.join(policies_dir, filename)
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Extract policy name from filename
        policy_name = filename.replace('.txt', '').replace('_', ' ').title()
        
        # Chunk the document
        chunks = chunk_text(content, chunk_size=1000, overlap=200)
        
        print(f"  - {policy_name}: {len(chunks)} chunks")
        
        # Create document entries for each chunk
        for i, chunk in enumerate(chunks):
            documents.append({
                "id": f"{filename}_chunk_{i+1}",
                "content": chunk,
                "metadata": {
                    "source": filename,
                    "policy_name": policy_name,
                    "chunk_index": i + 1,
                    "total_chunks": len(chunks),
                    "document_type": "company_policy"
                }
            })
    
    return documents


async def setup_chromadb():
    """Set up ChromaDB with company policy documents."""
    print("\n" + "="*70)
    print("TechCorp Company Policies - ChromaDB Setup")
    print("="*70 + "\n")
    
    # Load policy documents
    print("Step 1: Loading policy documents...")
    documents = load_policy_documents()
    print(f"Total chunks to embed: {len(documents)}\n")
    
    # Initialize ChromaDB client
    print("Step 2: Initializing ChromaDB...")
    if os.path.exists(DB_PATH):
        print(f"  Removing existing database at {DB_PATH}")
        import shutil
        shutil.rmtree(DB_PATH)
    
    os.makedirs(DB_PATH, exist_ok=True)
    
    client = chromadb.PersistentClient(
        path=DB_PATH,
        settings=Settings(
            anonymized_telemetry=False,
            allow_reset=True
        )
    )
    
    # Create collection
    collection_name = "company_policies"
    print(f"  Creating collection: {collection_name}")
    
    # Delete collection if it exists
    try:
        client.delete_collection(collection_name)
    except:
        pass
    
    collection = client.create_collection(
        name=collection_name,
        metadata={"description": "TechCorp Company Policy Documents for RAG Task"}
    )
    print(f"  Collection created successfully\n")
    
    # Generate embeddings and add to ChromaDB
    print("Step 3: Generating embeddings and storing in ChromaDB...")
    print("  (This may take a few minutes depending on document size)\n")
    
    batch_size = 10
    for i in range(0, len(documents), batch_size):
        batch = documents[i:i + batch_size]
        batch_num = (i // batch_size) + 1
        total_batches = (len(documents) + batch_size - 1) // batch_size
        
        print(f"  Processing batch {batch_num}/{total_batches}...")
        
        ids = []
        embeddings = []
        texts = []
        metadatas = []
        
        for doc in batch:
            try:
                # Get embedding
                embedding = await get_embedding(doc["content"])
                
                ids.append(doc["id"])
                embeddings.append(embedding)
                texts.append(doc["content"])
                metadatas.append(doc["metadata"])
                
            except Exception as e:
                print(f"    Warning: Failed to embed {doc['id']}: {str(e)}")
                continue
        
        # Add batch to collection
        if ids:
            collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas
            )
            print(f"    Added {len(ids)} documents to collection")
            
        # Small delay between batches
        await asyncio.sleep(1)
    
    print(f"\nStep 4: Verifying database...")
    count = collection.count()
    print(f"  Total documents in collection: {count}")
    
    # Test query
    print(f"\nStep 5: Testing database with sample query...")
    test_query = "What is the remote work policy?"
    test_embedding = await get_embedding(test_query)
    
    results = collection.query(
        query_embeddings=[test_embedding],
        n_results=3
    )
    
    print(f"  Query: '{test_query}'")
    print(f"  Found {len(results['documents'][0])} relevant results")
    
    if results['documents'][0]:
        print(f"  Top result preview: {results['documents'][0][0][:150]}...")
    
    print("\n" + "="*70)
    print("Setup Complete!")
    print("="*70)
    print(f"\nDatabase saved at: {DB_PATH}")
    print(f"Collection name: {collection_name}")
    print(f"Total documents: {count}")
    print("\nThe database is ready for participants to download and use for the RAG task.")
    print("="*70 + "\n")


async def create_database_readme():
    """Create a README file for the database download."""
    readme_path = os.path.join(DB_PATH, "README.txt")
    
    readme_content = """TechCorp Company Policies - ChromaDB Database
=============================================

This database contains embedded company policy documents for the RAG Knowledge Task.

DATABASE INFORMATION:
- Collection Name: company_policies
- Embedding Model: nomic-embed-text (via Ollama)
- Documents: TechCorp company policy documents
- Format: ChromaDB persistent storage

HOW TO USE:

1. Extract this folder to your project directory

2. Connect to the database in Python:
   
   import chromadb
   
   client = chromadb.PersistentClient(path="./company_policies_db")
   collection = client.get_collection("company_policies")

3. Query the database:
   
   # Get embedding for your query
   query_embedding = get_embedding("your question here")
   
   # Search the database
   results = collection.query(
       query_embeddings=[query_embedding],
       n_results=5
   )
   
   # Use results as context for your LLM

4. IMPORTANT: Use the same embedding model (nomic-embed-text) for queries

ANSWERING QUESTIONS:

Use this database to find accurate answers to the 15 RAG questions in Task 1.
The better your retrieval, the better your answers will be!

Tips:
- Use semantic search to find relevant policy sections
- Combine multiple retrieved documents for comprehensive answers
- Use the retrieved context when prompting your LLM
- Experiment with different query formulations

Good luck with the challenge!

For questions, contact: support@techcorp.com
"""
    
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print(f"README created at: {readme_path}")


async def main():
    """Main function to run the setup."""
    try:
        await setup_chromadb()
        await create_database_readme()
        
        print("\n✅ All done! The database is ready for distribution.\n")
        
    except Exception as e:
        print(f"\n❌ Error during setup: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    # Run the async main function
    asyncio.run(main())
