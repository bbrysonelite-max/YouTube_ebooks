#!/usr/bin/env python3
"""
Webinar-to-Ebook System - Core Type Definitions
All data structures, enums, and type hints for the entire system.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any
from pathlib import Path


# ============================================================================
# ENUMS - Status Types and Categories
# ============================================================================

class ProcessingStatus(Enum):
    """Status of a processing job"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    RETRYING = "retrying"


class VideoStatus(Enum):
    """Status of a video record"""
    DISCOVERED = "discovered"
    EMAIL_FOUND = "email_found"
    AUDIO_DOWNLOADED = "audio_downloaded"
    TRANSCRIBED = "transcribed"
    EBOOK_GENERATED = "ebook_generated"
    PDF_RENDERED = "pdf_rendered"
    EMAIL_SENT = "email_sent"
    COMPLETED = "completed"
    FAILED = "failed"


class EmailDeliveryStatus(Enum):
    """Email delivery status from SendGrid"""
    QUEUED = "queued"
    SENT = "sent"
    DELIVERED = "delivered"
    OPENED = "opened"
    CLICKED = "clicked"
    BOUNCED = "bounced"
    FAILED = "failed"


class ErrorCategory(Enum):
    """Error classification for recovery strategies"""
    DATA_ERROR = "data_error"          # Invalid/missing data
    API_ERROR = "api_error"            # External API failures
    PROCESSING_ERROR = "processing_error"  # Internal processing failures
    DELIVERY_ERROR = "delivery_error"  # Email delivery failures
    NETWORK_ERROR = "network_error"    # Network/timeout issues


# ============================================================================
# CONFIGURATION CLASSES
# ============================================================================

@dataclass
class SystemConfig:
    """Global system configuration"""
    # API Keys
    claude_api_key: str
    sendgrid_api_key: str
    apify_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None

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
    min_duration_seconds: int = 1200  # 20 minutes
    max_duration_seconds: int = 7200  # 120 minutes
    min_quality_score: float = 60.0

    # Rate Limiting
    emails_per_hour: int = 100
    api_calls_per_minute: int = 10

    # File Paths
    output_dir: Path = field(default_factory=lambda: Path("output"))
    temp_dir: Path = field(default_factory=lambda: Path("/tmp/webinar_automation"))
    log_dir: Path = field(default_factory=lambda: Path("output/logs"))


@dataclass
class TranscriptionConfig:
    """Configuration for AI transcription services"""
    service: str = "openai_whisper"  # openai_whisper, assemblyai, google
    model: str = "whisper-1"
    language: Optional[str] = None  # Auto-detect if None
    temperature: float = 0.0

    # Audio preprocessing
    sample_rate: int = 16000  # Hz
    channels: int = 1  # Mono
    bitrate: str = "128k"
    format: str = "mp3"


@dataclass
class ContentGenerationConfig:
    """Configuration for Claude AI content generation"""
    model: str = "claude-3-5-sonnet-20241022"
    max_tokens: int = 4000
    temperature: float = 0.7

    # Ebook configuration
    ebook_min_pages: int = 10
    ebook_max_tokens: int = 4000

    # Guide configuration
    guide_insights_count: int = 10
    guide_max_tokens: int = 2000


@dataclass
class PDFRenderConfig:
    """Configuration for PDF rendering"""
    font_family: str = "Arial, sans-serif"
    base_font_size: str = "12pt"
    line_height: float = 1.6
    margin: str = "40px"

    # Colors
    primary_color: str = "#2c3e50"
    secondary_color: str = "#34495e"
    accent_color: str = "#3498db"

    # Quality
    dpi: int = 300
    optimize: bool = True


# ============================================================================
# VIDEO DATA MODELS
# ============================================================================

@dataclass
class VideoMetadata:
    """Raw video metadata from scraping"""
    video_id: str
    url: str
    title: str
    channel_name: str
    channel_url: str
    duration_seconds: int
    description: str
    view_count: int
    upload_date: datetime

    # Optional enrichment data
    tags: List[str] = field(default_factory=list)
    category: Optional[str] = None
    language: Optional[str] = None


@dataclass
class ExtractedEmail:
    """Extracted email with confidence scoring"""
    email: str
    source: str  # description, about_page, manual
    confidence: float  # 0.0 to 1.0
    extraction_method: str  # regex, scraping, api
    validation_status: str  # valid, invalid, unknown

    def is_valid(self) -> bool:
        """Check if email passes basic validation"""
        return (
            self.validation_status == "valid" and
            self.confidence >= 0.5 and
            not any(word in self.email.lower() for word in ['noreply', 'no-reply', 'donotreply'])
        )


