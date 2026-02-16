"""Application configuration using pydantic-settings."""
from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database
    database_url: str
    database_url_sync: str
    
    # Ollama
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_embed_model: str = "embeddinggemma"
    ollama_llm_model: str = "qwen2:0.5b"
    
    # ChromaDB
    chroma_persist_dir: str = "./chroma_db"
    
    # JWT
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24
    
    # Admin
    admin_secret_key: str
    
    # Server
    host: str = "0.0.0.0"
    port: int = 5000
    debug: bool = False
    
    # CORS
    cors_origins: str = "http://localhost:5173"
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins from comma-separated string."""
        if self.cors_origins.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in self.cors_origins.split(",")]
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
