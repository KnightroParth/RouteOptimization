"""Supabase database client singleton."""
import os
import time
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()


_supabase: Client | None = None
_db_status: bool | None = None
_last_check_time: float = 0.0


def get_supabase() -> Client:
    """Return a cached Supabase client."""
    global _supabase
    if _supabase is None:
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_SERVICE_KEY") or os.getenv("SUPABASE_KEY")
        if not url or not key:
            raise RuntimeError(
                "Set SUPABASE_URL and SUPABASE_SERVICE_KEY in the environment or .env"
            )
        _supabase = create_client(url, key)
    return _supabase


def is_db_reachable() -> bool:
    """Check if the database is reachable, cached for 60 seconds to avoid DNS timeouts."""
    global _db_status, _last_check_time
    now = time.time()
    if _db_status is not None and (now - _last_check_time < 60.0):
        return _db_status
    try:
        sb = get_supabase()
        sb.table("users").select("id").limit(1).execute()
        _db_status = True
    except Exception:
        _db_status = False
    _last_check_time = now
    return _db_status
