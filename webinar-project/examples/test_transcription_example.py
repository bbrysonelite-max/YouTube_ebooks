#!/usr/bin/env python3
"""
Example script demonstrating transcription module usage.
Tests with a real YouTube video (Rick Astley - Never Gonna Give You Up).
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.transcription import (
    TranscriptExtractor,
    extract_video_id_safe,
    InvalidURLError,
    TranscriptUnavailableError,
)


def main():
    """Run example transcription extraction."""
    print("=" * 70)
    print("YouTube Transcript Extractor - Example Usage")
    print("=" * 70)

    # Test URLs
    test_urls = [
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "https://youtu.be/dQw4w9WgXcQ",
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=10s",
    ]

    extractor = TranscriptExtractor()

    for url in test_urls:
        print(f"\n📺 Testing URL: {url}")

        # Extract video ID
        try:
            video_id = extract_video_id_safe(url)
            print(f"✅ Video ID: {video_id}")
        except InvalidURLError as e:
            print(f"❌ Error: {e}")
            continue

        # Get transcript
        try:
            transcript_list = extractor.get_transcript(video_id)
            print(f"✅ Transcript segments: {len(transcript_list)}")

            # Format transcript
            formatted = extractor.format_transcript(transcript_list)
            print(f"✅ Total characters: {len(formatted)}")
            print(f"✅ Preview: {formatted[:100]}...")

            # Calculate quality
            quality = extractor.calculate_transcript_quality(formatted)
            print(f"✅ Quality score: {quality:.2f}")

            # Get full result
            result = extractor.extract_full_transcript(video_id)
            print(f"\n📊 TranscriptionResult:")
            print(f"   - Video ID: {result.video_id}")
            print(f"   - Duration: {result.duration_seconds:.2f}s")
            print(f"   - Word count: {result.word_count}")
            print(f"   - Language: {result.language}")
            print(f"   - Service: {result.service}")
            print(f"   - Segments: {len(result.segments)}")
            print(f"   - Is sufficient: {result.is_sufficient()}")

        except TranscriptUnavailableError as e:
            print(f"❌ Transcript unavailable: {e}")
        except Exception as e:
            print(f"❌ Unexpected error: {e}")

        print("-" * 70)

    print("\n✅ Example complete!")


if __name__ == "__main__":
    main()
