TechCorp Company Policies - ChromaDB Database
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
