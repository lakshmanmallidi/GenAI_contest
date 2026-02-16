# GenAI Workshop Contest - Backend

FastAPI backend for the GenAI Workshop Contest platform.

## Quick Start

### 1. Install Dependencies

```bash
cd Backend
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and update values:

```bash
cp .env.example .env
```

Key configuration options:
- `DATABASE_URL` / `DATABASE_URL_SYNC`: SQLite connection strings (default: `./data/workshop.db`)
- `OLLAMA_BASE_URL`: Your Ollama server URL (local or remote)
- `OLLAMA_EMBED_MODEL`: Embedding model (default: `embeddinggemma`)
- `OLLAMA_LLM_MODEL`: LLM model (default: `qwen2:0.5b`)

### 3. Start Ollama with Required Models

```bash
ollama pull embeddinggemma
ollama pull qwen2:0.5b
ollama serve
```

### 4. Run Server

```bash
python app.py
```

Or using uvicorn directly:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 5005 --reload
```

The database is automatically created on first startup.

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:5005/docs
- ReDoc: http://localhost:5005/redoc

## Project Structure

```
Backend/
├── app/
│   ├── main.py           # FastAPI application with lifespan
│   ├── config.py         # Pydantic Settings management
│   ├── database.py       # SQLAlchemy async database setup
│   ├── models/           # SQLAlchemy models
│   │   ├── team.py       # Team model
│   │   ├── participant.py# Participant model
│   │   ├── submission.py # Task submission model
│   │   ├── vote.py       # Food vote model
│   │   └── token_claim.py# Token claim model
│   ├── schemas/          # Pydantic schemas
│   ├── routes/           # API endpoints
│   │   ├── auth.py       # Authentication routes
│   │   ├── tasks.py      # Task routes (RAG, MCP, Tokens)
│   │   ├── leaderboard.py# Leaderboard routes
│   │   └── admin.py      # Admin routes
│   └── services/         # Business logic
│       ├── auth.py       # JWT & team management
│       ├── rag_evaluator.py # RAG answer evaluation
│       ├── mcp_tools.py  # MCP tool logic
│       ├── token_hunter.py # Token hunt logic
│       └── leaderboard.py# Leaderboard service
├── mcp_server/           # MCP server for Task 2 (downloaded by participants)
│   ├── server.py         # MCP server implementation
│   └── requirements.txt  # MCP server dependencies
├── data/                 # Data files
│   ├── workshop.db       # SQLite database (auto-created)
│   ├── chroma_db/        # ChromaDB persistence
│   ├── rag_questions.json# RAG task questions
│   ├── token_hunt_info.json # Token hunt configuration
│   └── expected_answer_embeddings.json # RAG expected answers
├── app.py                # Entry point (runs uvicorn)
├── requirements.txt      # Python dependencies
├── .env                  # Environment configuration
└── .env.example          # Environment template
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register a new team
- `POST /api/auth/login` - Login with team code
- `GET /api/auth/me` - Get current team info

### Tasks
- `GET /api/tasks/rag/questions` - Get 20 RAG questions
- `POST /api/tasks/rag/submit` - Submit RAG answers
- `GET /api/tasks/rag/download-database` - Download ChromaDB for RAG
- `GET /api/tasks/mcp/info` - Get MCP task instructions
- `GET /api/tasks/mcp/download` - Download MCP server package
- `POST /api/tasks/mcp/register` - MCP Tool 1: Register team (2 pts)
- `POST /api/tasks/mcp/vote` - MCP Tool 2: Vote food (2 pts)
- `POST /api/tasks/mcp/placeholder` - MCP Tool 3: Code Breaker (6 pts)
- `GET /api/tasks/tokens/info` - Get token hunt info
- `POST /api/tasks/tokens/claim` - Claim a discovered token

### Leaderboard
- `GET /api/leaderboard` - Get current rankings
- `GET /api/leaderboard/live` - Live data (poll every 3 seconds)

### Admin
- `POST /api/admin/login` - Admin login
- `GET /api/admin/dashboard` - Dashboard stats
- `GET /api/admin/teams` - List all teams
- `GET /api/admin/teams/{id}` - Get team details
- `POST /api/admin/teams/{id}/reset` - Reset team scores
- `DELETE /api/admin/teams/{id}` - Delete team

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | Async SQLite connection | `sqlite+aiosqlite:///./data/workshop.db` |
| `DATABASE_URL_SYNC` | Sync SQLite connection | `sqlite:///./data/workshop.db` |
| `OLLAMA_BASE_URL` | Ollama API endpoint | `http://127.0.0.1:11434` |
| `OLLAMA_EMBED_MODEL` | Embedding model | `embeddinggemma` |
| `OLLAMA_LLM_MODEL` | LLM model | `qwen2:0.5b` |
| `CHROMA_PERSIST_DIR` | ChromaDB storage | `./chroma_db` |
| `JWT_SECRET_KEY` | JWT signing key | - |
| `ADMIN_SECRET_KEY` | Admin authentication | - |
| `HOST` | Server host | `0.0.0.0` |
| `PORT` | Server port | `5005` |
| `DEBUG` | Debug mode | `false` |
| `CORS_ORIGINS` | Allowed origins | `*` |

## Development

### Database

The app uses SQLite with async support via `aiosqlite`. The database file is created automatically at `./data/workshop.db` on first startup.

### RAG Evaluation

RAG answers are evaluated using semantic similarity with expected answers. The expected answer embeddings are stored in `data/expected_answer_embeddings.json`.

### MCP Server

The MCP server is distributed to participants as a downloadable package. When downloaded, a `config.json` is dynamically generated with the correct backend URL based on the request origin.

### Token Hunt

Valid tokens and hints are configured in `data/token_hunt_info.json`. Teams discover tokens and claim them via the API.

## Utility Scripts

### Generate RAG Answers

Located at `app/models/scripts/generate_rag_answers.py` - generates expected answers and embeddings for RAG questions using the configured Ollama models.

```bash
python -m app.models.scripts.generate_rag_answers
```
