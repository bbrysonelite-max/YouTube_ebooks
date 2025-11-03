#!/usr/bin/env python3
"""
YouTube Transcript Extraction Module
Extracts transcripts from YouTube videos using youtube-transcript-api.
"""

from typing import Optional, List, Dict
import re
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable,
    TooManyRequests,
)

from src.models.types import TranscriptionResult, TranscriptionSegment


class TranscriptExtractor:
    """Extract transcripts from YouTube videos using public captions."""

    @staticmethod
    def extract_video_id(url: str) -> Optional[str]:
        """
        Extract video ID from YouTube URL.

        Supports multiple URL formats:
        - https://www.youtube.com/watch?v=VIDEO_ID
        - https://youtu.be/VIDEO_ID
        - https://www.youtube.com/watch?v=VIDEO_ID&t=10s

        Args:
            url: YouTube URL string

        Returns:
            Video ID string or None if invalid URL

        Examples:
            >>> TranscriptExtractor.extract_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
            'dQw4w9WgXcQ'
            >>> TranscriptExtractor.extract_video_id("https://youtu.be/dQw4w9WgXcQ")
            'dQw4w9WgXcQ'
        """
        if not url:
            return None

        # Standard format: youtube.com/watch?v=VIDEO_ID
        if 'v=' in url:
            video_id = url.split('v=')[1].split('&')[0]
            return video_id

        # Short format: youtu.be/VIDEO_ID
        elif 'youtu.be/' in url:
            video_id = url.split('youtu.be/')[1].split('?')[0]
            return video_id

        return None

    @staticmethod
    def get_transcript(video_id: str) -> List[Dict[str, any]]:
        """
        Get transcript for a YouTube video using youtube-transcript-api.

        Attempts to fetch the best available transcript:
        1. English auto-generated captions
        2. Any available transcript

        Args:
            video_id: YouTube video ID

        Returns:
            List of transcript segments with 'text', 'start', and 'duration' keys

        Raises:
            TranscriptsDisabled: If transcripts are disabled for the video
            NoTranscriptFound: If no transcripts are available
            VideoUnavailable: If video doesn't exist or is private
            TooManyRequests: If rate limit is exceeded

        Examples:
            >>> transcript = TranscriptExtractor.get_transcript("dQw4w9WgXcQ")
            >>> len(transcript) > 0
            True
            >>> 'text' in transcript[0]
            True
        """
        try:
            # Try to get English transcript (auto-generated or manual)
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)

            # Prefer English transcripts
            try:
                transcript = transcript_list.find_transcript(['en', 'en-US', 'en-GB'])
                return transcript.fetch()
            except NoTranscriptFound:
                # Fall back to any available transcript
                transcript = transcript_list.find_generated_transcript(['en'])
                return transcript.fetch()

        except TranscriptsDisabled:
            raise TranscriptsDisabled(
                f"Transcripts are disabled for video {video_id}"
            )
        except NoTranscriptFound:
            raise NoTranscriptFound(
                f"No transcripts found for video {video_id}",
                video_id,
                []
            )
        except VideoUnavailable:
            raise VideoUnavailable(video_id)
        except TooManyRequests:
            raise TooManyRequests(
                f"YouTube rate limit exceeded for video {video_id}"
            )

    @staticmethod
    def format_transcript(transcript_list: List[Dict[str, any]]) -> str:
        """
        Format transcript list into readable text.

        Combines all text segments with spaces, creating a continuous
        transcript text suitable for processing.

        Args:
            transcript_list: List of transcript dictionaries with 'text' key

        Returns:
            Formatted transcript as single string

        Examples:
            >>> segments = [
            ...     {'text': 'Hello', 'start': 0.0, 'duration': 1.0},
            ...     {'text': 'world', 'start': 1.0, 'duration': 1.0}
            ... ]
            >>> TranscriptExtractor.format_transcript(segments)
            'Hello world'
        """
        if not transcript_list:
            return ""

        text_parts = [entry['text'] for entry in transcript_list]
        return ' '.join(text_parts)

    @staticmethod
    def calculate_transcript_quality(transcript: str) -> float:
        """
        Calculate quality score for transcript based on length and uniqueness.

        Quality scoring:
        - < 1000 chars: 0.3 (too short)
        - > 100000 chars: 0.6 (very long, might be noisy)
        - Very low uniqueness (< 10%): 0.4 (too repetitive)
        - Otherwise: 0.9 (good quality)

        Args:
            transcript: Complete transcript text

        Returns:
            Quality score between 0.0 and 1.0

        Examples:
            >>> TranscriptExtractor.calculate_transcript_quality("Short")
            0.3
            >>> long_text = " ".join([f"Sentence {i}" for i in range(100)])
            >>> TranscriptExtractor.calculate_transcript_quality(long_text)
            0.9
        """
        if not transcript:
            return 0.0

        # Check length
        if len(transcript) < 1000:
            return 0.3  # Too short

        if len(transcript) > 100000:
            return 0.6  # Very long, might be noisy

        # Check for repeated patterns (sign of poor auto-captions)
        words = transcript.split()
        if not words:
            return 0.0

        unique_ratio = len(set(words)) / len(words)

        # Very repetitive content (like "hello world" repeated 100 times)
        if unique_ratio < 0.05:
            return 0.4

        # Good quality - has reasonable length and some variety
        return 0.9

    def extract_full_transcript(
        self, video_id: str
    ) -> TranscriptionResult:
        """
        Extract and format complete transcript for a video.

        Combines all extraction steps into a single operation,
        returning a TranscriptionResult dataclass.

        Args:
            video_id: YouTube video ID

        Returns:
            TranscriptionResult with complete transcript data

        Raises:
            Various youtube_transcript_api exceptions

        Examples:
            >>> extractor = TranscriptExtractor()
            >>> result = extractor.extract_full_transcript("dQw4w9WgXcQ")
            >>> result.transcript_text != ""
            True
        """
        # Get raw transcript
        raw_transcript = self.get_transcript(video_id)

        # Format into readable text
        transcript_text = self.format_transcript(raw_transcript)

        # Convert to TranscriptionSegment objects
        segments = [
            TranscriptionSegment(
                start_time=segment['start'],
                end_time=segment['start'] + segment['duration'],
                text=segment['text'],
                confidence=None  # YouTube API doesn't provide confidence
            )
            for segment in raw_transcript
        ]

        # Calculate metrics
        word_count = len(transcript_text.split())
        duration = segments[-1].end_time if segments else 0.0

        return TranscriptionResult(
            video_id=video_id,
            transcript_text=transcript_text,
            segments=segments,
            language="en",  # Assuming English
            duration_seconds=duration,
            word_count=word_count,
            service="youtube-transcript-api",
            model="youtube_captions",
            average_confidence=None,  # Not available from YouTube API
        )


