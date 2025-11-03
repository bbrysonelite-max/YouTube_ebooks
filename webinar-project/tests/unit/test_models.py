"""
Unit Tests for Data Models
Tests all dataclasses, enums, and validation methods
"""

import pytest
from datetime import datetime
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from models.types import (
    # Enums
    ProcessingStatus,
    VideoStatus,
    EmailDeliveryStatus,
    ErrorCategory,

    # Models
    ExtractedEmail,
    VideoRecord,
    AudioFile,
    TranscriptionSegment,
    TranscriptionResult,
    PDFFile,
    GeneratedPDFs,
    ProcessingJob,
    ProcessingStep,
)

# ====================
# ExtractedEmail Tests
# ====================

def test_extracted_email_valid():
    """Test valid email passes validation"""
    email = ExtractedEmail(
        email="contact@example.com",
        source="description",
        confidence=0.9,
        extraction_method="regex",
        validation_status="valid"
    )
    assert email.is_valid() is True


def test_extracted_email_low_confidence():
    """Test low confidence email fails validation"""
    email = ExtractedEmail(
        email="contact@example.com",
        source="description",
        confidence=0.4,  # Below 0.5 threshold
        extraction_method="regex",
        validation_status="valid"
    )
    assert email.is_valid() is False


def test_extracted_email_noreply():
    """Test noreply emails are filtered out"""
    email = ExtractedEmail(
        email="noreply@example.com",
        source="description",
        confidence=1.0,
        extraction_method="regex",
        validation_status="valid"
    )
    assert email.is_valid() is False


def test_extracted_email_invalid_status():
    """Test invalid email status"""
    email = ExtractedEmail(
        email="contact@example.com",
        source="description",
        confidence=1.0,
        extraction_method="regex",
        validation_status="invalid"
    )
    assert email.is_valid() is False


# ====================
# VideoRecord Tests
# ====================

def test_video_record_creation():
    """Test video record can be created with all fields"""
    video = VideoRecord(
        id="uuid-1234",
        video_id="dQw4w9WgXcQ",
        url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        title="Test Webinar",
        channel_name="Test Channel",
        channel_url="https://www.youtube.com/channel/test",
        duration_seconds=3600,
        description="Test description",
        view_count=1000,
        upload_date=datetime.now(),
        status=VideoStatus.DISCOVERED,
        quality_score=75.0
    )
    assert video.video_id == "dQw4w9WgXcQ"
    assert video.quality_score == 75.0


def test_video_record_has_valid_email():
    """Test video with valid email"""
    email = ExtractedEmail(
        email="contact@example.com",
        source="description",
        confidence=0.9,
        extraction_method="regex",
        validation_status="valid"
    )

    video = VideoRecord(
        id="uuid-1234",
        video_id="test123",
        url="https://www.youtube.com/watch?v=test123",
        title="Test",
        channel_name="Test",
        channel_url="https://test.com",
        duration_seconds=3600,
        description="Test",
        view_count=100,
        upload_date=datetime.now(),
        extracted_email=email,
        quality_score=70.0
    )

    assert video.has_valid_email() is True


def test_video_record_is_processable():
    """Test video meets all processability criteria"""
    email = ExtractedEmail(
        email="contact@example.com",
        source="description",
        confidence=0.9,
        extraction_method="regex",
        validation_status="valid"
    )

    video = VideoRecord(
        id="uuid-1234",
        video_id="test123",
        url="https://www.youtube.com/watch?v=test123",
        title="Test",
        channel_name="Test",
        channel_url="https://test.com",
        duration_seconds=3600,  # 1 hour (valid range)
        description="Test",
        view_count=100,
        upload_date=datetime.now(),
        extracted_email=email,
        quality_score=75.0  # Above 60 threshold
    )

    assert video.is_processable() is True


def test_video_record_too_short():
    """Test video below minimum duration"""
    email = ExtractedEmail(
        email="contact@example.com",
        source="description",
        confidence=0.9,
        extraction_method="regex",
        validation_status="valid"
    )

    video = VideoRecord(
        id="uuid-1234",
        video_id="test123",
        url="https://www.youtube.com/watch?v=test123",
        title="Test",
        channel_name="Test",
        channel_url="https://test.com",
        duration_seconds=600,  # 10 minutes (below 20 min threshold)
        description="Test",
        view_count=100,
        upload_date=datetime.now(),
        extracted_email=email,
        quality_score=75.0
    )

    assert video.is_processable() is False


def test_video_record_low_quality():
    """Test video below quality threshold"""
    email = ExtractedEmail(
        email="contact@example.com",
        source="description",
        confidence=0.9,
        extraction_method="regex",
        validation_status="valid"
    )

    video = VideoRecord(
        id="uuid-1234",
        video_id="test123",
        url="https://www.youtube.com/watch?v=test123",
        title="Test",
        channel_name="Test",
        channel_url="https://test.com",
        duration_seconds=3600,
        description="Test",
        view_count=100,
        upload_date=datetime.now(),
        extracted_email=email,
        quality_score=50.0  # Below 60 threshold
    )

    assert video.is_processable() is False


