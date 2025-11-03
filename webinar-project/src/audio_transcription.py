#!/usr/bin/env python3
"""
Audio Transcription Module - OpenAI Whisper Integration

Downloads YouTube audio and transcribes with OpenAI Whisper API.
Alternative to youtube-transcript-api when captions aren't available.

Cost: $0.006/minute (~$0.36 for 60-minute webinar)
"""

import os
import tempfile
from pathlib import Path
from typing import Optional, Dict, Any
import yt_dlp
from openai import OpenAI


class AudioTranscriber:
    """
    Downloads YouTube audio and transcribes with OpenAI Whisper.
    Fallback when YouTube captions aren't available.
    """

    def __init__(self, api_key: Optional[str] = None):
        """Initialize with OpenAI API key."""
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OpenAI API key required. Set OPENAI_API_KEY env var.")

        self.client = OpenAI(api_key=self.api_key)

    def download_audio(self, video_url: str, output_dir: Optional[Path] = None) -> Path:
        """
        Download audio from YouTube video.

        Args:
            video_url: YouTube video URL
            output_dir: Directory to save audio (default: temp dir)

        Returns:
            Path to downloaded audio file (.mp3)
        """
        if output_dir is None:
            output_dir = Path(tempfile.mkdtemp())
        else:
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)

        # yt-dlp options for best audio quality
        ydl_opts = {
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'outtmpl': str(output_dir / '%(id)s.%(ext)s'),
            'quiet': True,
            'no_warnings': True,
        }

        print(f"Downloading audio from: {video_url}")

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=True)
            video_id = info['id']
            audio_file = output_dir / f"{video_id}.mp3"

        print(f"✓ Audio downloaded: {audio_file}")
        print(f"  Size: {audio_file.stat().st_size / (1024*1024):.1f} MB")
        print(f"  Duration: {info.get('duration', 0) / 60:.1f} minutes")

        return audio_file

    def transcribe_audio(self, audio_file: Path) -> Dict[str, Any]:
        """
        Transcribe audio file using OpenAI Whisper API.

        Args:
            audio_file: Path to audio file (.mp3, .mp4, .wav, etc.)

        Returns:
            Dict with transcript text and metadata
        """
        print(f"\nTranscribing with OpenAI Whisper...")
        print(f"  File: {audio_file.name}")
        print(f"  Size: {audio_file.stat().st_size / (1024*1024):.1f} MB")

        # Whisper API has 25MB limit - split if needed
        file_size_mb = audio_file.stat().st_size / (1024*1024)
        if file_size_mb > 24:
            print(f"  ⚠️  File > 24MB, will need to split audio")
            # TODO: Implement audio splitting for large files
            raise ValueError(f"Audio file too large ({file_size_mb:.1f}MB). Max 25MB.")

        # Call Whisper API
        with open(audio_file, 'rb') as audio:
            transcript = self.client.audio.transcriptions.create(
                model="whisper-1",
                file=audio,
                response_format="verbose_json"  # Get timestamps
            )

        # Extract data
        text = transcript.text
        word_count = len(text.split())
        duration = transcript.duration if hasattr(transcript, 'duration') else 0

        print(f"✓ Transcription complete!")
        print(f"  Words: {word_count:,}")
        print(f"  Duration: {duration / 60:.1f} minutes")
        print(f"  Cost: ${(duration / 60) * 0.006:.2f}")

        return {
            'text': text,
            'word_count': word_count,
            'duration_seconds': duration,
            'language': transcript.language if hasattr(transcript, 'language') else 'en',
            'segments': self._parse_segments(transcript) if hasattr(transcript, 'segments') else []
        }

    def _parse_segments(self, transcript) -> list:
        """Parse segment timestamps from Whisper response."""
        segments = []
        if hasattr(transcript, 'segments'):
            for seg in transcript.segments:
                segments.append({
                    'start': seg.get('start', 0),
                    'end': seg.get('end', 0),
                    'text': seg.get('text', '')
                })
        return segments

    def transcribe_youtube_video(self, video_url: str, cleanup: bool = True) -> Dict[str, Any]:
        """
        Complete workflow: Download + Transcribe YouTube video.

        Args:
            video_url: YouTube video URL
            cleanup: Delete audio file after transcription

        Returns:
            Dict with transcript and metadata
        """
        print("="*70)
        print("AUDIO TRANSCRIPTION - OpenAI Whisper")
        print("="*70)
        print(f"\nVideo URL: {video_url}\n")

        # Step 1: Download audio
        audio_file = self.download_audio(video_url)

        try:
            # Step 2: Transcribe
            result = self.transcribe_audio(audio_file)

            # Add source info
            result['video_url'] = video_url
            result['audio_file'] = str(audio_file)
            result['transcription_method'] = 'openai_whisper'

            return result

        finally:
            # Cleanup
            if cleanup and audio_file.exists():
                audio_file.unlink()
                print(f"\n✓ Cleaned up: {audio_file}")


def estimate_cost(duration_minutes: float) -> float:
    """Estimate Whisper API cost for given duration."""
    return duration_minutes * 0.006


# Example usage
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python audio_transcription.py <youtube_url>")
        print("\nExample:")
        print("  python audio_transcription.py https://www.youtube.com/watch?v=...")
        sys.exit(1)

    video_url = sys.argv[1]

    # Initialize transcriber
    transcriber = AudioTranscriber()

    # Transcribe
    result = transcriber.transcribe_youtube_video(video_url)

    # Print result
    print("\n" + "="*70)
    print("TRANSCRIPTION RESULT")
    print("="*70)
    print(f"\nWords: {result['word_count']:,}")
    print(f"Duration: {result['duration_seconds'] / 60:.1f} minutes")
    print(f"Language: {result['language']}")
    print(f"Cost: ${(result['duration_seconds'] / 60) * 0.006:.2f}")
    print(f"\nFirst 500 characters:")
    print(result['text'][:500] + "...")