class TranscriptError(Exception):
    """Base exception for transcript extraction errors."""
    pass


class InvalidURLError(TranscriptError):
    """Raised when YouTube URL is invalid."""
    pass


class TranscriptUnavailableError(TranscriptError):
    """Raised when transcript is not available for video."""
    pass


class RateLimitError(TranscriptError):
    """Raised when YouTube rate limit is exceeded."""
    pass


def extract_video_id_safe(url: str) -> str:
    """
    Safely extract video ID with error handling.

    Args:
        url: YouTube URL

    Returns:
        Video ID string

    Raises:
        InvalidURLError: If URL is invalid or video ID cannot be extracted
    """
    video_id = TranscriptExtractor.extract_video_id(url)
    if not video_id:
        raise InvalidURLError(f"Invalid YouTube URL: {url}")
    return video_id


def get_transcript_safe(video_id: str) -> List[Dict[str, any]]:
    """
    Safely get transcript with error handling.

    Args:
        video_id: YouTube video ID

    Returns:
        Transcript segments

    Raises:
        TranscriptUnavailableError: If transcript cannot be fetched
        RateLimitError: If rate limit exceeded
    """
    try:
        return TranscriptExtractor.get_transcript(video_id)
    except (TranscriptsDisabled, NoTranscriptFound, VideoUnavailable) as e:
        raise TranscriptUnavailableError(
            f"Transcript unavailable for {video_id}: {str(e)}"
        )
    except TooManyRequests as e:
        raise RateLimitError(
            f"YouTube rate limit exceeded: {str(e)}"
        )
