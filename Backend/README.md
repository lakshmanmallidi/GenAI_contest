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

### 3. Initialize Database

```bash
python -m app.scripts.init_db
```

### 4. Setup ChromaDB (Optional - for local testing)

Make sure Ollama is running with nomic-embed-text:

```bash
ollama pull nomic-embed-text
python -m app.scripts.setup_chromadb
```

### 5. Run Server

```bash
uvicorn app.main:app --host 0.0.0.0 --port 5000 --reload
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:5000/docs
- ReDoc: http://localhost:5000/redoc

## Docker

Build and run with Docker:

```bash
docker build -t genai-workshop-backend .
docker run -p 5000:5000 --env-file .env genai-workshop-backend
```

Or use docker-compose from the root directory:

```bash
docker-compose up -d
```

## Project Structure

```
Backend/
├── app/
│   ├── main.py           # FastAPI application
│   ├── config.py         # Settings management
│   ├── database.py       # Database connection
│   ├── models/           # SQLAlchemy models
│   ├── schemas/          # Pydantic schemas
│   ├── routes/           # API endpoints
│   ├── services/         # Business logic
│   └── scripts/          # Utility scripts
├── mcp_server/           # MCP server for Task 2
├── data/                 # Sample data files
├── chroma_db/            # ChromaDB persistence (generated)
├── Dockerfile
├── requirements.txt
├── .env
└── .env.example
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register a new team
- `POST /api/auth/login` - Login with team code
- `GET /api/auth/me` - Get current team info

### Tasks
- `GET /api/tasks/rag/questions` - Get RAG questions
- `POST /api/tasks/rag/submit` - Submit RAG answers
- `GET /api/tasks/mcp/info` - Get MCP task info
- `POST /api/tasks/mcp/register` - MCP Tool 1
- `POST /api/tasks/mcp/vote` - MCP Tool 2
- `GET /api/tasks/tokens/info` - Get token hunt info
- `POST /api/tasks/tokens/claim` - Claim a token

### Leaderboard
- `GET /api/leaderboard` - Get current rankings
- `GET /api/leaderboard/live` - Get live data (poll every 3 seconds)

### Admin
- `POST /api/admin/login` - Admin login
- `GET /api/admin/dashboard` - Dashboard stats
- `GET /api/admin/teams` - List all teams
- `POST /api/admin/teams/{id}/reset` - Reset team

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| DATABASE_URL | Async PostgreSQL connection string | - |
| DATABASE_URL_SYNC | Sync PostgreSQL connection string | - |
| OLLAMA_BASE_URL | Ollama API endpoint | http://localhost:11434 |
| OLLAMA_EMBED_MODEL | Embedding model name | nomic-embed-text |
| JWT_SECRET_KEY | Secret for JWT tokens | - |
| ADMIN_SECRET_KEY | Admin authentication key | - |
| CHROMA_PERSIST_DIR | ChromaDB storage path | ./chroma_db |
| DEBUG | Enable debug mode | false |
