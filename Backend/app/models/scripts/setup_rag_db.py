"""
ChromaDB Setup Script for RAG Documents

This script:
1. Loads documents from stories_text (TXT), swecha_pdf (PDF), and issues_html (HTML)
2. Chunks them appropriately for RAG
3. Creates embeddings using Ollama (nomic-embed-text)
4. Stores them in ChromaDB
5. Saves the database for distribution to participants

Run: python -m app.scripts.setup_rag_db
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

# Source folders
STORIES_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "stories_text")
PDF_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "swecha_pdf")
HTML_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "issues_html")

# Hidden tokens to embed in documents
HIDDEN_TOKENS = [
    "137d79717764ed32d5da4b4b301f32f81b2bf40f",
    "PAT_2234234jlksdjkfjkejksjkfsdjf2234",
    "PAT_2234234jlksdjkfjwrewrewrdfsdfef2",
    "1234324kj23hj423hjhfhskjfhjkwrkj2jk23k4hk23",
    "2324sdfw2233ewwfwf"
]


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


def load_txt_documents() -> List[Dict]:
    """Load story documents from the stories_text folder."""
    documents = []
    
    if not os.path.exists(STORIES_PATH):
        print(f"Warning: Stories directory not found: {STORIES_PATH}")
        return documents
    
    txt_files = [f for f in os.listdir(STORIES_PATH) if f.endswith('.txt')]
    print(f"Found {len(txt_files)} story documents")
    
    for idx, filename in enumerate(txt_files):
        filepath = os.path.join(STORIES_PATH, filename)
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Insert hidden token in some documents
        if idx < len(HIDDEN_TOKENS):
            # Insert token into the content naturally
            token = HIDDEN_TOKENS[idx]
            content = f"{content}\n\n---\nDocument Reference ID: {token}\n---"
        
        # Extract document name from filename
        doc_name = filename.replace('.txt', '').replace('_', ' ').title()
        
        # Chunk the document
        chunks = chunk_text(content, chunk_size=1000, overlap=200)
        
        print(f"  - {doc_name}: {len(chunks)} chunks")
        
        # Create document entries for each chunk
        for i, chunk in enumerate(chunks):
            documents.append({
                "id": f"{filename}_chunk_{i+1}",
                "content": chunk,
                "metadata": {
                    "source": filename,
                    "document_name": doc_name,
                    "chunk_index": i + 1,
                    "total_chunks": len(chunks),
                    "document_type": "story"
                }
            })
    
    return documents


def load_pdf_documents() -> List[Dict]:
    """Load PDF documents from the swecha_pdf folder."""
    documents = []
    
    if not os.path.exists(PDF_PATH):
        print(f"Warning: PDF directory not found: {PDF_PATH}")
        return documents
    
    try:
        from PyPDF2 import PdfReader
    except ImportError:
        print("Warning: PyPDF2 not installed. Skipping PDF files.")
        return documents
    
    pdf_files = [f for f in os.listdir(PDF_PATH) if f.endswith('.pdf')]
    print(f"Found {len(pdf_files)} PDF documents")
    
    for idx, filename in enumerate(pdf_files):
        filepath = os.path.join(PDF_PATH, filename)
        
        try:
            reader = PdfReader(filepath)
            content = ""
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    content += text + "\n\n"
            
            if not content.strip():
                print(f"  Warning: No text extracted from {filename}")
                continue
            
            # Insert hidden token in some PDF documents
            token_idx = len(HIDDEN_TOKENS) - 1 - (idx % len(HIDDEN_TOKENS))
            if token_idx >= 0 and idx < 3:
                token = HIDDEN_TOKENS[token_idx]
                content = f"{content}\n\n---\nReport Reference: {token}\n---"
            
            # Extract document name from filename
            doc_name = filename.replace('.pdf', '').replace('_', ' ')
            
            # Chunk the document
            chunks = chunk_text(content, chunk_size=1000, overlap=200)
            
            print(f"  - {doc_name}: {len(chunks)} chunks")
            
            # Create document entries for each chunk
            for i, chunk in enumerate(chunks):
                documents.append({
                    "id": f"{filename}_chunk_{i+1}",
                    "content": chunk,
                    "metadata": {
                        "source": filename,
                        "document_name": doc_name,
                        "chunk_index": i + 1,
                        "total_chunks": len(chunks),
                        "document_type": "pdf_report"
                    }
                })
        except Exception as e:
            print(f"  Error processing {filename}: {str(e)}")
            continue
    
    return documents


def load_html_documents() -> List[Dict]:
    """Load HTML documents from the issues_html folder."""
    documents = []
    
    if not os.path.exists(HTML_PATH):
        print(f"Warning: HTML directory not found: {HTML_PATH}")
        return documents
    
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        print("Warning: beautifulsoup4 not installed. Skipping HTML files.")
        return documents
    
    html_files = [f for f in os.listdir(HTML_PATH) if f.endswith('.html')]
    print(f"Found {len(html_files)} HTML documents")
    
    for idx, filename in enumerate(html_files):
        filepath = os.path.join(HTML_PATH, filename)
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Extract text from HTML
            content = soup.get_text(separator='\n', strip=True)
            
            if not content.strip():
                print(f"  Warning: No text extracted from {filename}")
                continue
            
            # Insert hidden token in one HTML document
            if idx == 2:  # Middle document
                token = HIDDEN_TOKENS[4]  # Last token
                content = f"{content}\n\n---\nIssue Tracking ID: {token}\n---"
            
            # Extract document name from filename
            doc_name = filename.replace('.html', '').replace('_', ' ')
            
            # Chunk the document
            chunks = chunk_text(content, chunk_size=1000, overlap=200)
            
            print(f"  - {doc_name}: {len(chunks)} chunks")
            
            # Create document entries for each chunk
            for i, chunk in enumerate(chunks):
                documents.append({
                    "id": f"{filename}_chunk_{i+1}",
                    "content": chunk,
                    "metadata": {
                        "source": filename,
                        "document_name": doc_name,
                        "chunk_index": i + 1,
                        "total_chunks": len(chunks),
                        "document_type": "tech_issue"
                    }
                })
        except Exception as e:
            print(f"  Error processing {filename}: {str(e)}")
            continue
    
    return documents


async def setup_chromadb():
    """Set up ChromaDB with all documents."""
    print("\n" + "="*70)
    print("RAG Knowledge Base - ChromaDB Setup")
    print("="*70 + "\n")
    
    # Load all documents
    print("Step 1: Loading documents from all sources...")
    
    all_documents = []
    
    print("\n--- Loading Story Documents ---")
    story_docs = load_txt_documents()
    all_documents.extend(story_docs)
    
    print("\n--- Loading PDF Documents ---")
    pdf_docs = load_pdf_documents()
    all_documents.extend(pdf_docs)
    
    print("\n--- Loading HTML Documents ---")
    html_docs = load_html_documents()
    all_documents.extend(html_docs)
    
    print(f"\nTotal chunks to embed: {len(all_documents)}\n")
    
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
        metadata={"description": "RAG Knowledge Base Documents"}
    )
    print(f"  Collection created successfully\n")
    
    # Generate embeddings and add to ChromaDB
    print("Step 3: Generating embeddings and storing in ChromaDB...")
    print("  (This may take a few minutes depending on document size)\n")
    
    batch_size = 10
    for i in range(0, len(all_documents), batch_size):
        batch = all_documents[i:i + batch_size]
        batch_num = (i // batch_size) + 1
        total_batches = (len(all_documents) + batch_size - 1) // batch_size
        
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
        await asyncio.sleep(0.5)
    
    print(f"\nStep 4: Verifying database...")
    count = collection.count()
    print(f"  Total documents in collection: {count}")
    
    # Test query
    print(f"\nStep 5: Testing database with sample query...")
    test_query = "What is the lighthouse keeper's name?"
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
    print("\nThe database is ready for participants to use for the RAG task.")
    print("="*70 + "\n")


async def create_database_readme():
    """Create a README file for the database download."""
    readme_path = os.path.join(DB_PATH, "README.txt")
    
    readme_content = """RAG Knowledge Base - ChromaDB Database
