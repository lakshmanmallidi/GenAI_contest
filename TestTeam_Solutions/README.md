# GenAI Workshop Contest - Team Solutions

This folder contains solutions for all 3 tasks in the GenAI Workshop Contest.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Ensure the backend server is running on http://localhost:5000

3. Ensure Ollama is running with the nomic-embed-text model

## Tasks

### Task 1: RAG Evaluation
- **Script**: `rag_solver.py`
- **Points**: 10
- **Description**: Answer 15 questions using RAG with ChromaDB

### Task 2: MCP Tools Challenge
- **Script**: `mcp_solver.py`
- **Points**: 10  
- **Description**: Use MCP tools to register team and vote

### Task 3: Token Hunt
- **Script**: `token_hunter.py`
- **Points**: 10
- **Description**: Find 5 hidden tokens in the knowledge base

## Usage

### Complete All Tasks
Run the main submission script:
```bash
python main_submission.py
```

This will:
1. Login/register your team
2. Solve all 3 tasks
3. Submit answers
4. Display final scores

### Individual Tasks
You can also run tasks individually:

```bash
# RAG Task
python rag_solver.py

# MCP Task
python mcp_solver.py

# Token Hunt
python token_hunter.py
```

## Expected Results

- **Task 1 (RAG)**: Full 10 points by answering all 15 questions correctly
- **Task 2 (MCP)**: 4 points (2 for registration + 2 for voting)
- **Task 3 (Tokens)**: 10 points by finding all 5 tokens (2 points each)

**Total**: 30 points maximum
