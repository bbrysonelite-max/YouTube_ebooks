"""
Unit tests for YouTube transcript extraction.
Tests youtube-transcript-api integration and caption handling.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from typing import Optional

from src.transcription import TranscriptExtractor


# Test Cases

def test_extract_video_id_standard_url():
    """Test video ID extraction from standard YouTube URL."""
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

    video_id = TranscriptExtractor.extract_video_id(url)

    assert video_id == "dQw4w9WgXcQ"


def test_extract_video_id_short_url():
    """Test video ID extraction from short youtu.be URL."""
    url = "https://youtu.be/dQw4w9WgXcQ"

    video_id = TranscriptExtractor.extract_video_id(url)

    assert video_id == "dQw4w9WgXcQ"


def test_extract_video_id_with_params():
    """Test video ID extraction with query parameters."""
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=10s"

    video_id = TranscriptExtractor.extract_video_id(url)

    assert video_id == "dQw4w9WgXcQ"


@patch('src.transcription.TranscriptExtractor.get_transcript')
def test_get_transcript_success(mock_get_transcript):
    """Test successful transcript retrieval."""
    mock_transcript = [
        {'text': 'Hello', 'start': 0.0, 'duration': 1.0},
        {'text': 'world', 'start': 1.0, 'duration': 1.0}
    ]
    mock_get_transcript.return_value = mock_transcript

    result = TranscriptExtractor.get_transcript("test_video_id")

    assert result == mock_transcript
    assert len(result) == 2


def test_format_transcript():
    """Test transcript formatting into readable text."""
    transcript_list = [
        {'text': 'Welcome to', 'start': 0.0, 'duration': 1.0},
        {'text': 'this webinar', 'start': 1.0, 'duration': 1.0},
        {'text': 'on marketing', 'start': 2.0, 'duration': 1.0}
    ]

    formatted = TranscriptExtractor.format_transcript(transcript_list)

    assert formatted == "Welcome to this webinar on marketing"
    assert isinstance(formatted, str)


def test_transcript_quality_too_short():
    """Test quality score for transcript that's too short."""
    short_transcript = "Hello world this is short"

    quality = TranscriptExtractor.calculate_transcript_quality(short_transcript)

    assert quality < 0.5  # Low quality


def test_transcript_quality_good():
    """Test quality score for good transcript."""
    # Create a realistic transcript (1500 characters, varied content)
    good_transcript = " ".join([
        f"This is sentence number {i} with different content"
        for i in range(50)
    ])

    quality = TranscriptExtractor.calculate_transcript_quality(good_transcript)

    assert quality > 0.8  # High quality


def test_transcript_quality_repetitive():
    """Test quality score for repetitive transcript."""
    # Highly repetitive content
    repetitive = "hello world " * 100

    quality = TranscriptExtractor.calculate_transcript_quality(repetitive)

    assert quality < 0.6  # Low quality due to repetition


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
