"""
Retry utilities with exponential backoff for Celery tasks
"""
from functools import wraps
from typing import Callable, List, Type, Any
import asyncio
from app.core.logging import get_logger

logger = get_logger(__name__)

# Exponential backoff delays: 1s, 5s, 15s (total 3 retries)
RETRY_DELAYS = [1, 5, 15]


class RetryableError(Exception):
    """Base class for errors that should trigger a retry"""
    pass


class LLMError(RetryableError):
    """Error from LLM API calls (OpenAI, Claude, etc.)"""
    pass


class ParsingError(RetryableError):
    """Error from document parsing (LlamaParse, etc.)"""
    pass


class NetworkError(RetryableError):
    """Error from network operations (S3, API calls, etc.)"""
    pass


def calculate_backoff(retry_count: int) -> int:
    """
    Calculate exponential backoff delay based on retry count.
    
    Retry Policy:
    - Retry 1: 1 second
    - Retry 2: 5 seconds  
    - Retry 3: 15 seconds
    
    Args:
        retry_count: Current retry attempt (0-indexed)
    
    Returns:
        Delay in seconds
    """
    if retry_count < len(RETRY_DELAYS):
        return RETRY_DELAYS[retry_count]
    return RETRY_DELAYS[-1]  # Use last delay for additional retries


def get_retry_exception_classes() -> List[Type[Exception]]:
    """
    Get list of exception classes that should trigger retry.
    """
    return [
        LLMError,
        ParsingError,
        NetworkError,
        # Also catch common retryable exceptions
        ConnectionError,
        TimeoutError,
    ]


def classify_exception(exc: Exception) -> str:
    """
    Classify an exception to determine if it's retryable.
    
    Returns:
        'llm' for LLM errors
        'parsing' for parsing errors
        'network' for network errors
        'unknown' for other errors
    """
    exc_str = str(exc).lower()
    exc_type = type(exc).__name__.lower()
    
    # LLM-related errors
    llm_indicators = [
        'openai', 'anthropic', 'claude', 'gpt', 
        'rate limit', 'api key', 'model', 'token',
        'context length', 'invalid_request', 'overloaded'
    ]
    if isinstance(exc, LLMError) or any(ind in exc_str for ind in llm_indicators):
        return 'llm'
    
    # Parsing-related errors
    parsing_indicators = [
        'llamaparse', 'pdf', 'parse', 'extract',
        'document', 'page', 'text extraction'
    ]
    if isinstance(exc, ParsingError) or any(ind in exc_str for ind in parsing_indicators):
        return 'parsing'
    
    # Network-related errors
    network_indicators = [
        'connection', 'timeout', 'network', 'dns',
        'socket', 'refused', 'unreachable', 's3',
        'aws', 'boto'
    ]
    if isinstance(exc, (NetworkError, ConnectionError, TimeoutError)) or \
       any(ind in exc_str for ind in network_indicators) or \
       any(ind in exc_type for ind in network_indicators):
        return 'network'
    
    return 'unknown'


def should_retry(exc: Exception, retry_count: int, max_retries: int = 3) -> bool:
    """
    Determine if an exception should trigger a retry.
    
    Args:
        exc: The exception that occurred
        retry_count: Current number of retries
        max_retries: Maximum allowed retries
    
    Returns:
        True if should retry, False otherwise
    """
    if retry_count >= max_retries:
        logger.warning(
            "max_retries_exceeded",
            retry_count=retry_count,
            max_retries=max_retries,
            error=str(exc),
        )
        return False
    
    # Always retry our custom retryable errors
    if isinstance(exc, (LLMError, ParsingError, NetworkError)):
        return True
    
    # Retry connection and timeout errors
    if isinstance(exc, (ConnectionError, TimeoutError)):
        return True
    
    # Check for rate limiting (common with APIs)
    exc_str = str(exc).lower()
    if 'rate limit' in exc_str or '429' in exc_str:
        return True
    
    # Check for temporary failures
    if '503' in exc_str or '502' in exc_str or 'temporary' in exc_str:
        return True
    
    return False


def log_retry_attempt(
    task_name: str,
    contract_id: str,
    retry_count: int,
    exc: Exception,
    delay: int,
):
    """
    Log a retry attempt with structured information.
    """
    error_type = classify_exception(exc)
    
    logger.warning(
        "task_retry_attempt",
        task_name=task_name,
        contract_id=contract_id,
        retry_count=retry_count + 1,
        max_retries=3,
        delay_seconds=delay,
        error_type=error_type,
        error_message=str(exc)[:200],
    )


def log_retry_exhausted(
    task_name: str,
    contract_id: str,
    total_retries: int,
    exc: Exception,
):
    """
    Log when all retry attempts have been exhausted.
    """
    error_type = classify_exception(exc)
    
    logger.error(
        "task_retry_exhausted",
        task_name=task_name,
        contract_id=contract_id,
        total_retries=total_retries,
        error_type=error_type,
        error_message=str(exc),
    )
