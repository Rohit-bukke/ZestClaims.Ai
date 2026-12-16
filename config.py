"""Centralized configuration loader for ZestRCM AI.

Reads settings from environment variables (or a local .env file) using
python-dotenv so models, database credentials, and safety limits can be
changed without editing application code.
"""

import os
from dataclasses import dataclass
from dotenv import load_dotenv

# Load variables from .env in the project root if present
load_dotenv()


@dataclass(frozen=True)
class OllamaConfig:
    host: str = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    model: str = os.getenv("OLLAMA_MODEL", "LiquidAI/lfm2.5-1.2b-instruct:latest")
    temperature: float = float(os.getenv("OLLAMA_TEMPERATURE", "0.1"))


@dataclass(frozen=True)
class GeminiConfig:
    api_key: str = os.getenv("GEMINI_API_KEY", "")
    model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    temperature: float = float(os.getenv("GEMINI_TEMPERATURE", "0.1"))
    timeout_seconds: int = int(os.getenv("GEMINI_TIMEOUT_SECONDS", "30"))
    max_retries: int = int(os.getenv("GEMINI_MAX_RETRIES", "2"))


@dataclass(frozen=True)
class DatabaseConfig:
    backend: str = os.getenv("DB_BACKEND", "sqlite")
    sqlite_path: str = os.getenv("SQLITE_DB_PATH", "sqlite.db")
    host: str = os.getenv("DB_HOST", "localhost")
    port: int = int(os.getenv("DB_PORT", "5432"))
    name: str = os.getenv("DB_NAME", "zestrcm_ai")
    admin_user: str = os.getenv("DB_ADMIN_USER", "postgres")
    admin_password: str = os.getenv("DB_ADMIN_PASSWORD", "")
    readonly_user: str = os.getenv("DB_READONLY_USER", "zestrcm_readonly")
    readonly_password: str = os.getenv("DB_READONLY_PASSWORD", "")


@dataclass(frozen=True)
class SafetyConfig:
    query_timeout_seconds: int = int(os.getenv("QUERY_TIMEOUT_SECONDS", "10"))
    max_result_rows: int = int(os.getenv("MAX_RESULT_ROWS", "100"))


@dataclass(frozen=True)
class AppConfig:
    llm_provider: str = os.getenv("LLM_PROVIDER", "ollama").strip().lower()
    ollama: OllamaConfig = OllamaConfig()
    gemini: GeminiConfig = GeminiConfig()
    database: DatabaseConfig = DatabaseConfig()
    safety: SafetyConfig = SafetyConfig()
    log_level: str = os.getenv("LOG_LEVEL", "INFO")


config = AppConfig()
