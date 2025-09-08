import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from typing import Optional

# Load environment variables from .env file
load_dotenv()


class Settings(BaseSettings):
    # Confluence/Atlassian Configuration
    confluence_url: str = os.getenv("CONFLUENCE_URL", "") or os.getenv(
        "ATLASSIAN_BASE_URL", ""
    )
    confluence_username: str = os.getenv("CONFLUENCE_USERNAME", "") or os.getenv(
        "ATLASSIAN_EMAIL", ""
    )
    confluence_password: Optional[str] = os.getenv("CONFLUENCE_PASSWORD")
    confluence_api_token: Optional[str] = os.getenv(
        "CONFLUENCE_API_TOKEN"
    ) or os.getenv("ATLASSIAN_API_TOKEN")

    # MCP-Atlassian specific
    atlassian_base_url: str = os.getenv("ATLASSIAN_BASE_URL", "")
    atlassian_email: str = os.getenv("ATLASSIAN_EMAIL", "")
    atlassian_api_token: Optional[str] = os.getenv("ATLASSIAN_API_TOKEN")

    # OpenAI Configuration
    openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")

    # Database Configuration
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./rapid_agents.db")

    # API Configuration
    api_host: str = os.getenv("API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("API_PORT", "8000"))

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
