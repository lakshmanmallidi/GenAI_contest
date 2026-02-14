"""Extract answers for Swecha-related questions from ChromaDB."""
import chromadb
from pathlib import Path

# Initialize ChromaDB client
persist_dir = Path("Backend/data/company_policies_db")
client = chromadb.PersistentClient(path=str(persist_dir))

# Get the collection
try:
    collection = client.get_collection("company_policies")
    print(f"✅ Connected to collection with {collection.count()} documents\n")
except Exception as e:
    print(f"❌ Error connecting to collection: {e}")
    exit(1)

# Questions to answer
questions = {
    16: "Swecha Summer Camp 2024 date range Batch 1 Batch 2 students Gangavaram",
    17: "Telugu Voice Swecha Gontuka voice corpus records hours KL University contributors",
    18: "school Vetukuru Community Digital Library village YouTube channel FreedomBox",
    19: "Amaravathi Icon Tadepalli first session theme From Wires to Wonders hardware resources"
}

print("="*80)
print("EXTRACTING SWECHA ANSWERS FROM CHROMADB")
print("="*80)

for q_num, query in questions.items():
    print(f"\n{'='*80}")
    print(f"QUESTION {q_num}:")
    print(f"{'='*80}")
    
    # Query the collection
    results = collection.query(
        query_texts=[query],
        n_results=5
    )
    
    if results and results['documents']:
        print(f"\nFound {len(results['documents'][0])} relevant documents:\n")
        
        for i, (doc, metadata, distance) in enumerate(zip(
            results['documents'][0],
            results['metadatas'][0] if results.get('metadatas') else [{}] * len(results['documents'][0]),
            results['distances'][0] if results.get('distances') else [0] * len(results['documents'][0])
        ), 1):
            print(f"--- Result {i} (Distance: {distance:.4f}) ---")
            if metadata:
                print(f"Source: {metadata.get('source', 'Unknown')}")
                print(f"Document: {metadata.get('document_name', 'Unknown')}")
            print(f"\nContent:\n{doc[:500]}...")
            print()
    else:
        print("No results found")
    
    print("="*80)

print("\n✨ Extraction complete!")