@dataclass
class VideoRecord:
    """Complete video record with all processing metadata"""
    # Core identifiers
    id: str  # UUID
    video_id: str  # YouTube ID
    url: str

    # Basic metadata
    title: str
    channel_name: str
    channel_url: str
    duration_seconds: int
    description: str
    view_count: int
    upload_date: datetime

    # Email data
    extracted_email: Optional[ExtractedEmail] = None

    # Processing status
    status: VideoStatus = VideoStatus.DISCOVERED
    quality_score: float = 0.0

    # Timestamps
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    # Processing metadata
    processing_attempts: int = 0
    last_error: Optional[str] = None

    def has_valid_email(self) -> bool:
        """Check if video has a valid email"""
        return self.extracted_email is not None and self.extracted_email.is_valid()

    def is_processable(self) -> bool:
        """Check if video meets minimum requirements for processing"""
        return (
            self.has_valid_email() and
            self.duration_seconds >= 1200 and
            self.duration_seconds <= 7200 and
            self.quality_score >= 60.0
        )


# ============================================================================
# AUDIO & TRANSCRIPTION MODELS
# ============================================================================

@dataclass
class AudioFile:
    """Downloaded audio file metadata"""
    video_id: str
    file_path: Path
    file_size_bytes: int
    duration_seconds: float
    format: str  # mp3, m4a, wav
    sample_rate: int
    channels: int
    bitrate: str

    created_at: datetime = field(default_factory=datetime.now)

    def get_size_mb(self) -> float:
        """Get file size in MB"""
        return self.file_size_bytes / (1024 * 1024)

    def is_valid(self) -> bool:
        """Validate audio file exists and has reasonable size"""
        return (
            self.file_path.exists() and
            self.file_size_bytes > 0 and
            self.duration_seconds > 0
        )


@dataclass
class TranscriptionSegment:
    """Single segment of transcribed audio"""
    start_time: float  # seconds
    end_time: float    # seconds
    text: str
    confidence: Optional[float] = None


@dataclass
class TranscriptionResult:
    """Complete transcription of audio"""
    video_id: str
    transcript_text: str
    segments: List[TranscriptionSegment]

    # Metadata
    language: str
    duration_seconds: float
    word_count: int

    # Service info (non-default fields must come before default fields)
    service: str  # openai_whisper, assemblyai, etc.
    model: str

    # Quality metrics
    average_confidence: Optional[float] = None

    created_at: datetime = field(default_factory=datetime.now)

    def get_text_length(self) -> int:
        """Get total character count"""
        return len(self.transcript_text)

    def is_sufficient(self) -> bool:
        """Check if transcript is long enough for ebook generation"""
        return self.word_count >= 1000 and len(self.segments) >= 100


# ============================================================================
# CONTENT GENERATION MODELS
# ============================================================================

@dataclass
class EbookContent:
    """Generated ebook content"""
    video_id: str
    video_title: str

    # Content sections
    markdown_content: str

    # Metadata
    word_count: int
    estimated_pages: int

    # Generation info
    model_used: str
    tokens_used: int
    generation_time_seconds: float

    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class GuideContent:
    """Generated Top 10 Insights guide"""
    video_id: str
    video_title: str

    # Content
    markdown_content: str
    insights: List[Dict[str, str]]  # [{"title": "...", "description": "..."}]

    # Metadata
    word_count: int

    # Generation info
    model_used: str
    tokens_used: int
    generation_time_seconds: float

    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class GeneratedContent:
    """Container for both ebook and guide"""
    video_id: str
    ebook: EbookContent
    guide: GuideContent

    total_tokens_used: int
    total_cost_usd: float


# ============================================================================
# PDF GENERATION MODELS
# ============================================================================

@dataclass
class PDFFile:
    """Generated PDF file metadata"""
    video_id: str
    file_path: Path
    file_type: str  # ebook, guide

    # File properties
    file_size_bytes: int
    page_count: int

    # Generation metadata
    generation_time_seconds: float
    renderer: str  # weasyprint, reportlab, etc.

    created_at: datetime = field(default_factory=datetime.now)

    def get_size_mb(self) -> float:
        """Get file size in MB"""
        return self.file_size_bytes / (1024 * 1024)

    def is_valid(self) -> bool:
        """Validate PDF exists and is not empty"""
        return (
            self.file_path.exists() and
            self.file_size_bytes > 0 and
            self.page_count > 0
        )


@dataclass
class GeneratedPDFs:
    """Container for both PDF files"""
    video_id: str
    ebook_pdf: PDFFile
    guide_pdf: PDFFile

    def total_size_mb(self) -> float:
        """Get total size of both PDFs"""
        return self.ebook_pdf.get_size_mb() + self.guide_pdf.get_size_mb()

    def both_valid(self) -> bool:
        """Check if both PDFs are valid"""
        return self.ebook_pdf.is_valid() and self.guide_pdf.is_valid()


# ============================================================================
# EMAIL DELIVERY MODELS
# ============================================================================

@dataclass
class EmailAttachment:
    """Email attachment metadata"""
    filename: str
    content_base64: str
    content_type: str  # application/pdf
    size_bytes: int
    disposition: str = "attachment"


@dataclass
class EmailMessage:
    """Email message to be sent"""
    to_email: str
    subject: str
    html_content: str

    # Attachments
    attachments: List[EmailAttachment]

    # Sender info
    from_email: str

    # Metadata (non-default fields before default fields)
    video_id: str
    video_title: str

    # Optional fields
    from_name: Optional[str] = None
    reply_to: Optional[str] = None


