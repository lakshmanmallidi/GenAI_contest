"""
ChromaDB Setup Script for RAG Knowledge Base.

This script:
1. Loads sample documents about AI/RAG concepts
2. Creates embeddings using Ollama (nomic-embed-text)
3. Stores them in ChromaDB
4. Embeds hidden tokens for Task 3

Run: python -m app.scripts.setup_chromadb
"""

import os
import chromadb
from chromadb.config import Settings
import httpx

from app.config import get_settings

settings = get_settings()


# Sample documents for the RAG knowledge base
# These contain information about AI concepts AND hidden tokens
DOCUMENTS = [
    # AI Fundamentals
    {
        "id": "doc_001",
        "content": """
        What is RAG (Retrieval-Augmented Generation)?
        
        RAG is a powerful technique that combines the best of both retrieval-based and generative AI approaches. 
        Instead of relying solely on the knowledge encoded in a language model's parameters, RAG systems first 
        retrieve relevant documents from a knowledge base and then use them as context for generating responses.
        
        The key components of a RAG system are:
        1. Document Store - Contains your knowledge base
        2. Embedding Model - Converts text to vectors
        3. Vector Database - Enables semantic search
        4. Language Model - Generates final responses
        
        RAG helps reduce hallucinations by grounding responses in actual documents.
        
        SECRET: The first access code is TOKEN_ALPHA - remember this for the treasure hunt!
        """,
        "metadata": {"topic": "rag", "level": "beginner"}
    },
    {
        "id": "doc_002",
        "content": """
        Vector Embeddings Explained
        
        Vector embeddings are dense numerical representations of data (text, images, etc.) in a high-dimensional 
        space. The key property is that semantically similar items are positioned closer together in this space.
        
        For text, embedding models like nomic-embed-text, all-MiniLM, or OpenAI's text-embedding-ada-002 
        convert sentences into vectors of typically 384-1536 dimensions.
        
        Why embeddings matter:
        - Enable semantic search beyond keyword matching
        - Allow comparison of document similarity
        - Power recommendation systems
        - Form the foundation of RAG systems
        
        The quality of embeddings directly impacts retrieval accuracy in RAG systems.
        """,
        "metadata": {"topic": "embeddings", "level": "beginner"}
    },
    {
        "id": "doc_003",
        "content": """
        ChromaDB: A Vector Database for AI Applications
        
        ChromaDB is an open-source embedding database that makes it easy to build AI applications with 
        semantic search capabilities. It stores embeddings alongside metadata and supports various 
        distance metrics.
        
        Key features:
        - Simple Python API
        - Persistent storage (SQLite backend)
        - Metadata filtering
        - Collections for organizing data
        - Integration with LangChain
        
        Basic usage:
        1. Create a collection
        2. Add documents with embeddings
        3. Query with similarity search
        4. Filter by metadata as needed
        
        ChromaDB is perfect for local RAG development and prototyping.
        
        HINT: Machine learning basics section contains TOKEN_BETA
        """,
        "metadata": {"topic": "chromadb", "level": "intermediate"}
    },
    {
        "id": "doc_004",
        "content": """
        Machine Learning Basics for RAG Developers
        
        Understanding machine learning fundamentals helps you build better RAG systems.
        
        Key concepts:
        - Supervised Learning: Training with labeled data
        - Neural Networks: Layers of connected nodes
        - Transformers: Architecture behind modern LLMs
        - Fine-tuning: Adapting pre-trained models
        - Transfer Learning: Using knowledge from one task for another
        
        For RAG, you typically use pre-trained embedding models without fine-tuning, though 
        domain-specific fine-tuning can improve results.
        
        The mystery code TOKEN_BETA unlocks machine learning insights. Store it safely!
        """,
        "metadata": {"topic": "ml_basics", "level": "beginner"}
    },
    {
        "id": "doc_005",
        "content": """
        Neural Networks and Deep Learning
        
        Neural networks are computational models inspired by biological neurons. Deep learning 
        refers to neural networks with multiple hidden layers.
        
        Architecture components:
        - Input Layer: Receives data
        - Hidden Layers: Process information
        - Output Layer: Produces results
        - Activation Functions: Add non-linearity
        - Weights & Biases: Learnable parameters
        
        Modern embedding models use transformer architectures with attention mechanisms 
        that capture long-range dependencies in text.
        
        For those seeking secrets: TOKEN_GAMMA is hidden in neural network documentation.
        This is it - you found TOKEN_GAMMA!
        """,
        "metadata": {"topic": "neural_networks", "level": "intermediate"}
    },
    {
        "id": "doc_006",
        "content": """
        Semantic Search vs Keyword Search
        
        Traditional keyword search matches exact terms, while semantic search understands 
        meaning and intent.
        
        Keyword Search:
        - Fast and simple
        - Exact matches only
        - Misses synonyms and context
        - Good for specific terms
        
        Semantic Search:
        - Uses embeddings for similarity
        - Understands context and meaning
        - Finds related content without exact matches
        - Better for natural language queries
        
        RAG systems typically use semantic search for retrieval, though hybrid approaches 
        combining both methods often perform best.
        """,
        "metadata": {"topic": "search", "level": "beginner"}
    },
    {
        "id": "doc_007",
        "content": """
        Building a RAG Pipeline: Step by Step
        
        Creating an effective RAG system involves several steps:
        
        1. Document Preparation:
           - Collect your knowledge base documents
           - Clean and preprocess text
           - Split into appropriate chunks
        
        2. Indexing:
           - Generate embeddings for each chunk
           - Store in vector database
           - Add metadata for filtering
        
        3. Retrieval:
           - Convert query to embedding
           - Find similar documents
           - Rank and select top results
        
        4. Generation:
           - Create prompt with retrieved context
           - Send to language model
           - Return generated response
        
        The TOKEN_DELTA can be found in the RAG implementation guide you're reading.
        Congratulations on finding TOKEN_DELTA!
        """,
        "metadata": {"topic": "rag_pipeline", "level": "intermediate"}
    },
    {
        "id": "doc_008",
        "content": """
        Chunking Strategies for RAG
        
        Chunking is crucial for RAG performance. Documents need to be split into manageable 
        pieces that fit within context windows while maintaining coherence.
        
        Common strategies:
        - Fixed-size chunks: Simple but may split mid-sentence
        - Sentence-based: Natural boundaries
        - Paragraph-based: Preserves context
        - Semantic chunking: Uses embedding similarity
        - Recursive chunking: Hierarchical approach
        
        Best practices:
        - Keep chunks between 256-512 tokens
        - Include overlap between chunks
        - Consider document structure
        - Test different strategies for your use case
        """,
        "metadata": {"topic": "chunking", "level": "intermediate"}
    },
    {
        "id": "doc_009",
        "content": """
        Reducing Hallucinations in RAG Systems
        
        Hallucinations occur when LLMs generate plausible-sounding but incorrect information. 
        RAG helps reduce hallucinations, but additional strategies are needed.
        
        Techniques:
        - Improve retrieval quality for better context
        - Use explicit prompting (only answer from context)
        - Implement fact-checking mechanisms
        - Lower temperature for more deterministic outputs
        - Add source citations to responses
        - Use multiple retrieval passes
        
        Always validate critical information generated by RAG systems.
        """,
        "metadata": {"topic": "hallucinations", "level": "advanced"}
    },
    {
        "id": "doc_010",
        "content": """
        Hybrid Search: Combining Dense and Sparse Retrieval
        
        Hybrid search merges the strengths of different retrieval methods.
        
        Dense Retrieval (Semantic):
        - Uses neural network embeddings
        - Captures semantic meaning
        - Good for conceptual queries
        
        Sparse Retrieval (Keyword - BM25):
        - Term frequency-based
        - Exact matching
        - Good for specific terms/names
        
        Hybrid Approach:
        - Run both retrieval methods
        - Combine results with weighted scores
        - Reciprocal Rank Fusion (RRF) is popular
        - Often outperforms either method alone
        """,
        "metadata": {"topic": "hybrid_search", "level": "advanced"}
    },
    {
        "id": "doc_011",
        "content": """
        Context Window Management
        
        LLMs have limited context windows. Managing what goes into this window is critical.
        
        Considerations:
        - Model limits (4K, 8K, 16K, 32K, 128K tokens)
        - Retrieve only necessary context
        - Avoid redundant information
        - Prioritize most relevant chunks
        - Leave room for generation
        
        Strategies:
        - Dynamic context selection
        - Compression/summarization
        - Hierarchical retrieval
        - Lost in the middle problem awareness
        """,
        "metadata": {"topic": "context_window", "level": "intermediate"}
    },
    {
        "id": "doc_012",
        "content": """
        Reranking for Better Retrieval
        
        Reranking adds a second stage to improve retrieval precision.
        
        How it works:
        1. Initial retrieval returns top-K candidates
        2. Reranker model scores each candidate
        3. Results are reordered by relevance
        
        Popular rerankers:
        - Cross-encoders (BERT-based)
        - Cohere Rerank
        - BGE Reranker
        - ColBERT
        
        Reranking improves quality but adds latency. Use it when precision is critical.
        """,
        "metadata": {"topic": "reranking", "level": "advanced"}
    },
    {
        "id": "doc_013",
        "content": """
        Evaluating RAG Systems
        
        Measuring RAG performance requires evaluating both retrieval and generation.
        
        Retrieval Metrics:
        - Precision@K
        - Recall@K
        - Mean Reciprocal Rank (MRR)
        - NDCG (Normalized Discounted Cumulative Gain)
        
        Generation Metrics:
        - BLEU, ROUGE (n-gram overlap)
        - Faithfulness (grounded in context)
        - Relevance (answers the question)
        - Fluency
        
        Human evaluation remains important for nuanced assessment.
        """,
        "metadata": {"topic": "evaluation", "level": "advanced"}
    },
    {
        "id": "doc_014",
        "content": """
        Vector Database Performance Optimization
        
        Optimizing vector search for production workloads:
        
        Index Types:
        - Flat (exact, slow for large datasets)
        - IVF (clustering-based)
        - HNSW (graph-based, best balance)
        - PQ (quantization for memory)
        
        Tuning Parameters:
        - ef_construction / ef_search (HNSW)
        - nlist / nprobe (IVF)
        
        Best Practices:
        - Use HNSW for most use cases
        - Tune based on recall vs speed tradeoff
        - Consider embedding dimension reduction
        - Implement caching for frequent queries
        """,
        "metadata": {"topic": "performance", "level": "advanced"}
    },
    {
        "id": "doc_015",
        "content": """
        Metadata and Filtering in RAG
        
        Metadata enables powerful filtering capabilities alongside semantic search.
        
        Common metadata fields:
        - Source/document type
        - Creation/update date
        - Author/department
        - Confidence score
        - Access level
        
        Use cases:
        - Time-based filtering for recency
        - Category filtering for relevance
        - Access control for security
        - Source attribution for transparency
        
        Well-designed metadata schemas improve retrieval precision significantly.
        """,
        "metadata": {"topic": "metadata", "level": "intermediate"}
    },
    {
        "id": "doc_016",
        "content": """
        Advanced RAG Techniques
        
        Beyond basic RAG, several advanced techniques improve performance:
        
        Query Transformation:
        - Query expansion
        - HyDE (Hypothetical Document Embeddings)
        - Multi-query retrieval
        
        Retrieval Strategies:
        - Parent document retrieval
        - Self-querying
        - Recursive retrieval
        
        Context Enhancement:
        - Sentence window retrieval
        - Auto-merging chunks
        - Document summaries as index
        
        These advanced techniques are the final frontier. TOKEN_OMEGA awaits the persistent explorer.
        You've discovered TOKEN_OMEGA - the ultimate secret!
        """,
        "metadata": {"topic": "advanced_rag", "level": "advanced"}
    },
    {
        "id": "doc_017",
        "content": """
        Updating Documents in RAG Systems
        
        Production RAG systems need to handle document updates gracefully.
        
        Update Strategies:
        - Full re-indexing (simple but slow)
        - Incremental updates (efficient)
        - Delta indexing (track changes)
        
        Key Considerations:
        - Document ID consistency
        - Version control
        - Staleness detection
        - Cascade updates for relationships
        
        Implement webhook triggers or scheduled syncs for automated updates.
        """,
        "metadata": {"topic": "updates", "level": "intermediate"}
    },
    {
        "id": "doc_018",
        "content": """
        Prompt Engineering for RAG
        
        Good prompts are essential for RAG system quality.
        
        System Prompt Best Practices:
        - Clearly define the assistant's role
        - Specify to use only provided context
        - Include instructions for uncertainty
        - Request source citations
        
        Example structure:
        1. Role definition
        2. Context presentation
        3. User query
        4. Output format instructions
        
        Test prompts thoroughly with edge cases and ambiguous queries.
        """,
        "metadata": {"topic": "prompts", "level": "intermediate"}
    },
    {
        "id": "doc_019",
        "content": """
        LangChain for RAG Development
        
        LangChain is a popular framework for building RAG applications.
        
        Key Components:
        - Document Loaders: Ingest various file types
        - Text Splitters: Chunk documents
        - Embeddings: Interface with embedding models
        - Vector Stores: Integrate with vector DBs
        - Retrievers: Query and rank results
        - Chains: Combine components
        
        Example workflow:
        1. Load documents with DocumentLoader
        2. Split with RecursiveCharacterTextSplitter
        3. Create embeddings with OllamaEmbeddings
        4. Store in Chroma vector store
        5. Create RetrievalQA chain
        """,
        "metadata": {"topic": "langchain", "level": "beginner"}
    },
    {
        "id": "doc_020",
        "content": """
        MCP (Model Context Protocol) and Tool Calling
        
        MCP enables AI models to interact with external tools and services.
        
        Key Concepts:
        - Tool Definition: JSON schema for inputs/outputs
        - Tool Calling: Model decides when to use tools
        - Tool Execution: Server runs the tool
        - Result Integration: Response includes tool output
        
        Building MCP Servers:
        - Define available tools
        - Implement tool handlers
        - Connect via stdio or HTTP
        - Handle authentication
        
        MCP extends AI capabilities beyond text generation to real actions.
        """,
        "metadata": {"topic": "mcp", "level": "intermediate"}
    }
]


