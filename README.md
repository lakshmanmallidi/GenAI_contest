# GenAI Workshop Contest

Complete platform for a college GenAI workshop with gamified challenges and real-time leaderboard.

## Architecture

- **Backend**: FastAPI (Python) with PostgreSQL (Supabase) + ChromaDB
- **Frontend**: React + Material-UI (To be implemented)
- **MCP Server**: Separate service for VS Code Copilot tool calling
- **Database**: Supabase PostgreSQL
- **Vector DB**: ChromaDB with Ollama embeddings

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL (Supabase account)
- Ollama (local or ngrok endpoint)

### Backend Setup

```bash
cd Backend

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your Supabase credentials

# Initialize database
python -m app.scripts.init_db

# Setup ChromaDB knowledge base
python -m app.scripts.setup_chromadb

# Run server
uvicorn app.main:app --host 0.0.0.0 --port 5000 --reload
```

API Documentation: http://localhost:5000/docs

### MCP Server Setup

```bash
cd Backend/mcp_server

# Install dependencies
pip install -r requirements.txt

# Run MCP server
python server.py
```

Configure in VS Code `.vscode/mcp.json`:
```json
{
  "mcpServers": {
    "genai-workshop": {
      "command": "python",
      "args": ["E:/GenAI_Workshop_Contest/Backend/mcp_server/server.py"]
    }
  }
}
```

## Tasks Overview

### Task 1: RAG Evaluation (10 points)
- Answer 15 questions using an LLM with provided context from ChromaDB
- Use provided ChromaDB knowledge base
- Semantic similarity scoring with partial credit

### Task 2: MCP Tools (10 points)
- Connect VS Code Copilot to MCP server
- Tool 1: Register team (2 pts)
- Tool 2: Vote favorite food (2 pts)
- Tool 3: Placeholder (6 pts - TBD)

### Task 3: Token Hunt (10 points)
- Find 5 hidden tokens in ChromaDB
- Each token worth 2 points
- Requires creative querying

## Real-Time Leaderboard

The leaderboard uses **polling instead of WebSocket** for AWS App Runner compatibility:

- Frontend polls `/api/leaderboard/live` every 3 seconds
- Returns updated rankings with top 3 highlighted
- Admin can view all team details

## Admin Panel

Login with admin secret key to access:
- Team management
- Submission monitoring
- Statistics dashboard
- Team reset/delete

## Environment Variables

See `.env.example` in Backend folder for required configuration.

## Docker Deployment

```bash
# Build and run all services
docker-compose up -d

# View logs
docker-compose logs -f
```

## Development Status

- ✅ Backend (FastAPI) - Complete
- ✅ Database Models - Complete
- ✅ RAG Evaluation - Complete
- ✅ MCP Server - Complete
- ✅ Token Hunt - Complete
- ✅ Polling-based Leaderboard - Complete
- ⏳ Frontend (React + MUI) - Next phase

## License

MIT
