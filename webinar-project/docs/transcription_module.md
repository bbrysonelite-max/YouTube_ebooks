# Transcription Module Documentation

## Overview

The transcription module (`src/transcription.py`) provides functionality for extracting and processing YouTube video transcripts using the `youtube-transcript-api` library. It handles multiple URL formats, quality scoring, and error handling.

## Core Components

### TranscriptExtractor Class

Main class for extracting transcripts from YouTube videos.

#### Methods

##### `extract_video_id(url: str) -> Optional[str]`

Extracts video ID from various YouTube URL formats.

**Supported formats:**
- Standard: `https://www.youtube.com/watch?v=VIDEO_ID`
- Short: `https://youtu.be/VIDEO_ID`
- With parameters: `https://www.youtube.com/watch?v=VIDEO_ID&t=10s`

**Example:**
```python
from src.transcription import TranscriptExtractor

extractor = TranscriptExtractor()
video_id = extractor.extract_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
# Returns: "dQw4w9WgXcQ"
```

##### `get_transcript(video_id: str) -> List[Dict[str, any]]`

Fetches transcript for a video using youtube-transcript-api.

**Returns:** List of transcript segments with:
- `text`: Transcript text
- `start`: Start time in seconds
- `duration`: Segment duration

**Raises:**
- `TranscriptsDisabled`: Transcripts disabled for video
- `NoTranscriptFound`: No transcripts available
- `VideoUnavailable`: Video doesn't exist or is private
- `TooManyRequests`: Rate limit exceeded

**Example:**
```python
transcript = extractor.get_transcript("dQw4w9WgXcQ")
# Returns: [{'text': 'Hello', 'start': 0.0, 'duration': 1.0}, ...]
```

##### `format_transcript(transcript_list: List[Dict]) -> str`

Formats transcript list into readable continuous text.

**Example:**
```python
segments = [
    {'text': 'Welcome to', 'start': 0.0, 'duration': 1.0},
    {'text': 'this webinar', 'start': 1.0, 'duration': 1.0}
]
formatted = extractor.format_transcript(segments)
# Returns: "Welcome to this webinar"
```

##### `calculate_transcript_quality(transcript: str) -> float`

Calculates quality score based on length and uniqueness.

**Quality Scoring:**
- **0.3**: Too short (< 1000 characters)
- **0.6**: Very long (> 100,000 characters)
- **0.4**: Too repetitive (< 5% unique words)
- **0.9**: Good quality

**Example:**
```python
quality = extractor.calculate_transcript_quality(transcript_text)
# Returns: 0.9 for good quality transcript
```

##### `extract_full_transcript(video_id: str) -> TranscriptionResult`

Complete extraction workflow returning a `TranscriptionResult` dataclass.

**Example:**
```python
result = extractor.extract_full_transcript("dQw4w9WgXcQ")
print(f"Duration: {result.duration_seconds}s")
print(f"Word count: {result.word_count}")
print(f"Quality sufficient: {result.is_sufficient()}")
```

## Error Handling

### Custom Exceptions

#### `TranscriptError`
Base exception for all transcript-related errors.

#### `InvalidURLError`
Raised when YouTube URL is invalid or video ID cannot be extracted.

#### `TranscriptUnavailableError`
Raised when transcript is not available for the video.

#### `RateLimitError`
Raised when YouTube rate limit is exceeded.

### Safe Helper Functions

#### `extract_video_id_safe(url: str) -> str`

Safely extracts video ID with error handling.

**Example:**
```python
from src.transcription import extract_video_id_safe, InvalidURLError

try:
    video_id = extract_video_id_safe(url)
except InvalidURLError as e:
    print(f"Invalid URL: {e}")
```

#### `get_transcript_safe(video_id: str) -> List[Dict]`

Safely gets transcript with error handling.

**Example:**
```python
from src.transcription import get_transcript_safe, TranscriptUnavailableError

try:
    transcript = get_transcript_safe(video_id)
except TranscriptUnavailableError as e:
    print(f"Transcript unavailable: {e}")
```

## Integration with Data Models

The module integrates with `src/models/types.py`:

- **TranscriptionResult**: Complete transcript data
- **TranscriptionSegment**: Individual transcript segments

## Usage Examples

### Basic Extraction

```python
from src.transcription import TranscriptExtractor

extractor = TranscriptExtractor()

# Extract video ID
url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
video_id = extractor.extract_video_id(url)

# Get transcript
transcript = extractor.get_transcript(video_id)

# Format for readability
formatted_text = extractor.format_transcript(transcript)

# Check quality
quality = extractor.calculate_transcript_quality(formatted_text)
print(f"Quality score: {quality}")
```

### Complete Workflow

```python
from src.transcription import TranscriptExtractor

extractor = TranscriptExtractor()
url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# Get video ID
video_id = extractor.extract_video_id(url)

# Extract complete transcript
result = extractor.extract_full_transcript(video_id)

# Access data
print(f"Video ID: {result.video_id}")
print(f"Duration: {result.duration_seconds}s")
print(f"Word count: {result.word_count}")
print(f"Segments: {len(result.segments)}")

# Check if sufficient for processing
if result.is_sufficient():
    print("Transcript is long enough for ebook generation")
```

### Error Handling

```python
from src.transcription import (
    TranscriptExtractor,
    InvalidURLError,
    TranscriptUnavailableError,
    RateLimitError
)

extractor = TranscriptExtractor()

try:
    video_id = extractor.extract_video_id(url)
    if not video_id:
        raise InvalidURLError("Invalid YouTube URL")

    result = extractor.extract_full_transcript(video_id)

except InvalidURLError as e:
    print(f"Invalid URL: {e}")
except TranscriptUnavailableError as e:
    print(f"No transcript available: {e}")
except RateLimitError as e:
    print(f"Rate limit exceeded: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

## Testing

Run unit tests:
```bash
python3 -m pytest tests/unit/test_transcription.py -v
```

Run example script:
```bash
python3 examples/test_transcription_example.py
```

## Dependencies

- **youtube-transcript-api**: Core library for fetching transcripts
- **src.models.types**: Data models (TranscriptionResult, TranscriptionSegment)

## Notes

- The module uses YouTube's public caption API
- No API key required for basic usage
- Rate limiting may apply for high-volume usage
- Auto-generated captions are used when manual captions unavailable
- Quality scoring helps filter low-quality transcripts
