# Data Files

This directory contains sample data and configuration files for the workshop.

## Files

- `rag_questions.json` - The 15 RAG questions for Task 1
- `token_hunt_info.json` - Information about the Token Hunt (Task 3)

## ChromaDB Download

Participants should download the pre-built ChromaDB database to query locally.

Download link will be provided during the workshop.

## Usage

### RAG Task

1. Download the ChromaDB file
2. Use Python with LangChain or direct ChromaDB client
3. Query using `nomic-embed-text` embedding model (IMPORTANT!)
4. Submit answers via the API

Example:

```python
import chromadb
from langchain_ollama import OllamaEmbedddings

# Setup
embeddings = OllamaEmbeddings(model="nomic-embed-text")
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_collection("workshop_rag")

# Query
query_embedding = embeddings.embed_query("What is RAG?")
results = collection.query(query_embeddings=[query_embedding], n_results=3)
print(results["documents"])
```

### Token Hunt

Use similar queries but search for hidden patterns and secrets within the documents.