# ====================
# AudioFile Tests
# ====================

def test_audio_file_size_calculation():
    """Test audio file size conversion to MB"""
    audio = AudioFile(
        video_id="test123",
        file_path=Path("/tmp/test.mp3"),
        file_size_bytes=5242880,  # 5 MB
        duration_seconds=300.0,
        format="mp3",
        sample_rate=16000,
        channels=1,
        bitrate="128k"
    )

    assert audio.get_size_mb() == 5.0


def test_audio_file_validation(tmp_path):
    """Test audio file validation"""
    # Create temporary audio file
    audio_path = tmp_path / "test.mp3"
    audio_path.write_bytes(b"fake audio data")

    audio = AudioFile(
        video_id="test123",
        file_path=audio_path,
        file_size_bytes=len(b"fake audio data"),
        duration_seconds=300.0,
        format="mp3",
        sample_rate=16000,
        channels=1,
        bitrate="128k"
    )

    assert audio.is_valid() is True


def test_audio_file_missing():
    """Test audio file validation fails for missing file"""
    audio = AudioFile(
        video_id="test123",
        file_path=Path("/nonexistent/file.mp3"),
        file_size_bytes=1000,
        duration_seconds=300.0,
        format="mp3",
        sample_rate=16000,
        channels=1,
        bitrate="128k"
    )

    assert audio.is_valid() is False


# ====================
# TranscriptionResult Tests
# ====================

def test_transcription_result_length():
    """Test transcription text length calculation"""
    transcript = TranscriptionResult(
        video_id="test123",
        transcript_text="This is a test transcript with some words.",
        segments=[],
        language="en",
        duration_seconds=60.0,
        word_count=8,
        service="openai_whisper",
        model="whisper-1"
    )

    assert transcript.get_text_length() == len("This is a test transcript with some words.")


def test_transcription_result_sufficient():
    """Test transcript is sufficient for processing"""
    segments = [
        TranscriptionSegment(start_time=0.0, end_time=1.0, text="word")
        for _ in range(150)  # 150 segments
    ]

    transcript = TranscriptionResult(
        video_id="test123",
        transcript_text="Long transcript text " * 100,  # 2000+ characters
        segments=segments,
        language="en",
        duration_seconds=300.0,
        word_count=1500,  # Above 1000 threshold
        service="openai_whisper",
        model="whisper-1"
    )

    assert transcript.is_sufficient() is True


def test_transcription_result_insufficient_words():
    """Test transcript with insufficient words"""
    transcript = TranscriptionResult(
        video_id="test123",
        transcript_text="Short transcript",
        segments=[TranscriptionSegment(0, 1, "test")] * 150,
        language="en",
        duration_seconds=60.0,
        word_count=500,  # Below 1000 threshold
        service="openai_whisper",
        model="whisper-1"
    )

    assert transcript.is_sufficient() is False


def test_transcription_result_insufficient_segments():
    """Test transcript with insufficient segments"""
    transcript = TranscriptionResult(
        video_id="test123",
        transcript_text="Text " * 500,  # Enough words
        segments=[TranscriptionSegment(0, 1, "test")] * 50,  # Only 50 segments
        language="en",
        duration_seconds=60.0,
        word_count=1500,
        service="openai_whisper",
        model="whisper-1"
    )

    assert transcript.is_sufficient() is False


# ====================
# PDFFile Tests
# ====================

def test_pdf_file_size_calculation():
    """Test PDF file size conversion"""
    pdf = PDFFile(
        video_id="test123",
        file_path=Path("/tmp/test.pdf"),
        file_type="ebook",
        file_size_bytes=2097152,  # 2 MB
        page_count=15,
        generation_time_seconds=5.0,
        renderer="weasyprint"
    )

    assert pdf.get_size_mb() == 2.0


def test_pdf_file_validation(tmp_path):
    """Test PDF file validation"""
    pdf_path = tmp_path / "test.pdf"
    pdf_path.write_bytes(b"fake pdf content")

    pdf = PDFFile(
        video_id="test123",
        file_path=pdf_path,
        file_type="ebook",
        file_size_bytes=len(b"fake pdf content"),
        page_count=10,
        generation_time_seconds=5.0,
        renderer="weasyprint"
    )

    assert pdf.is_valid() is True


# ====================
# GeneratedPDFs Tests
# ====================

