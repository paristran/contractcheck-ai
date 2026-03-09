"""
Utility functions and helpers
"""

# File utilities
def generate_file_hash(content: bytes) -> str:
    """Generate SHA-256 hash of file content"""
    import hashlib
    return hashlib.sha256(content).hexdigest()


def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format"""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.1f} MB"


def validate_email(email: str) -> bool:
    """Basic email validation"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def generate_share_token() -> str:
    """Generate a secure share token"""
    import secrets
    return secrets.token_urlsafe(32)


def parse_aus_date(date_str: str):
    """Parse Australian date format (DD/MM/YYYY)"""
    from datetime import datetime
    try:
        return datetime.strptime(date_str, "%d/%m/%Y")
    except ValueError:
        return None


def format_currency(amount: float, currency: str = "AUD") -> str:
    """Format currency amount"""
    return f"${amount:,.2f} {currency}"


def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe storage"""
    import re
    # Remove path separators and special characters
    filename = re.sub(r'[^\w\s\-\.]', '', filename)
    # Replace spaces with underscores
    filename = re.sub(r'\s+', '_', filename)
    return filename


# Export retry utilities
from app.utils.retry import (
    LLMError,
    ParsingError,
    NetworkError,
    RetryableError,
    should_retry,
    classify_exception,
    calculate_backoff,
    log_retry_attempt,
    log_retry_exhausted,
    RETRY_DELAYS,
)

__all__ = [
    # File utilities
    "generate_file_hash",
    "format_file_size",
    "validate_email",
    "generate_share_token",
    "parse_aus_date",
    "format_currency",
    "sanitize_filename",
    # Retry utilities
    "LLMError",
    "ParsingError",
    "NetworkError",
    "RetryableError",
    "should_retry",
    "classify_exception",
    "calculate_backoff",
    "log_retry_attempt",
    "log_retry_exhausted",
    "RETRY_DELAYS",
]
