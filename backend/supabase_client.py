from typing import Any

from supabase import Client, create_client

from config import settings


_supabase: Client | None = None


def get_supabase() -> Client:
    """
    Lazily create and return a Supabase client.
    """
    global _supabase
    if _supabase is None:
        if not settings.SUPABASE_URL or not settings.SUPABASE_ANON_KEY:
            raise RuntimeError("Supabase credentials are not configured in environment variables.")
        _supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_ANON_KEY)
    return _supabase


def get_table(name: str) -> Any:
    return get_supabase().table(name)

