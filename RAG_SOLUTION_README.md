# RAG Task Solution - Quick Start Guide

## 📋 Setup Instructions

### 1. Download the Database

1. Go to the RAG Task page in the web UI
2. Click **"Download Database (ZIP)"** button
3. Extract the ZIP file to this directory (you should have a `company_policies_db` folder)

### 2. Install Dependencies

```bash
pip install requests chromadb httpx
```

### 3. Get Your Authentication Token

**Option A: From Web UI (Easiest!) ⭐**
1. Log in to the web application
2. Go to **Dashboard** or **RAG Task** page
3. Find the "API Authentication Token" section
4. Click the **"Copy"** button next to your token
5. Paste it into your script

**Option B: From Browser DevTools**
1. Log in to the web application
2. Open Browser DevTools (F12)
3. Go to Console tab
4. Type: `localStorage.getItem('token')`
5. Copy the token (without quotes)

**Option C: Login via API**
```python
import requests

response = requests.post('http://localhost:5000/api/auth/login', json={
    "team_name": "rahul",
    "password": "your_password"
})
token = response.json()['access_token']
print(token)
```

### 4. Update the Script

Edit `solve_rag_task.py` and update:
- `AUTH_TOKEN` - Your actual token from step 3
- `DB_PATH` - Path to extracted database (default: `./company_policies_db`)
- `OLLAMA_LLM_MODEL` - Your Ollama model (e.g., `llama3.2`, `llama2`, `mistral`)

### 5. Make Sure Ollama is Running

The script uses Ollama for embeddings and text generation.

**Check if Ollama is running:**
```bash
curl http://localhost:11434/api/tags
```

**Pull required models if needed:**
```bash
ollama pull nomic-embed-text
ollama pull llama3.2
```

## 🚀 Run the Solution

```bash
python solve_rag_task.py
```

## 📊 What the Script Does

1. **Fetches Questions** - Gets all 15 questions from the API
2. **Connects to Database** - Opens the ChromaDB with company policies
3. **RAG Processing** - For each question:
   - Converts question to embedding
   - Searches for top 5 relevant document chunks
   - Uses LLM to generate answer from retrieved context
4. **Submits Answers** - Sends all answers to the API for scoring
5. **Shows Results** - Displays your score and similarity for each question

## 🎯 Expected Output

```
======================================================================
🚀 RAG TASK AUTOMATED SOLVER
======================================================================

📥 Fetching questions from API...
✅ Retrieved 15 questions

🔌 Connecting to ChromaDB database...
✅ Connected! Database contains 73 document chunks

🤖 Generating answers using RAG...

[1/15] Processing: What is RAG (Retrieval-Augmented Generation)?...
       ✓ Answer generated (234 chars)

[2/15] Processing: What are vector embeddings?...
       ✓ Answer generated (198 chars)

... (continues for all 15 questions)

📤 Submitting answers to API...
✅ Submission successful!

======================================================================
🎯 SUBMISSION RESULTS
======================================================================

📊 Overall Score: 8.50 / 10.00 points
✨ Average Similarity: 85.3%
📝 Total Questions: 15

📋 Individual Question Scores:
----------------------------------------------------------------------
Q 1: 92.5% similarity | 0.67/0.67 pts | ✅ Excellent
Q 2: 88.3% similarity | 0.65/0.67 pts | ⚠️  Good
...
```

## 🔧 Troubleshooting

### "No module named 'chromadb'"
```bash
pip install chromadb
```

### "Database not found"
- Make sure you extracted the database ZIP
- Update `DB_PATH` in the script to the correct location

### "Connection refused" to Ollama
- Start Ollama: Run the Ollama application
- Check it's running: `curl http://localhost:11434/api/tags`

### "Authorization failed"
- Make sure your `AUTH_TOKEN` is correct
- Try logging in again and getting a fresh token

### Low similarity scores
- Try adjusting `n_results` (number of retrieved documents)
- Experiment with different LLM models
- Improve your prompt engineering in the `generate_answer_with_llm` function

## 🎨 Customization

### Use Different Embedding Model
```python
OLLAMA_EMBED_MODEL = "mxbai-embed-large"  # Better quality
```

### Use Different LLM
```python
OLLAMA_LLM_MODEL = "mistral"  # Faster
OLLAMA_LLM_MODEL = "llama2"   # Good balance
```

### Retrieve More Context
```python
results = collection.query(
    query_embeddings=[question_embedding],
    n_results=10  # More context
)
```

### Use OpenAI Instead
Replace Ollama calls with OpenAI API:
```python
import openai

def get_embedding(text):
    response = openai.Embedding.create(
        model="text-embedding-ada-002",
        input=text
    )
    return response['data'][0]['embedding']

def generate_answer(question, context):
    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": "Answer based on the provided context."},
            {"role": "user", "content": f"Context: {context}\n\nQuestion: {question}"}
        ]
    )
    return response['choices'][0]['message']['content']
```

## 📝 Alternative: Simple Retrieval-Only Version

If you don't want to use an LLM, you can just submit the retrieved context:

```python
async def get_rag_answer(question: str, collection) -> str:
    """Simple retrieval without LLM."""
    question_embedding = await get_embedding(question)
    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=3
    )
    
    if results and results['documents'] and results['documents'][0]:
        # Just return the first retrieved chunk
        return results['documents'][0][0]
    return "No information found."
```

## 🎯 Tips for Better Scores

1. **Use more retrieved documents** - Try 5-10 for more context
2. **Better prompts** - Guide the LLM to be precise and comprehensive
3. **Experiment with models** - Some models understand context better
4. **Question preprocessing** - Rephrase questions for better retrieval
5. **Post-process answers** - Clean up formatting and length

Good luck! 🚀
