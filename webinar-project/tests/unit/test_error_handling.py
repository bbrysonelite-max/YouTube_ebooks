"""
Unit tests for error handling and retry logic.
Tests robustness and failure recovery across the system.
"""

import pytest
from unittest.mock import Mock, patch
from datetime import datetime, timedelta


class ErrorHandler:
    """Centralized error handling with retry logic."""

    MAX_RETRIES = 3
    RETRY_DELAYS = [5, 15, 60]  # seconds

    @staticmethod
    def is_retryable_error(exception: Exception) -> bool:
        """Determine if error is retryable."""
        retryable_types = [
            'ConnectionError',
            'TimeoutError',
            'TemporaryFailure',
            'RateLimitError'
        ]

        error_name = type(exception).__name__
        return error_name in retryable_types

    @staticmethod
    def calculate_backoff(attempt: int) -> int:
        """Calculate exponential backoff delay."""
        if attempt >= len(ErrorHandler.RETRY_DELAYS):
            return ErrorHandler.RETRY_DELAYS[-1]
        return ErrorHandler.RETRY_DELAYS[attempt]

    @staticmethod
    def should_retry(exception: Exception, attempt: int) -> bool:
        """Determine if operation should be retried."""
        if attempt >= ErrorHandler.MAX_RETRIES:
            return False
        return ErrorHandler.is_retryable_error(exception)

    @staticmethod
    def handle_api_error(status_code: int, response_body: str) -> str:
        """Handle API error responses."""
        error_messages = {
            400: "Invalid request parameters",
            401: "Authentication failed - check API key",
            403: "Access forbidden - insufficient permissions",
            404: "Resource not found",
            429: "Rate limit exceeded - retry after delay",
            500: "Server error - retry operation",
            503: "Service unavailable - temporary issue"
        }

        return error_messages.get(status_code, f"Unknown error: {status_code}")

    @staticmethod
    def log_error(error: Exception, context: dict) -> dict:
        """Log error with context for debugging."""
        return {
            'timestamp': datetime.now().isoformat(),
            'error_type': type(error).__name__,
            'error_message': str(error),
            'context': context,
            'retryable': ErrorHandler.is_retryable_error(error)
        }


# Custom Exception Classes

class TemporaryFailure(Exception):
    """Temporary failure that should be retried."""
    pass


class PermanentFailure(Exception):
    """Permanent failure that should not be retried."""
    pass


class RateLimitError(Exception):
    """API rate limit exceeded."""
    pass


# Test Cases

def test_is_retryable_connection_error():
    """Test that ConnectionError is retryable."""
    error = ConnectionError("Connection lost")

    is_retryable = ErrorHandler.is_retryable_error(error)

    assert is_retryable is True


def test_is_not_retryable_permanent_error():
    """Test that PermanentFailure is not retryable."""
    error = PermanentFailure("Data validation failed")

    is_retryable = ErrorHandler.is_retryable_error(error)

    assert is_retryable is False


def test_calculate_backoff_first_attempt():
    """Test backoff calculation for first retry."""
    delay = ErrorHandler.calculate_backoff(0)

    assert delay == 5  # First retry after 5 seconds


def test_calculate_backoff_exponential():
    """Test backoff increases exponentially."""
    delay1 = ErrorHandler.calculate_backoff(0)
    delay2 = ErrorHandler.calculate_backoff(1)
    delay3 = ErrorHandler.calculate_backoff(2)

    assert delay1 < delay2 < delay3


def test_should_retry_within_limit():
    """Test retry allowed within max attempts."""
    error = TemporaryFailure("Temporary issue")

    should_retry = ErrorHandler.should_retry(error, attempt=1)

    assert should_retry is True


def test_should_not_retry_exceeded_limit():
    """Test retry not allowed after max attempts."""
    error = TemporaryFailure("Temporary issue")

    should_retry = ErrorHandler.should_retry(error, attempt=3)

    assert should_retry is False


def test_handle_api_error_rate_limit():
    """Test handling of rate limit error."""
    message = ErrorHandler.handle_api_error(429, "Rate limit")

    assert "rate limit" in message.lower()
    assert "retry" in message.lower()


def test_handle_api_error_auth_failure():
    """Test handling of authentication error."""
    message = ErrorHandler.handle_api_error(401, "Unauthorized")

    assert "auth" in message.lower() or "api key" in message.lower()


def test_log_error_with_context():
    """Test error logging includes context."""
    error = ValueError("Invalid input")
    context = {
        'video_id': 'abc123',
        'operation': 'transcription',
        'attempt': 1
    }

    log_entry = ErrorHandler.log_error(error, context)

    assert 'timestamp' in log_entry
    assert log_entry['error_type'] == 'ValueError'
    assert log_entry['error_message'] == 'Invalid input'
    assert log_entry['context'] == context
    assert 'retryable' in log_entry


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
