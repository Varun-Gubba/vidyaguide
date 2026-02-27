import os
from dotenv import load_dotenv


load_dotenv()


class Settings:
    OPENAI_API_KEY: str | None = os.getenv("OPENAI_API_KEY")
    SUPABASE_URL: str | None = os.getenv("SUPABASE_URL")
    SUPABASE_ANON_KEY: str | None = os.getenv("SUPABASE_ANON_KEY")

    YOUTUBE_API_KEY: str | None = os.getenv("YOUTUBE_API_KEY")
    GOOGLE_API_KEY: str | None = os.getenv("GOOGLE_API_KEY")
    PEXELS_API_KEY: str | None = os.getenv("PEXELS_API_KEY")
    NEWS_API_KEY: str | None = os.getenv("NEWS_API_KEY")
    EXCHANGE_RATE_API_KEY: str | None = os.getenv("EXCHANGE_RATE_API_KEY")

    FRONTEND_ORIGIN: str = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")


settings = Settings()

