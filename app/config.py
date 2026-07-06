import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    JWT_SECRET: str = os.getenv("JWT_SECRET", "")
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5433/ai_news_aggregator",
    )
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRY_HOURS: int = 24
    EMBEDDING_DIM: int = 768
    EMBEDDING_MODEL: str = "models/gemini-embedding-001"
    LLM_MODEL: str = "gemini-2.5-flash-lite"



settings = Settings()


YOUTUBE_CHANNELS = [
    "UCawZsQWqfGSbCI5yjkdVkTA",
    "UCn8ujwUInbJkBhffxqAPBVQ"
]