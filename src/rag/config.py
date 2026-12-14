from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    data_path: Path = Path("data/stores-snapshot.json")
    llm_model: str = "claude-haiku-5-5"
    embedding_model: str = "intfloat/multilingual-e5-small"
    top_k: int = 5
    app_version: str = "v1"
