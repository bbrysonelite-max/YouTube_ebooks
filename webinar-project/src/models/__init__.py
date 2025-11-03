"""
Webinar-to-Ebook System - Data Models

Export all type definitions for easy importing.
"""

from .types import (
    # Enums
    ProcessingStatus,
    VideoStatus,
    EmailDeliveryStatus,
    ErrorCategory,

    # Configuration
    SystemConfig,
    TranscriptionConfig,
    ContentGenerationConfig,
    PDFRenderConfig,

    # Video Models
    VideoMetadata,
    ExtractedEmail,
    VideoRecord,

    # Audio & Transcription
    AudioFile,
    TranscriptionSegment,
    TranscriptionResult,

    # Content Generation
    EbookContent,
    GuideContent,
    GeneratedContent,

    # PDF Generation
    PDFFile,
    GeneratedPDFs,

    # Email Delivery
    EmailAttachment,
    EmailMessage,
    EmailDeliveryResult,

    # Processing Jobs
    ProcessingStep,
    ProcessingJob,
    BatchJob,

    # Error Handling
    ProcessingError,

    # Metrics & Logging
    SystemMetrics,
    LogEntry,
)

__all__ = [
    # Enums
    "ProcessingStatus",
    "VideoStatus",
    "EmailDeliveryStatus",
    "ErrorCategory",

    # Configuration
    "SystemConfig",
    "TranscriptionConfig",
    "ContentGenerationConfig",
    "PDFRenderConfig",

    # Video Models
    "VideoMetadata",
    "ExtractedEmail",
    "VideoRecord",

    # Audio & Transcription
    "AudioFile",
    "TranscriptionSegment",
    "TranscriptionResult",

    # Content Generation
    "EbookContent",
    "GuideContent",
    "GeneratedContent",

    # PDF Generation
    "PDFFile",
    "GeneratedPDFs",

    # Email Delivery
    "EmailAttachment",
    "EmailMessage",
    "EmailDeliveryResult",

    # Processing Jobs
    "ProcessingStep",
    "ProcessingJob",
    "BatchJob",

    # Error Handling
    "ProcessingError",

    # Metrics & Logging
    "SystemMetrics",
    "LogEntry",
]
