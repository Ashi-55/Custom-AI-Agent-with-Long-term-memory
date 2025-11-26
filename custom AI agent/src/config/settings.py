import os
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()


class Settings(BaseModel):
    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    llm_base_url: str | None = os.getenv("LLM_BASE_URL")
    llm_model: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
    memory_backend: str = os.getenv("MEMORY_BACKEND", "chroma")
    chroma_dir: str = os.getenv("CHROMA_DIR", ".chroma")
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    whisper_enabled: bool = os.getenv("WHISPER_ENABLED", "false").lower() == "true"
    whisper_model: str = os.getenv("WHISPER_MODEL", "small")
    user_id_default: str = os.getenv("USER_ID", "default")


settings = Settings()
