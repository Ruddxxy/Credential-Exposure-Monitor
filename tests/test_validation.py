import pytest


class TestIsValidEmail:
    """Tests for the is_valid_email function."""

    def test_valid_email(self):
        from utils.validation import is_valid_email

        assert is_valid_email("user@example.com") is True
        assert is_valid_email("user.name@example.co.uk") is True
        assert is_valid_email("user+tag@example.com") is True

    def test_invalid_email(self):
        from utils.validation import is_valid_email

        assert is_valid_email("") is False
        assert is_valid_email(None) is False
        assert is_valid_email("not-an-email") is False
        assert is_valid_email("@example.com") is False
        assert is_valid_email("user@") is False
        assert is_valid_email("user@.com") is False


class TestIsValidDomain:
    """Tests for the is_valid_domain function."""

    def test_valid_domain(self):
        from utils.validation import is_valid_domain

        assert is_valid_domain("example.com") is True
        assert is_valid_domain("sub.example.com") is True
        assert is_valid_domain("example.co.uk") is True

    def test_invalid_domain(self):
        from utils.validation import is_valid_domain

        assert is_valid_domain("") is False
        assert is_valid_domain(None) is False
        assert is_valid_domain("-invalid.com") is False
        assert is_valid_domain("just-a-word") is False


class TestIsValidScanTarget:
    """Tests for the is_valid_scan_target function."""

    def test_valid_email_target(self):
        from utils.validation import is_valid_scan_target

        assert is_valid_scan_target("user@example.com") is True

    def test_valid_domain_target(self):
        from utils.validation import is_valid_scan_target

        assert is_valid_scan_target("example.com") is True

    def test_invalid_target(self):
        from utils.validation import is_valid_scan_target

        assert is_valid_scan_target("") is False
        assert is_valid_scan_target("not-valid") is False
        assert is_valid_scan_target("http://example.com") is False
        assert is_valid_scan_target("../../etc/passwd") is False


class TestValidatePasswordStrength:
    """Tests for the validate_password_strength function."""

    def test_valid_password(self):
        from utils.validation import validate_password_strength

        is_valid, msg = validate_password_strength("securepassword123")
        assert is_valid is True
        assert msg == ""

    def test_password_too_short(self):
        from utils.validation import validate_password_strength

        is_valid, msg = validate_password_strength("short")
        assert is_valid is False
        assert "8 characters" in msg

    def test_empty_password(self):
        from utils.validation import validate_password_strength

        is_valid, msg = validate_password_strength("")
        assert is_valid is False

    def test_minimum_length_password(self):
        from utils.validation import validate_password_strength

        is_valid, msg = validate_password_strength("12345678")
        assert is_valid is True


class TestSanitizeFilename:
    """Tests for the sanitize_filename function."""

    def test_normal_filename(self):
        from utils.validation import sanitize_filename

        assert sanitize_filename("example.com") == "example.com"
        assert sanitize_filename("user@example.com") == "user@example.com"

    def test_removes_path_separators(self):
        from utils.validation import sanitize_filename

        assert "/" not in sanitize_filename("../../../etc/passwd")
        assert "\\" not in sanitize_filename("..\\..\\..\\windows\\system32")

    def test_removes_special_characters(self):
        from utils.validation import sanitize_filename

        result = sanitize_filename("file<>:\"|?*name")
        assert "<" not in result
        assert ">" not in result
        assert ":" not in result
        assert '"' not in result
        assert "|" not in result
        assert "?" not in result
        assert "*" not in result

    def test_limits_length(self):
        from utils.validation import sanitize_filename

        long_name = "a" * 200
        result = sanitize_filename(long_name)
        assert len(result) <= 100

    def test_empty_returns_default(self):
        from utils.validation import sanitize_filename

        assert sanitize_filename("") == "report"
        assert sanitize_filename(None) == "report"

    def test_removes_leading_trailing_dots(self):
        from utils.validation import sanitize_filename

        assert sanitize_filename("...filename...") == "filename"
