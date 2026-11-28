import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "sqlite:///./clipforge.db"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    max_upload_size: int = 2 * 1024 * 1024 * 1024
    r2_account_id: str = ""
    r2_access_key: str = ""
    r2_secret_key: str = ""
    r2_bucket_name: str = ""
    r2_endpoint_url: str = ""
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
