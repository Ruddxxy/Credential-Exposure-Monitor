import sys
from datetime import datetime
from unittest.mock import patch, MagicMock

import pytest


# Mock the supabase and redis clients before importing utils.db
@pytest.fixture(autouse=True)
def mock_db_clients():
    """Mock Supabase and Redis clients before module import."""
    mock_supabase = MagicMock()
    mock_redis = MagicMock()

    with patch.dict("os.environ", {
        "SUPABASE_URL": "https://test.supabase.co",
        "SUPABASE_KEY": "test_key",
        "UPSTASH_REDIS_URL": "redis://localhost:6379"
    }):
        with patch("supabase.create_client", return_value=mock_supabase):
            with patch("redis.from_url", return_value=mock_redis):
                # Clear cached module if already imported
                if "utils.db" in sys.modules:
                    del sys.modules["utils.db"]
                yield {"supabase": mock_supabase, "redis": mock_redis}


class TestGetUserQuotaKey:
    """Tests for the get_user_quota_key function in db.py"""

    def test_generates_valid_key_format(self, mock_db_clients):
        """Key should follow the format quota:{email}:{year-month}"""
        from utils.db import get_user_quota_key

        result = get_user_quota_key("test@example.com")
        current_month = datetime.now().strftime("%Y-%m")

        assert result == f"quota:test@example.com:{current_month}"

    def test_handles_empty_email(self, mock_db_clients):
        """Should handle empty email string."""
        from utils.db import get_user_quota_key

        result = get_user_quota_key("")
        current_month = datetime.now().strftime("%Y-%m")

        assert result == f"quota::{current_month}"

    def test_handles_special_characters_in_email(self, mock_db_clients):
        """Should handle emails with special characters."""
        from utils.db import get_user_quota_key

        result = get_user_quota_key("user+tag@example.com")
        current_month = datetime.now().strftime("%Y-%m")

        assert result == f"quota:user+tag@example.com:{current_month}"


class TestCheckAndIncrementQuota:
    """Tests for the check_and_increment_quota function in db.py"""

    def test_returns_false_for_empty_email(self, mock_db_clients):
        """Should return False when email is empty or None."""
        from utils.db import check_and_increment_quota

        result = check_and_increment_quota("")
        assert result is False

        result = check_and_increment_quota(None)
        assert result is False

    def test_allows_when_under_limit(self, mock_db_clients):
        """Should return True and increment when under quota limit."""
        from utils.db import check_and_increment_quota, redis_client

        redis_client.get.return_value = b"10"  # 10 uses, under default 50 limit

        result = check_and_increment_quota("test@example.com")

        assert result is True
        redis_client.incr.assert_called()
        redis_client.expire.assert_called()

    def test_denies_when_at_limit(self, mock_db_clients):
        """Should return False when at or over quota limit."""
        from utils.db import check_and_increment_quota, redis_client

        redis_client.get.return_value = b"50"  # At default limit

        result = check_and_increment_quota("test@example.com")

        assert result is False

    def test_allows_first_request_no_existing_key(self, mock_db_clients):
        """Should allow and increment when no existing quota key."""
        from utils.db import check_and_increment_quota, redis_client

        redis_client.get.return_value = None  # No existing key

        result = check_and_increment_quota("test@example.com")

        assert result is True
        redis_client.incr.assert_called()

    def test_custom_limit(self, mock_db_clients):
        """Should respect custom limit parameter."""
        from utils.db import check_and_increment_quota, redis_client

        redis_client.get.return_value = b"5"

        # Should deny at custom limit of 5
        result = check_and_increment_quota("test@example.com", limit=5)
        assert result is False

        # Should allow at custom limit of 10
        redis_client.incr.reset_mock()
        result = check_and_increment_quota("test@example.com", limit=10)
        assert result is True

    def test_handles_redis_connection_error(self, mock_db_clients):
        """Should return False (fail-safe) on Redis connection error."""
        import redis as redis_module
        from utils.db import check_and_increment_quota, redis_client

        redis_client.get.side_effect = redis_module.exceptions.ConnectionError("Connection failed")

        result = check_and_increment_quota("test@example.com")

        assert result is False

    def test_sets_expiry_on_key(self, mock_db_clients):
        """Should set expiry of ~32 days on the quota key."""
        from utils.db import check_and_increment_quota, redis_client, get_user_quota_key

        redis_client.get.return_value = None
        expected_key = get_user_quota_key("test@example.com")

        check_and_increment_quota("test@example.com")

        # 60 * 60 * 24 * 32 = 2764800 seconds (32 days)
        redis_client.expire.assert_called_with(
            expected_key,
            60 * 60 * 24 * 32
        )
