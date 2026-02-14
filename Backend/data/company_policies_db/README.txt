RAG Knowledge Base - ChromaDB Database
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
