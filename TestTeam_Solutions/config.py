"""Configuration for team solutions."""

# Team credentials
TEAM_NAME = "TestTeam"
TEAM_ID = None  # Will be set after registration/login

# API Configuration
API_BASE_URL = "http://localhost:5000/api"

# Ollama Configuration
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_EMBED_MODEL = "nomic-embed-text"

# ChromaDB Configuration
CHROMA_PERSIST_DIR = "../Backend/chroma_db"
CHROMA_COLLECTION_NAME = "workshop_rag"

# Authentication token
AUTH_TOKEN = None  # Will be set after login
