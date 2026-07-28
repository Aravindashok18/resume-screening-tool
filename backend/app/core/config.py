from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg2://resume_user:resume_pass@localhost:5432/resume_screening"

    openai_api_key: str = ""
    openai_embedding_model: str = "text-embedding-3-small"
    openai_chat_model: str = "gpt-4o-mini"

    pinecone_api_key: str = ""
    pinecone_index_name: str = "resume-screening"
    pinecone_cloud: str = "aws"
    pinecone_region: str = "us-east-1"

    vector_score_weight: float = 0.6
    semantic_score_weight: float = 0.4

    cors_origins: List[str] = ["http://localhost:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