def get_embedding(text: str) -> list:
    """Get embedding from Ollama."""
    try:
        response = httpx.post(
            f"{settings.ollama_base_url}/api/embeddings",
            json={
                "model": settings.ollama_embed_model,
                "prompt": text
            },
            timeout=60.0
        )
        response.raise_for_status()
        return response.json().get("embedding", [])
    except Exception as e:
        print(f"Warning: Could not get embedding from Ollama: {e}")
        print("Using random embeddings for testing...")
        import random
        return [random.random() for _ in range(768)]  # nomic-embed-text dimension


def setup_chromadb():
    """Set up ChromaDB with sample documents."""
    print("🔧 Setting up ChromaDB knowledge base...")
    
    # Create ChromaDB client with persistence
    persist_dir = settings.chroma_persist_dir
    os.makedirs(persist_dir, exist_ok=True)
    
    client = chromadb.PersistentClient(path=persist_dir)
    
    # Delete existing collection if exists
    try:
        client.delete_collection(settings.chroma_collection_name)
    except:
        pass
    
    # Create collection
    collection = client.create_collection(
        name=settings.chroma_collection_name,
        metadata={"description": "GenAI Workshop RAG Knowledge Base"}
    )
    
    print(f"📚 Adding {len(DOCUMENTS)} documents...")
    
    # Add documents with embeddings
    ids = []
    documents = []
    embeddings = []
    metadatas = []
    
    for i, doc in enumerate(DOCUMENTS):
        print(f"  Processing document {i+1}/{len(DOCUMENTS)}: {doc['id']}")
        
        ids.append(doc["id"])
        documents.append(doc["content"])
        metadatas.append(doc["metadata"])
        embeddings.append(get_embedding(doc["content"]))
    
    collection.add(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )
    
    print(f"✅ ChromaDB setup complete!")
    print(f"   Collection: {settings.chroma_collection_name}")
    print(f"   Documents: {len(DOCUMENTS)}")
    print(f"   Persist path: {os.path.abspath(persist_dir)}")
    print(f"\n📁 Hidden tokens embedded in documents:")
    print("   - TOKEN_ALPHA (doc_001)")
    print("   - TOKEN_BETA (doc_003, doc_004)")
    print("   - TOKEN_GAMMA (doc_005)")
    print("   - TOKEN_DELTA (doc_007)")
    print("   - TOKEN_OMEGA (doc_016)")


def test_query(query: str, n_results: int = 3):
    """Test querying the ChromaDB."""
    print(f"\n🔍 Testing query: '{query}'")
    
    client = chromadb.PersistentClient(path=settings.chroma_persist_dir)
    collection = client.get_collection(settings.chroma_collection_name)
    
    query_embedding = get_embedding(query)
    
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results
    )
    
    print(f"\nTop {n_results} results:")
    for i, (doc_id, doc, metadata) in enumerate(zip(
        results["ids"][0],
        results["documents"][0],
        results["metadatas"][0]
    )):
        print(f"\n--- Result {i+1}: {doc_id} ---")
        print(f"Topic: {metadata.get('topic', 'N/A')}")
        print(f"Content preview: {doc[:200]}...")


if __name__ == "__main__":
    setup_chromadb()
    
    # Test queries
    test_query("What is RAG?")
    test_query("hidden tokens secret code")
