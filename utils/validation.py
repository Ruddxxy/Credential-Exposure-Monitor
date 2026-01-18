"""Input validation utilities for security."""

import re


# Email validation regex (RFC 5322 simplified)
EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")

# Domain validation regex
DOMAIN_REGEX = re.compile(r"^[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z]{2,})+$")

# Minimum password length
MIN_PASSWORD_LENGTH = 8


def is_valid_email(email: str) -> bool:
    """
    Validate email format.

    Args:
        email: Email address to validate

    Returns:
        True if email format is valid
    """
    if not email or not isinstance(email, str):
        return False
    return bool(EMAIL_REGEX.match(email.strip()))


def is_valid_domain(domain: str) -> bool:
    """
    Validate domain format.

    Args:
        domain: Domain name to validate

    Returns:
        True if domain format is valid
    """
    if not domain or not isinstance(domain, str):
        return False
    return bool(DOMAIN_REGEX.match(domain.strip()))


def is_valid_scan_target(target: str) -> bool:
    """
    Validate scan target (email or domain).

    Args:
        target: Scan target to validate

    Returns:
        True if target is a valid email or domain
    """
    if not target or not isinstance(target, str):
        return False
    target = target.strip()
    return is_valid_email(target) or is_valid_domain(target)


def validate_password_strength(password: str) -> tuple[bool, str]:
    """
    Validate password meets minimum requirements.

    Args:
        password: Password to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not password:
        return False, "Password is required"

    if len(password) < MIN_PASSWORD_LENGTH:
        return False, f"Password must be at least {MIN_PASSWORD_LENGTH} characters"

    return True, ""


def sanitize_filename(filename: str) -> str:
    """
    Sanitize a string for safe use in filenames.

    Args:
        filename: String to sanitize

    Returns:
        Sanitized string safe for filenames
    """
    if not filename:
        return "report"

    # Remove path separators and other dangerous characters
    unsafe_chars = r'[<>:"/\\|?*\x00-\x1f]'
    sanitized = re.sub(unsafe_chars, "_", filename)

    # Limit length
    sanitized = sanitized[:100]

    # Remove leading/trailing dots and spaces
    sanitized = sanitized.strip(". ")

    return sanitized if sanitized else "report"