def test_generated_pdfs_total_size(tmp_path):
    """Test total size calculation for both PDFs"""
    ebook_path = tmp_path / "ebook.pdf"
    guide_path = tmp_path / "guide.pdf"
    ebook_path.write_bytes(b"x" * 2097152)  # 2 MB
    guide_path.write_bytes(b"x" * 1048576)  # 1 MB

    ebook_pdf = PDFFile(
        video_id="test123",
        file_path=ebook_path,
        file_type="ebook",
        file_size_bytes=2097152,
        page_count=15,
        generation_time_seconds=5.0,
        renderer="weasyprint"
    )

    guide_pdf = PDFFile(
        video_id="test123",
        file_path=guide_path,
        file_type="guide",
        file_size_bytes=1048576,
        page_count=3,
        generation_time_seconds=2.0,
        renderer="weasyprint"
    )

    pdfs = GeneratedPDFs(
        video_id="test123",
        ebook_pdf=ebook_pdf,
        guide_pdf=guide_pdf
    )

    assert pdfs.total_size_mb() == 3.0


def test_generated_pdfs_both_valid(tmp_path):
    """Test validation of both PDFs"""
    ebook_path = tmp_path / "ebook.pdf"
    guide_path = tmp_path / "guide.pdf"
    ebook_path.write_bytes(b"ebook content")
    guide_path.write_bytes(b"guide content")

    ebook_pdf = PDFFile(
        video_id="test123",
        file_path=ebook_path,
        file_type="ebook",
        file_size_bytes=100,
        page_count=15,
        generation_time_seconds=5.0,
        renderer="weasyprint"
    )

    guide_pdf = PDFFile(
        video_id="test123",
        file_path=guide_path,
        file_type="guide",
        file_size_bytes=50,
        page_count=3,
        generation_time_seconds=2.0,
        renderer="weasyprint"
    )

    pdfs = GeneratedPDFs(
        video_id="test123",
        ebook_pdf=ebook_pdf,
        guide_pdf=guide_pdf
    )

    assert pdfs.both_valid() is True


# ====================
# ProcessingJob Tests
# ====================

def test_processing_job_duration():
    """Test processing job duration calculation"""
    start_time = datetime(2025, 1, 1, 10, 0, 0)
    end_time = datetime(2025, 1, 1, 10, 15, 30)

    video = VideoRecord(
        id="uuid-1234",
        video_id="test123",
        url="https://www.youtube.com/watch?v=test123",
        title="Test",
        channel_name="Test",
        channel_url="https://test.com",
        duration_seconds=3600,
        description="Test",
        view_count=100,
        upload_date=datetime.now()
    )

    job = ProcessingJob(
        job_id="job-123",
        video_id="test123",
        video_record=video,
        status=ProcessingStatus.SUCCESS,
        started_at=start_time,
        completed_at=end_time
    )

    assert job.total_duration_seconds() == 930.0  # 15 min 30 sec


def test_processing_job_incomplete():
    """Test incomplete job returns None for duration"""
    video = VideoRecord(
        id="uuid-1234",
        video_id="test123",
        url="https://www.youtube.com/watch?v=test123",
        title="Test",
        channel_name="Test",
        channel_url="https://test.com",
        duration_seconds=3600,
        description="Test",
        view_count=100,
        upload_date=datetime.now()
    )

    job = ProcessingJob(
        job_id="job-123",
        video_id="test123",
        video_record=video,
        status=ProcessingStatus.RUNNING,
        started_at=datetime.now(),
        completed_at=None
    )

    assert job.total_duration_seconds() is None


def test_processing_step_duration():
    """Test processing step duration calculation"""
    start_time = datetime(2025, 1, 1, 10, 0, 0)
    end_time = datetime(2025, 1, 1, 10, 5, 0)

    step = ProcessingStep(
        step_name="transcription",
        status=ProcessingStatus.SUCCESS,
        started_at=start_time,
        completed_at=end_time
    )

    assert step.duration_seconds() == 300.0  # 5 minutes


# ====================
# Enum Tests
# ====================

def test_processing_status_enum():
    """Test ProcessingStatus enum values"""
    assert ProcessingStatus.PENDING.value == "pending"
    assert ProcessingStatus.RUNNING.value == "running"
    assert ProcessingStatus.SUCCESS.value == "success"
    assert ProcessingStatus.FAILED.value == "failed"
    assert ProcessingStatus.RETRYING.value == "retrying"


def test_video_status_enum():
    """Test VideoStatus enum values"""
    assert VideoStatus.DISCOVERED.value == "discovered"
    assert VideoStatus.COMPLETED.value == "completed"
    assert VideoStatus.FAILED.value == "failed"


def test_email_delivery_status_enum():
    """Test EmailDeliveryStatus enum values"""
    assert EmailDeliveryStatus.QUEUED.value == "queued"
    assert EmailDeliveryStatus.SENT.value == "sent"
    assert EmailDeliveryStatus.DELIVERED.value == "delivered"
    assert EmailDeliveryStatus.BOUNCED.value == "bounced"


def test_error_category_enum():
    """Test ErrorCategory enum values"""
    assert ErrorCategory.DATA_ERROR.value == "data_error"
    assert ErrorCategory.API_ERROR.value == "api_error"
    assert ErrorCategory.NETWORK_ERROR.value == "network_error"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
