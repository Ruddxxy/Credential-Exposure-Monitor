from unittest.mock import patch, MagicMock

import pytest
import requests


class TestCheckBreaches:
    """Tests for the check_breaches function in hibp_client.py"""

    @patch.dict("os.environ", {"HIBP_API_KEY": ""}, clear=True)
    def test_returns_stub_data_without_api_key_for_test_email(self):
        """Should return stub data when no API key and 'test' in email."""
        from utils.hibp_client import check_breaches

        result = check_breaches("test@example.com")

        assert isinstance(result, list)
        assert len(result) == 3
        assert result[0]["Name"] == "Adobe"

    @patch.dict("os.environ", {"HIBP_API_KEY": ""}, clear=True)
    def test_returns_empty_without_api_key_for_non_test_email(self):
        """Should return empty list when no API key and no 'test' in email."""
        from utils.hibp_client import check_breaches

        result = check_breaches("user@example.com")

        assert isinstance(result, list)
        assert len(result) == 0

    @patch("utils.hibp_client.requests.get")
    @patch.dict("os.environ", {"HIBP_API_KEY": "test_key"})
    def test_returns_breaches_on_success(self, mock_get):
        """Should return breach data on successful API response."""
        from utils.hibp_client import check_breaches

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"Name": "Adobe", "BreachDate": "2013-10-04"},
            {"Name": "LinkedIn", "BreachDate": "2012-05-05"},
        ]
        mock_get.return_value = mock_response

        result = check_breaches("victim@example.com")

        assert len(result) == 2
        assert result[0]["Name"] == "Adobe"

    @patch("utils.hibp_client.requests.get")
    @patch.dict("os.environ", {"HIBP_API_KEY": "test_key"})
    def test_returns_empty_on_404(self, mock_get):
        """Should return empty list when email not found (404)."""
        from utils.hibp_client import check_breaches

        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response

        result = check_breaches("clean@example.com")

        assert result == []

    @patch("utils.hibp_client.time.sleep")  # Skip sleep delays
    @patch("utils.hibp_client.requests.get")
    @patch.dict("os.environ", {"HIBP_API_KEY": "test_key"})
    def test_raises_on_rate_limit(self, mock_get, mock_sleep):
        """Should raise exception on rate limit (429) after retries."""
        from tenacity import RetryError
        from utils.hibp_client import check_breaches

        mock_response = MagicMock()
        mock_response.status_code = 429
        mock_get.return_value = mock_response

        # The function has retry decorator, so it will retry 3 times then raise
        # Tenacity wraps the final exception in RetryError
        with pytest.raises((requests.exceptions.RequestException, RetryError)):
            check_breaches("user@example.com")

    @patch("utils.hibp_client.requests.get")
    @patch.dict("os.environ", {"HIBP_API_KEY": "test_key"})
    def test_returns_empty_on_other_errors(self, mock_get):
        """Should return empty list on other HTTP errors."""
        from utils.hibp_client import check_breaches

        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.text = "Internal Server Error"
        mock_get.return_value = mock_response

        result = check_breaches("user@example.com")

        assert result == []

    @patch("utils.hibp_client.requests.get")
    @patch.dict("os.environ", {"HIBP_API_KEY": "test_key"})
    def test_includes_proper_headers(self, mock_get):
        """Should include proper HIBP headers in request."""
        from utils.hibp_client import check_breaches

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = []
        mock_get.return_value = mock_response

        check_breaches("user@example.com")

        call_args = mock_get.call_args
        headers = call_args.kwargs.get("headers", {})

        assert "hibp-api-key" in headers
        assert "user-agent" in headers
