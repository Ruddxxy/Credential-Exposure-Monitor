import os

import redis
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

# Supabase Setup
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Redis Setup (Upstash)
REDIS_URL = os.getenv("UPSTASH_REDIS_URL")
redis_client = redis.from_url(REDIS_URL)


def get_user_quota_key(email: str) -> str:
    from datetime import datetime
    month = datetime.now().strftime("%Y-%m")
    return f"quota:{email}:{month}"


def check_and_increment_quota(email: str, limit: int = 50) -> bool:
    """
    Checks if user is within quota. If yes, increments and returns True.
    If no, returns False.
    """
    if not email:
        return False

    key = get_user_quota_key(email)
    try:
        current = redis_client.get(key)
        if current and int(current) >= limit:
            return False

        # Increment
        redis_client.incr(key)
        # Set expiry to ~32 days (safe buffer)
        redis_client.expire(key, 60 * 60 * 24 * 32)
        return True
    except redis.exceptions.ConnectionError:
        print(f"Redis Connection Error for {email}")
        return False  # Fail safe: Deny access if quota system is down
    except Exception as e:
        print(f"Redis Error for {email}: {e}")
        return False