=============================================

This database contains embedded documents for the RAG Knowledge Task.

DATABASE INFORMATION:
- Collection Name: company_policies
- Embedding Model: nomic-embed-text (via Ollama)
- Documents: Stories, PDF Reports, and Technical Issues
- Format: ChromaDB persistent storage

HOW TO USE:

1. Connect to the database in Python:
   
   import chromadb
   
   client = chromadb.PersistentClient(path="./company_policies_db")
   collection = client.get_collection("company_policies")

2. Query the database:
   
   # Get embedding for your query
   query_embedding = get_embedding("your question here")
   
   # Search the database
   results = collection.query(
       query_embeddings=[query_embedding],
       n_results=5
   )
   
   # Use results as context for your LLM

3. IMPORTANT: Use the same embedding model (nomic-embed-text) for queries

DOCUMENT TYPES:
- story: Historical fiction stories
- pdf_report: Swecha organization reports
- tech_issue: Technical issue documentation

Good luck with the challenge!
"""
    
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print(f"README created at: {readme_path}")


async def main():
    """Main function to run the setup."""
    try:
        await setup_chromadb()
        await create_database_readme()
        
        print("\n✅ All done! The database is ready for use.\n")
        
    except Exception as e:
        print(f"\n❌ Error during setup: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    # Run the async main function
    asyncio.run(main())
