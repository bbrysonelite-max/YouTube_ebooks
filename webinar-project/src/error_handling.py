#!/usr/bin/env python3
"""
Error Handling and Retry Logic Module
Provides centralized error handling with exponential backoff and retry strategies.
"""

import logging
from datetime import datetime
from typing import Optional, Dict, Any
from src.models.types import ProcessingError, ErrorCategory


# ============================================================================
# CUSTOM EXCEPTION CLASSES
# ============================================================================

class TemporaryFailure(Exception):
    """Temporary failure that should be retried."""
    pass


class PermanentFailure(Exception):
    """Permanent failure that should not be retried."""
    pass


class RateLimitError(Exception):
    """API rate limit exceeded."""
    pass


# ============================================================================
# ERROR HANDLER CLASS
# ============================================================================

class ErrorHandler:
    """
    Centralized error handling with retry logic.

    Provides intelligent error classification, exponential backoff,
    and comprehensive error logging for production environments.
    """

    # Constants
    MAX_RETRIES = 3
    RETRY_DELAYS = [5, 15, 60]  # Exponential backoff: 5s, 15s, 60s

    def __init__(self, logger: Optional[logging.Logger] = None):
        """
        Initialize error handler with optional logger.

        Args:
            logger: Optional logger instance. If None, creates default logger.
        """
        self.logger = logger or self._create_default_logger()
        self._error_stats: Dict[str, int] = {}

    @staticmethod
    def _create_default_logger() -> logging.Logger:
        """Create default logger with standard configuration."""
        logger = logging.getLogger('ErrorHandler')
        logger.setLevel(logging.INFO)

        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)

        return logger

    @staticmethod
    def is_retryable_error(exception: Exception) -> bool:
        """
        Determine if an error should be retried.

        Args:
            exception: The exception to classify

        Returns:
            True if error is retryable, False otherwise
        """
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
        """
        Calculate exponential backoff delay in seconds.

        Uses predefined delays: 5s, 15s, 60s
        Returns maximum delay for attempts beyond defined range.

        Args:
            attempt: The retry attempt number (0-indexed)

        Returns:
            Delay in seconds before next retry
        """
        if attempt >= len(ErrorHandler.RETRY_DELAYS):
            return ErrorHandler.RETRY_DELAYS[-1]
        return ErrorHandler.RETRY_DELAYS[attempt]

    @staticmethod
    def should_retry(error: Exception, attempt: int) -> bool:
        """
        Determine if operation should be retried.

        Considers both error type and retry attempt count.

        Args:
            error: The exception that occurred
            attempt: Current retry attempt number (0-indexed)

        Returns:
            True if operation should be retried, False otherwise
        """
        if attempt >= ErrorHandler.MAX_RETRIES:
            return False
        return ErrorHandler.is_retryable_error(error)

    @staticmethod
    def handle_api_error(status_code: int, response_body: str = "") -> str:
        """
        Handle API error responses with user-friendly messages.

        Args:
            status_code: HTTP status code
            response_body: Optional response body for additional context

        Returns:
            User-friendly error message
        """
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

    def log_error_with_context(
        self,
        error: Exception,
        context: Dict[str, Any]
    ) -> None:
        """
        Log error with full context for debugging.

        Args:
            error: The exception that occurred
            context: Dictionary with contextual information (video_id, operation, etc.)
        """
        log_entry = self._create_log_entry(error, context)

        # Log at appropriate level based on error type
        if self.is_retryable_error(error):
            self.logger.warning(
                f"Retryable error occurred: {log_entry['error_message']}",
                extra={'context': log_entry}
            )
        else:
            self.logger.error(
                f"Permanent error occurred: {log_entry['error_message']}",
                extra={'context': log_entry}
            )

        # Update error statistics
        error_type = log_entry['error_type']
        self._error_stats[error_type] = self._error_stats.get(error_type, 0) + 1

    @staticmethod
    def log_error(error: Exception, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create structured log entry for error.

        Static method for compatibility with tests and external usage.

        Args:
            error: The exception that occurred
            context: Dictionary with contextual information

        Returns:
            Structured log entry dictionary
        """
        return ErrorHandler._create_log_entry(error, context)

    @staticmethod
    def _create_log_entry(error: Exception, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Internal method to create structured log entry.

        Args:
            error: The exception that occurred
            context: Dictionary with contextual information

        Returns:
            Structured log entry dictionary
        """
        return {
            'timestamp': datetime.now().isoformat(),
            'error_type': type(error).__name__,
            'error_message': str(error),
            'context': context,
            'retryable': ErrorHandler.is_retryable_error(error)
        }

    def categorize_error(self, error: Exception) -> ErrorCategory:
        """
        Categorize error for recovery strategy selection.

        Args:
            error: The exception to categorize

        Returns:
            ErrorCategory enum value
        """
        error_name = type(error).__name__

        # Network-related errors
        if error_name in ['ConnectionError', 'TimeoutError']:
            return ErrorCategory.NETWORK_ERROR

        # API-related errors
        if error_name in ['RateLimitError', 'HTTPError']:
            return ErrorCategory.API_ERROR

        # Data validation errors
        if error_name in ['ValueError', 'TypeError', 'ValidationError']:
            return ErrorCategory.DATA_ERROR

        # Processing errors
        if error_name in ['TemporaryFailure', 'ProcessingException']:
            return ErrorCategory.PROCESSING_ERROR

        # Default to processing error for unknown types
        return ErrorCategory.PROCESSING_ERROR

    def create_processing_error(
        self,
        error: Exception,
        job_id: str,
        video_id: str,
        step_name: str,
        retry_count: int,
        error_id: Optional[str] = None
    ) -> ProcessingError:
        """
        Create a ProcessingError dataclass instance.

        Args:
            error: The exception that occurred
            job_id: Processing job identifier
            video_id: Video identifier
            step_name: Name of the processing step
            retry_count: Number of retry attempts
            error_id: Optional error ID (generates UUID if not provided)

        Returns:
            ProcessingError instance with full error details
        """
        import uuid

        category = self.categorize_error(error)
        is_recoverable = self.is_retryable_error(error)

        # Determine recovery strategy
        recovery_strategy = None
        if is_recoverable:
            if category == ErrorCategory.NETWORK_ERROR:
                recovery_strategy = "exponential_backoff"
            elif category == ErrorCategory.API_ERROR:
                recovery_strategy = "rate_limit_backoff"
            else:
                recovery_strategy = "simple_retry"

        return ProcessingError(
            error_id=error_id or str(uuid.uuid4()),
            job_id=job_id,
            video_id=video_id,
            category=category,
            message=str(error),
            step_name=step_name,
            retry_count=retry_count,
            stack_trace=self._get_stack_trace(error),
            is_recoverable=is_recoverable,
            recovery_strategy=recovery_strategy
        )

    @staticmethod
    def _get_stack_trace(error: Exception) -> Optional[str]:
        """
        Extract stack trace from exception.

        Args:
            error: The exception

        Returns:
            Stack trace as string, or None if not available
        """
        import traceback
        try:
            return ''.join(traceback.format_exception(
                type(error), error, error.__traceback__
            ))
        except Exception:
            return None

    def get_error_statistics(self) -> Dict[str, int]:
        """
        Get error statistics for monitoring.

        Returns:
            Dictionary mapping error types to occurrence counts
        """
        return self._error_stats.copy()

    def reset_statistics(self) -> None:
        """Reset error statistics."""
        self._error_stats.clear()


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def with_retry(
    func,
    *args,
    max_retries: int = ErrorHandler.MAX_RETRIES,
    error_handler: Optional[ErrorHandler] = None,
    context: Optional[Dict[str, Any]] = None,
    **kwargs
):
    """
    Execute function with automatic retry logic.

    Args:
        func: Function to execute
        *args: Positional arguments for function
        max_retries: Maximum retry attempts
        error_handler: Optional ErrorHandler instance
        context: Optional context for error logging
        **kwargs: Keyword arguments for function

    Returns:
        Function result

    Raises:
        Last exception if all retries exhausted
    """
    handler = error_handler or ErrorHandler()
    ctx = context or {}

    last_error = None
    for attempt in range(max_retries + 1):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            last_error = e

            if not handler.should_retry(e, attempt):
                # Log final failure
                ctx['final_attempt'] = True
                handler.log_error_with_context(e, ctx)
                raise

            # Log retry attempt
            delay = handler.calculate_backoff(attempt)
            ctx.update({
                'attempt': attempt + 1,
                'next_retry_delay': delay
            })
            handler.log_error_with_context(e, ctx)

            # Wait before retry
            import time
            time.sleep(delay)

    # Should never reach here, but raise last error if we do
    if last_error:
        raise last_error


# ============================================================================
# MODULE EXPORTS
# ============================================================================

__all__ = [
    'ErrorHandler',
    'TemporaryFailure',
    'PermanentFailure',
    'RateLimitError',
    'with_retry',
]
