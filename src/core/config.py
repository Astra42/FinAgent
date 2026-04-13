from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    TELEGRAM_TOKEN: str = "YOUR_TOKEN"
    OPENROUTER_API_KEY: str = "YOUR_KEY"
    LLM_MODEL: str = "minimax/minimax-m2.5:free"
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgrespassword@localhost:5432/finagent"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()
