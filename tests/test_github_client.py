from unittest.mock import patch, MagicMock

import pytest


class TestSearchSecrets:
    """Tests for the search_secrets function in github_client.py"""

    @patch("utils.github_client.requests.get")
    def test_returns_results_on_success(self, mock_get):
        """Should return parsed results on successful API response."""
        from utils.github_client import search_secrets

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "items": [
                {
                    "html_url": "https://github.com/user/repo/blob/main/.env",
                    "name": ".env",
                    "repository": {"full_name": "user/repo"}
                }
            ]
        }
        mock_get.return_value = mock_response

        result = search_secrets("example.com")

        assert len(result) == 1
        assert result[0]["html_url"] == "https://github.com/user/repo/blob/main/.env"
        assert result[0]["name"] == ".env"
        assert result[0]["repository"] == "user/repo"

    @patch("utils.github_client.requests.get")
    def test_returns_empty_on_no_results(self, mock_get):
        """Should return empty list when no results found."""
        from utils.github_client import search_secrets

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"items": []}
        mock_get.return_value = mock_response

        result = search_secrets("secure-domain.com")

        assert result == []

    @patch("utils.github_client.requests.get")
    def test_returns_empty_on_rate_limit(self, mock_get):
        """Should return empty list on rate limit (403 or 429)."""
        from utils.github_client import search_secrets

        mock_response = MagicMock()
        mock_response.status_code = 403
        mock_get.return_value = mock_response

        result = search_secrets("example.com")
        assert result == []

        mock_response.status_code = 429
        result = search_secrets("example.com")
        assert result == []

    @patch("utils.github_client.requests.get")
    def test_returns_empty_on_error(self, mock_get):
        """Should return empty list on other HTTP errors."""
        from utils.github_client import search_secrets

        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_get.return_value = mock_response

        result = search_secrets("example.com")

        assert result == []

    @patch("utils.github_client.requests.get")
    def test_returns_empty_on_exception(self, mock_get):
        """Should return empty list on request exception."""
        from utils.github_client import search_secrets

        mock_get.side_effect = Exception("Connection error")

        result = search_secrets("example.com")

        assert result == []

    @patch("utils.github_client.requests.get")
    @patch.dict("os.environ", {"GITHUB_TOKEN": "test_token"})
    def test_includes_auth_header_with_token(self, mock_get):
        """Should include Authorization header when token is set."""
        from utils.github_client import search_secrets

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"items": []}
        mock_get.return_value = mock_response

        search_secrets("example.com")

        call_args = mock_get.call_args
        headers = call_args.kwargs.get("headers", {})

        assert "Authorization" in headers
        assert headers["Authorization"] == "token test_token"

    @patch("utils.github_client.requests.get")
    @patch.dict("os.environ", {}, clear=True)
    def test_works_without_token(self, mock_get):
        """Should work without GitHub token (public API)."""
        from utils.github_client import search_secrets

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"items": []}
        mock_get.return_value = mock_response

        result = search_secrets("example.com")

        assert result == []

    @patch("utils.github_client.requests.get")
    def test_query_includes_domain_and_password(self, mock_get):
        """Query should include domain and password keyword."""
        from utils.github_client import search_secrets

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"items": []}
        mock_get.return_value = mock_response

        search_secrets("target-domain.com")

        call_args = mock_get.call_args
        params = call_args.kwargs.get("params", {})

        assert "q" in params
        assert "target-domain.com" in params["q"]
        assert "password" in params["q"]

    @patch("utils.github_client.requests.get")
    def test_handles_missing_repository_info(self, mock_get):
        """Should handle items with missing repository info."""
        from utils.github_client import search_secrets

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "items": [
                {
                    "html_url": "https://github.com/user/repo/blob/main/.env",
                    "name": ".env",
                    # Missing repository field
                }
            ]
        }
        mock_get.return_value = mock_response

        result = search_secrets("example.com")

        assert len(result) == 1
        assert result[0]["repository"] is None
