# Type Definitions Documentation

## Overview

This document provides comprehensive documentation for all data types, enums, and data structures used in the Webinar-to-Ebook automation system.

**Location**: `/src/models/types.py`

## Table of Contents

1. [Enums](#enums)
2. [Configuration Classes](#configuration-classes)
3. [Video Data Models](#video-data-models)
4. [Audio & Transcription Models](#audio--transcription-models)
5. [Content Generation Models](#content-generation-models)
6. [PDF Generation Models](#pdf-generation-models)
7. [Email Delivery Models](#email-delivery-models)
8. [Processing Job Models](#processing-job-models)
9. [Error Handling Models](#error-handling-models)
10. [Metrics & Logging Models](#metrics--logging-models)

---

## Enums

### ProcessingStatus

**Purpose**: Track the status of processing jobs

```python
class ProcessingStatus(Enum):
    PENDING = "pending"      # Job not started
    RUNNING = "running"      # Job in progress
    SUCCESS = "success"      # Job completed successfully
    FAILED = "failed"        # Job failed
    RETRYING = "retrying"    # Job being retried after failure
```

### VideoStatus

**Purpose**: Track video processing pipeline stages

```python
class VideoStatus(Enum):
    DISCOVERED = "discovered"              # Found by scraper
    EMAIL_FOUND = "email_found"            # Email extracted
    AUDIO_DOWNLOADED = "audio_downloaded"  # Audio file saved
    TRANSCRIBED = "transcribed"            # Transcript generated
    EBOOK_GENERATED = "ebook_generated"    # Ebook content created
    PDF_RENDERED = "pdf_rendered"          # PDFs generated
    EMAIL_SENT = "email_sent"              # Email delivered
    COMPLETED = "completed"                # Fully processed
    FAILED = "failed"                      # Processing failed
```

### EmailDeliveryStatus

**Purpose**: Track email delivery through SendGrid

```python
class EmailDeliveryStatus(Enum):
    QUEUED = "queued"        # Queued for sending
    SENT = "sent"            # Sent by SendGrid
    DELIVERED = "delivered"  # Delivered to inbox
    OPENED = "opened"        # Recipient opened
    CLICKED = "clicked"      # Recipient clicked link
    BOUNCED = "bounced"      # Email bounced
    FAILED = "failed"        # Delivery failed
```

### ErrorCategory

**Purpose**: Classify errors for recovery strategies

```python
class ErrorCategory(Enum):
    DATA_ERROR = "data_error"              # Invalid/missing data
    API_ERROR = "api_error"                # External API failures
    PROCESSING_ERROR = "processing_error"  # Internal failures
    DELIVERY_ERROR = "delivery_error"      # Email delivery issues
    NETWORK_ERROR = "network_error"        # Network/timeout issues
```

---

## Configuration Classes

### SystemConfig

**Purpose**: Global system configuration loaded from environment

```python
@dataclass
class SystemConfig:
    # API Keys
    claude_api_key: str
    sendgrid_api_key: str
    apify_api_key: Optional[str]
    openai_api_key: Optional[str]

    # Email Configuration
    from_email: str = "bbryson@me.com"
    from_name: str = "Brent"
    contact_email: str = "bbryson@me.com"

    # Processing Configuration
    batch_size: int = 10
    max_concurrent_jobs: int = 5
    retry_attempts: int = 3
    retry_delay_seconds: int = 60

    # Quality Thresholds
    min_transcript_length: int = 100
    min_duration_seconds: int = 1200  # 20 min
    max_duration_seconds: int = 7200  # 120 min
    min_quality_score: float = 60.0

    # Rate Limiting
    emails_per_hour: int = 100
    api_calls_per_minute: int = 10

    # File Paths
    output_dir: Path
    temp_dir: Path
    log_dir: Path
```

**Usage Example**:
```python
from pathlib import Path
import os

config = SystemConfig(
    claude_api_key=os.getenv('CLAUDE_API_KEY'),
    sendgrid_api_key=os.getenv('SENDGRID_API_KEY'),
    output_dir=Path('output'),
    temp_dir=Path('/tmp/webinar_automation'),
    log_dir=Path('output/logs')
)
```

### TranscriptionConfig

**Purpose**: Configure AI transcription service

```python
@dataclass
class TranscriptionConfig:
    service: str = "openai_whisper"
    model: str = "whisper-1"
    language: Optional[str] = None
    temperature: float = 0.0

    # Audio preprocessing
    sample_rate: int = 16000
    channels: int = 1  # Mono
    bitrate: str = "128k"
    format: str = "mp3"
```

### ContentGenerationConfig

**Purpose**: Configure Claude AI content generation

```python
@dataclass
class ContentGenerationConfig:
    model: str = "claude-3-5-sonnet-20241022"
    max_tokens: int = 4000
    temperature: float = 0.7

    ebook_min_pages: int = 10
    ebook_max_tokens: int = 4000

    guide_insights_count: int = 10
    guide_max_tokens: int = 2000
```

### PDFRenderConfig

**Purpose**: Configure PDF rendering with WeasyPrint

```python
@dataclass
class PDFRenderConfig:
    font_family: str = "Arial, sans-serif"
    base_font_size: str = "12pt"
    line_height: float = 1.6
    margin: str = "40px"

    primary_color: str = "#2c3e50"
    secondary_color: str = "#34495e"
    accent_color: str = "#3498db"

    dpi: int = 300
    optimize: bool = True
```

---

## Video Data Models

### VideoMetadata

**Purpose**: Raw video metadata from YouTube scraping

```python
@dataclass
class VideoMetadata:
    video_id: str
    url: str
    title: str
    channel_name: str
    channel_url: str
    duration_seconds: int
    description: str
    view_count: int
    upload_date: datetime

    tags: List[str] = field(default_factory=list)
    category: Optional[str] = None
    language: Optional[str] = None
```

### ExtractedEmail

**Purpose**: Email with confidence scoring and validation

```python
@dataclass
class ExtractedEmail:
    email: str
    source: str  # description, about_page, manual
    confidence: float  # 0.0 to 1.0
    extraction_method: str  # regex, scraping, api
    validation_status: str  # valid, invalid, unknown

    def is_valid(self) -> bool:
        """Validates email passes quality checks"""
```

### VideoRecord

**Purpose**: Complete video record with processing metadata

```python
@dataclass
class VideoRecord:
    # Core identifiers
    id: str  # UUID
    video_id: str
    url: str

    # Metadata
    title: str
    channel_name: str
    channel_url: str
    duration_seconds: int
    description: str
    view_count: int
    upload_date: datetime

    # Email
    extracted_email: Optional[ExtractedEmail]

    # Processing
    status: VideoStatus
    quality_score: float

    # Timestamps
    created_at: datetime
    updated_at: datetime

    # Error tracking
    processing_attempts: int
    last_error: Optional[str]

    # Methods
    def has_valid_email(self) -> bool: ...
    def is_processable(self) -> bool: ...
```

---

## Audio & Transcription Models

### AudioFile

**Purpose**: Downloaded audio file metadata

```python
@dataclass
class AudioFile:
    video_id: str
    file_path: Path
    file_size_bytes: int
    duration_seconds: float
    format: str  # mp3, m4a, wav
    sample_rate: int
    channels: int
    bitrate: str
    created_at: datetime

    def get_size_mb(self) -> float: ...
    def is_valid(self) -> bool: ...
```

### TranscriptionSegment

**Purpose**: Single transcribed audio segment

```python
@dataclass
class TranscriptionSegment:
    start_time: float  # seconds
    end_time: float
    text: str
    confidence: Optional[float]
```

### TranscriptionResult

**Purpose**: Complete transcription with quality metrics

```python
@dataclass
class TranscriptionResult:
    video_id: str
    transcript_text: str
    segments: List[TranscriptionSegment]

    language: str
    duration_seconds: float
    word_count: int
    average_confidence: Optional[float]

    service: str
    model: str
    created_at: datetime

    def get_text_length(self) -> int: ...
    def is_sufficient(self) -> bool: ...
```

---

## Content Generation Models

### EbookContent

**Purpose**: Generated ebook content from Claude

```python
@dataclass
class EbookContent:
    video_id: str
    video_title: str
    markdown_content: str

    word_count: int
    estimated_pages: int

    model_used: str
    tokens_used: int
    generation_time_seconds: float
    created_at: datetime
```

### GuideContent

**Purpose**: Generated Top 10 Insights guide

```python
@dataclass
class GuideContent:
    video_id: str
    video_title: str
    markdown_content: str
    insights: List[Dict[str, str]]

    word_count: int
    model_used: str
    tokens_used: int
    generation_time_seconds: float
    created_at: datetime
```

### GeneratedContent

**Purpose**: Container for both ebook and guide

```python
@dataclass
class GeneratedContent:
    video_id: str
    ebook: EbookContent
    guide: GuideContent

    total_tokens_used: int
    total_cost_usd: float
```

---

## PDF Generation Models

### PDFFile

**Purpose**: Generated PDF file metadata

```python
@dataclass
class PDFFile:
    video_id: str
    file_path: Path
    file_type: str  # ebook, guide

    file_size_bytes: int
    page_count: int
    generation_time_seconds: float
    renderer: str
    created_at: datetime

    def get_size_mb(self) -> float: ...
    def is_valid(self) -> bool: ...
```

### GeneratedPDFs

**Purpose**: Container for both PDF files

```python
@dataclass
class GeneratedPDFs:
    video_id: str
    ebook_pdf: PDFFile
    guide_pdf: PDFFile

    def total_size_mb(self) -> float: ...
    def both_valid(self) -> bool: ...
```

---

## Email Delivery Models

### EmailAttachment

**Purpose**: Email attachment with base64 content

```python
@dataclass
class EmailAttachment:
    filename: str
    content_base64: str
    content_type: str
    size_bytes: int
    disposition: str = "attachment"
```

### EmailMessage

**Purpose**: Complete email message for SendGrid

```python
@dataclass
class EmailMessage:
    to_email: str
    subject: str
    html_content: str
    attachments: List[EmailAttachment]

    from_email: str
    from_name: Optional[str]
    reply_to: Optional[str]

    video_id: str
    video_title: str
```

### EmailDeliveryResult

**Purpose**: Email delivery tracking

```python
@dataclass
class EmailDeliveryResult:
    delivery_id: str
    job_id: str
    video_id: str
    recipient_email: str
    subject: str
    sent_at: datetime

    sendgrid_message_id: Optional[str]
    status: EmailDeliveryStatus

    opened: bool
    clicked: bool
    bounced: bool
    bounce_reason: Optional[str]

    attachment_count: int
    total_attachment_size_bytes: int

    error_message: Optional[str]
    retry_count: int
```

---

## Processing Job Models

### ProcessingStep

**Purpose**: Individual processing step status

```python
@dataclass
class ProcessingStep:
    step_name: str
    status: ProcessingStatus
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    error_message: Optional[str]

    def duration_seconds(self) -> Optional[float]: ...
```

### ProcessingJob

**Purpose**: Complete processing job for one video

```python
@dataclass
class ProcessingJob:
    job_id: str
    video_id: str
    video_record: VideoRecord

    status: ProcessingStatus
    steps: Dict[str, ProcessingStep]

    started_at: Optional[datetime]
    completed_at: Optional[datetime]

    # Artifacts
    audio_file: Optional[AudioFile]
    transcription: Optional[TranscriptionResult]
    content: Optional[GeneratedContent]
    pdfs: Optional[GeneratedPDFs]
    email_delivery: Optional[EmailDeliveryResult]

    # Error tracking
    error_category: Optional[ErrorCategory]
    error_message: Optional[str]
    retry_count: int

    created_at: datetime
    updated_at: datetime

    def total_duration_seconds(self) -> Optional[float]: ...
    def get_step(self, step_name: str) -> Optional[ProcessingStep]: ...
    def is_complete(self) -> bool: ...
```

### BatchJob

**Purpose**: Batch processing for multiple videos

```python
@dataclass
class BatchJob:
    batch_id: str
    name: str
    video_ids: List[str]
    total_videos: int

    completed_videos: int
    failed_videos: int
    jobs: List[ProcessingJob]

    status: ProcessingStatus
    started_at: Optional[datetime]
    completed_at: Optional[datetime]

    total_cost_usd: float
    total_tokens_used: int
    created_at: datetime

    def success_rate(self) -> float: ...
```

---

## Error Handling Models

### ProcessingError

**Purpose**: Detailed error information for debugging

```python
@dataclass
class ProcessingError:
    error_id: str
    job_id: str
    video_id: str

    category: ErrorCategory
    message: str
    stack_trace: Optional[str]

    step_name: str
    retry_count: int

    is_recoverable: bool
    recovery_strategy: Optional[str]
    created_at: datetime
```

---

## Metrics & Logging Models

### SystemMetrics

**Purpose**: System-wide performance metrics

```python
@dataclass
class SystemMetrics:
    total_videos_processed: int
    total_videos_failed: int
    total_emails_sent: int
    total_emails_delivered: int

    total_transcription_cost: float
    total_generation_cost: float
    total_cost: float

    total_tokens_used: int

    average_processing_time_seconds: float
    total_processing_time_seconds: float

    overall_success_rate: float
    email_delivery_rate: float

    last_updated: datetime
```

### LogEntry

**Purpose**: Structured logging entry

```python
@dataclass
class LogEntry:
    timestamp: datetime
    level: str  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    component: str
    message: str

    video_id: Optional[str]
    job_id: Optional[str]
    error_category: Optional[ErrorCategory]

    metadata: Dict[str, Any]
```

---

## Usage Examples

### Creating a Video Record

```python
from src.models import VideoRecord, ExtractedEmail, VideoStatus
from datetime import datetime
import uuid

email = ExtractedEmail(
    email="contact@example.com",
    source="description",
    confidence=0.9,
    extraction_method="regex",
    validation_status="valid"
)

video = VideoRecord(
    id=str(uuid.uuid4()),
    video_id="dQw4w9WgXcQ",
    url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    title="Marketing Webinar 2025",
    channel_name="Marketing Experts",
    channel_url="https://www.youtube.com/channel/...",
    duration_seconds=3600,
    description="Full webinar...",
    view_count=10000,
    upload_date=datetime.now(),
    extracted_email=email,
    status=VideoStatus.DISCOVERED,
    quality_score=85.0
)

# Check if processable
if video.is_processable():
    print(f"Ready to process: {video.title}")
```

### Creating a Processing Job

```python
from src.models import ProcessingJob, ProcessingStatus, ProcessingStep
import uuid

job = ProcessingJob(
    job_id=str(uuid.uuid4()),
    video_id=video.video_id,
    video_record=video,
    status=ProcessingStatus.PENDING
)

# Add steps
job.steps = {
    "audio_download": ProcessingStep("audio_download", ProcessingStatus.PENDING),
    "transcription": ProcessingStep("transcription", ProcessingStatus.PENDING),
    "content_generation": ProcessingStep("content_generation", ProcessingStatus.PENDING),
    "pdf_rendering": ProcessingStep("pdf_rendering", ProcessingStatus.PENDING),
    "email_delivery": ProcessingStep("email_delivery", ProcessingStatus.PENDING),
}
```

---

## Type Validation

All dataclasses include validation methods:

```python
# AudioFile validation
audio = AudioFile(...)
if audio.is_valid():
    print(f"Audio file size: {audio.get_size_mb():.2f} MB")

# TranscriptionResult validation
transcript = TranscriptionResult(...)
if transcript.is_sufficient():
    print(f"Transcript has {transcript.word_count} words")

# VideoRecord validation
if video.has_valid_email() and video.is_processable():
    # Process this video
    pass

# PDFFile validation
pdf = PDFFile(...)
if pdf.is_valid():
    print(f"PDF size: {pdf.get_size_mb():.2f} MB")
```

---

## Import Guide

```python
# Import specific types
from src.models import VideoRecord, ProcessingJob, SystemConfig

# Import enums
from src.models import ProcessingStatus, VideoStatus, EmailDeliveryStatus

# Import all
from src.models import *
```

---

## Next Steps

1. **Write Tests**: Create unit tests for each dataclass
2. **Implement Services**: Build services that use these types
3. **Add Serialization**: Add JSON serialization for API responses
4. **Database Models**: Convert to SQLAlchemy models if needed