@dataclass
class EmailDeliveryResult:
    """Result of email delivery attempt"""
    delivery_id: str  # UUID
    job_id: str
    video_id: str

    # Recipient
    recipient_email: str

    # Message details
    subject: str
    sent_at: datetime

    # SendGrid metadata
    sendgrid_message_id: Optional[str] = None

    # Status tracking
    status: EmailDeliveryStatus = EmailDeliveryStatus.QUEUED

    # Engagement tracking
    opened: bool = False
    clicked: bool = False
    bounced: bool = False
    bounce_reason: Optional[str] = None

    # Attachments
    attachment_count: int = 0
    total_attachment_size_bytes: int = 0

    # Error tracking
    error_message: Optional[str] = None
    retry_count: int = 0


# ============================================================================
# PROCESSING JOB MODELS
# ============================================================================

@dataclass
class ProcessingStep:
    """Individual processing step status"""
    step_name: str
    status: ProcessingStatus
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None

    def duration_seconds(self) -> Optional[float]:
        """Calculate step duration"""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None


@dataclass
class ProcessingJob:
    """Complete processing job for a video"""
    job_id: str  # UUID
    video_id: str
    video_record: VideoRecord

    # Job status
    status: ProcessingStatus = ProcessingStatus.PENDING

    # Processing steps
    steps: Dict[str, ProcessingStep] = field(default_factory=dict)

    # Timing
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    # Generated artifacts
    audio_file: Optional[AudioFile] = None
    transcription: Optional[TranscriptionResult] = None
    content: Optional[GeneratedContent] = None
    pdfs: Optional[GeneratedPDFs] = None
    email_delivery: Optional[EmailDeliveryResult] = None

    # Error tracking
    error_category: Optional[ErrorCategory] = None
    error_message: Optional[str] = None
    retry_count: int = 0

    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def total_duration_seconds(self) -> Optional[float]:
        """Calculate total job duration"""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None

    def get_step(self, step_name: str) -> Optional[ProcessingStep]:
        """Get a specific processing step"""
        return self.steps.get(step_name)

    def is_complete(self) -> bool:
        """Check if all steps are complete"""
        return (
            self.status == ProcessingStatus.SUCCESS and
            self.audio_file is not None and
            self.transcription is not None and
            self.content is not None and
            self.pdfs is not None and
            self.email_delivery is not None
        )


# ============================================================================
# BATCH PROCESSING MODELS
# ============================================================================

@dataclass
class BatchJob:
    """Batch processing job for multiple videos"""
    batch_id: str  # UUID
    name: str

    # Videos in batch
    video_ids: List[str]
    total_videos: int

    # Progress tracking
    completed_videos: int = 0
    failed_videos: int = 0

    # Jobs
    jobs: List[ProcessingJob] = field(default_factory=list)

    # Status
    status: ProcessingStatus = ProcessingStatus.PENDING

    # Timing
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    # Metrics
    total_cost_usd: float = 0.0
    total_tokens_used: int = 0

    created_at: datetime = field(default_factory=datetime.now)

    def success_rate(self) -> float:
        """Calculate success rate as percentage"""
        if self.total_videos == 0:
            return 0.0
        return (self.completed_videos / self.total_videos) * 100


# ============================================================================
# ERROR HANDLING MODELS
# ============================================================================

@dataclass
class ProcessingError:
    """Detailed error information"""
    error_id: str  # UUID
    job_id: str
    video_id: str

    # Error details
    category: ErrorCategory
    message: str

    # Context (non-default fields before default fields)
    step_name: str
    retry_count: int

    # Optional fields
    stack_trace: Optional[str] = None
    is_recoverable: bool = False
    recovery_strategy: Optional[str] = None

    created_at: datetime = field(default_factory=datetime.now)


# ============================================================================
# METRICS & LOGGING MODELS
# ============================================================================

@dataclass
class SystemMetrics:
    """System-wide metrics"""
    # Processing stats
    total_videos_processed: int = 0
    total_videos_failed: int = 0
    total_emails_sent: int = 0
    total_emails_delivered: int = 0

    # Cost tracking
    total_transcription_cost: float = 0.0
    total_generation_cost: float = 0.0
    total_cost: float = 0.0

    # Token usage
    total_tokens_used: int = 0

    # Timing
    average_processing_time_seconds: float = 0.0
    total_processing_time_seconds: float = 0.0

    # Success rates
    overall_success_rate: float = 0.0
    email_delivery_rate: float = 0.0

    last_updated: datetime = field(default_factory=datetime.now)


@dataclass
class LogEntry:
    """Structured log entry"""
    timestamp: datetime
    level: str  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    component: str  # scraper, transcriber, generator, etc.
    message: str

    # Optional context
    video_id: Optional[str] = None
    job_id: Optional[str] = None
    error_category: Optional[ErrorCategory] = None

    # Additional data
    metadata: Dict[str, Any] = field(default_factory=dict)
