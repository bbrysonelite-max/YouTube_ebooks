# Detailed Workflows
## Webinar-to-Ebook Automation System

---

## Table of Contents
1. [End-to-End Master Workflow](#end-to-end-master-workflow)
2. [Video Discovery Workflow](#video-discovery-workflow)
3. [Email Extraction Workflow](#email-extraction-workflow)
4. [Audio Processing Workflow](#audio-processing-workflow)
5. [Transcription Workflow](#transcription-workflow)
6. [Content Generation Workflow](#content-generation-workflow)
7. [PDF Rendering Workflow](#pdf-rendering-workflow)
8. [Email Delivery Workflow](#email-delivery-workflow)
9. [Error Recovery Workflow](#error-recovery-workflow)
10. [State Machine Diagram](#state-machine-diagram)

---

## End-to-End Master Workflow

### Overview
Complete pipeline from video URL to delivered ebook.

```
┌────────────────────────────────────────────────────────────────┐
│                    START: Video List Input                      │
│                    (CSV/Excel with URLs)                        │
└──────────────────────┬─────────────────────────────────────────┘
                       │
                       ▼
┌────────────────────────────────────────────────────────────────┐
│ PHASE 1: DATA PREPARATION                                      │
├────────────────────────────────────────────────────────────────┤
│ 1.1 Load video list                                            │
│ 1.2 Validate URLs                                              │
│ 1.3 Check for existing email addresses                         │
│ 1.4 Initialize processing tracker                              │
└──────────────────────┬─────────────────────────────────────────┘
                       │
                       ▼
┌────────────────────────────────────────────────────────────────┐
│ PHASE 2: EMAIL DISCOVERY (If not provided)                     │
├────────────────────────────────────────────────────────────────┤
│ 2.1 Extract video metadata                                     │
│ 2.2 Parse descriptions for emails                              │
│ 2.3 Scrape channel About page                                  │
│ 2.4 Validate email formats                                     │
│ 2.5 Score email confidence                                     │
└──────────────────────┬─────────────────────────────────────────┘
                       │
                       ▼
              ┌────────┴────────┐
              │ Has valid email?│
              └────────┬────────┘
                  Yes  │  No
              ┌────────┴────────┐
              │                 │
              ▼                 ▼
        [Continue]      [Skip or Manual]
              │
              ▼
┌────────────────────────────────────────────────────────────────┐
│ PHASE 3: AUDIO EXTRACTION                                      │
├────────────────────────────────────────────────────────────────┤
│ 3.1 Initialize yt-dlp                                          │
│ 3.2 Download audio only (MP3, 128kbps)                         │
│ 3.3 Validate audio file                                        │
│ 3.4 Check file size (<25MB for API)                            │
│ 3.5 Split if needed (>25MB)                                    │
└──────────────────────┬─────────────────────────────────────────┘
                       │
                       ▼
┌────────────────────────────────────────────────────────────────┐
│ PHASE 4: AI TRANSCRIPTION                                      │
├────────────────────────────────────────────────────────────────┤
│ 4.1 Upload audio to OpenAI Whisper API                         │
│ 4.2 Poll for transcription result                              │
│ 4.3 Validate transcript quality                                │
│ 4.4 Save transcript to file                                    │
│ 4.5 Calculate transcription cost                               │
└──────────────────────┬─────────────────────────────────────────┘
                       │
                       ▼
┌────────────────────────────────────────────────────────────────┐
│ PHASE 5: CONTENT GENERATION                                    │
├────────────────────────────────────────────────────────────────┤
│ 5.1 Generate ebook with Claude API                             │
│     • Executive Summary                                         │
│     • Key Concepts (3-5 pages)                                  │
│     • Actionable Strategies (2-3 pages)                         │
│     • Implementation Guide (2 pages)                            │
│     • Resources (1 page)                                        │
│                                                                 │
│ 5.2 Generate quick reference guide                             │
│     • Top 10 Insights                                           │
│     • 2-3 pages                                                 │
│                                                                 │
│ 5.3 Validate generated content                                 │
│ 5.4 Calculate generation cost                                  │
└──────────────────────┬─────────────────────────────────────────┘
                       │
                       ▼
┌────────────────────────────────────────────────────────────────┐
│ PHASE 6: PDF RENDERING                                         │
├────────────────────────────────────────────────────────────────┤
│ 6.1 Convert markdown to HTML                                   │
│ 6.2 Apply professional styling (CSS)                           │
│ 6.3 Render HTML to PDF (WeasyPrint)                            │
│ 6.4 Optimize PDF file size                                     │
│ 6.5 Validate PDF output                                        │
│ 6.6 Generate both ebook.pdf and guide.pdf                      │
└──────────────────────┬─────────────────────────────────────────┘
                       │
                       ▼
┌────────────────────────────────────────────────────────────────┐
│ PHASE 7: EMAIL DELIVERY                                        │
├────────────────────────────────────────────────────────────────┤
│ 7.1 Compose personalized email                                 │
│ 7.2 Encode PDFs as base64                                      │
│ 7.3 Check rate limits                                          │
│ 7.4 Send via SendGrid API                                      │
│ 7.5 Log delivery status                                        │
│ 7.6 Track opens/clicks (async)                                 │
└──────────────────────┬─────────────────────────────────────────┘
                       │
                       ▼
┌────────────────────────────────────────────────────────────────┐
│ PHASE 8: CLEANUP & LOGGING                                     │
├────────────────────────────────────────────────────────────────┤
│ 8.1 Delete temporary audio files                               │
│ 8.2 Update processing log                                      │
│ 8.3 Save progress checkpoint                                   │
│ 8.4 Generate step summary                                      │
└──────────────────────┬─────────────────────────────────────────┘
                       │
                       ▼
              ┌────────┴────────┐
              │ More videos?    │
              └────────┬────────┘
                  Yes  │  No
              ┌────────┴────────┐
              │                 │
              ▼                 ▼
        [Next Video]      [Final Report]
              │
              │
              ▼
┌────────────────────────────────────────────────────────────────┐
│                    END: Final Summary Report                    │
│                                                                 │
│  • Total processed: XX                                          │
│  • Successful: XX                                               │
│  • Failed: XX                                                   │
│  • Total cost: $XX.XX                                           │
│  • Duration: X hours Y minutes                                  │
└────────────────────────────────────────────────────────────────┘
```

### Timing Estimates
```
Phase 1: Data Preparation          →  ~30 seconds
Phase 2: Email Discovery            →  ~1 minute per video
Phase 3: Audio Extraction           →  ~2-5 minutes per video
Phase 4: AI Transcription          →  ~1-3 minutes per video
Phase 5: Content Generation        →  ~2-3 minutes per video
Phase 6: PDF Rendering             →  ~30 seconds per video
Phase 7: Email Delivery            →  ~10 seconds per video
Phase 8: Cleanup                   →  ~10 seconds per video

TOTAL PER VIDEO: ~10-15 minutes
BATCH OF 15:     ~2.5-4 hours
```

---

## Video Discovery Workflow

### Input
```python
{
    "search_params": {
        "keywords": ["webinar marketing", "business webinar"],
        "min_duration": 1200,  # 20 minutes
        "max_duration": 7200,  # 120 minutes
        "max_results": 200,
        "sort_by": "relevance"
    }
}
```

### Process Flow

```
START
  │
  ▼
┌────────────────────────────┐
│ Initialize Apify Client    │
│ with API key               │
└──────────┬─────────────────┘
           │
           ▼
┌────────────────────────────┐
│ For each keyword:          │
│ • Build search query       │
│ • Set filters              │
└──────────┬─────────────────┘
           │
           ▼
┌────────────────────────────┐
│ Call Apify Actor           │
│ streamers/youtube-scraper  │
└──────────┬─────────────────┘
           │
           ▼
     ┌─────┴─────┐
     │ Success?  │
     └─────┬─────┘
      Yes  │  No
  ┌────────┴────────┐
  │                 │
  ▼                 ▼
┌──────────┐   ┌─────────────┐
│ Get      │   │ Retry with  │
│ Dataset  │   │ Backoff     │
│ ID       │   │ (3x max)    │
└─────┬────┘   └──────┬──────┘
      │               │
      │      ┌────────┘
      │      │
      ▼      ▼
┌────────────────────────────┐
│ Iterate through results:   │
│ • Parse video data         │
│ • Extract metadata         │
│ • Validate required fields │
└──────────┬─────────────────┘
           │
           ▼
┌────────────────────────────┐
│ Filter videos:             │
│ • Duration in range?       │
│ • Valid URL?               │
│ • Has description?         │
└──────────┬─────────────────┘
           │
           ▼
     ┌─────┴─────┐
     │ Valid?    │
     └─────┬─────┘
      Yes  │  No
  ┌────────┴────────┐
  │                 │
  ▼                 ▼
┌──────────┐   ┌─────────┐
│ Add to   │   │ Skip &  │
│ Results  │   │ Log     │
└─────┬────┘   └─────────┘
      │
      ▼
┌────────────────────────────┐
│ Deduplicate by video_id    │
└──────────┬─────────────────┘
           │
           ▼
┌────────────────────────────┐
│ Save to CSV/Excel:         │
│ • video_id                 │
│ • video_url                │
│ • title                    │
│ • description              │
│ • channel_name             │
│ • channel_url              │
│ • duration                 │
│ • views                    │
└──────────┬─────────────────┘
           │
           ▼
         END
```

### Error Handling
```python
try:
    videos = scrape_videos(params)
except RateLimitError:
    wait(60)  # Wait 1 minute
    retry()
except NetworkError:
    exponential_backoff(attempt=1, max_attempts=3)
except ApiError as e:
    log_error(e)
    return partial_results
```

---

## Email Extraction Workflow

### Input
```python
{
    "video_url": "https://youtube.com/watch?v=xxxxx",
    "description": "Full video description text...",
    "channel_url": "https://youtube.com/@channel"
}
```

### Process Flow

```
START
  │
  ▼
┌─────────────────────────────┐
│ Method 1:                   │
│ Parse Video Description     │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ Apply email regex:          │
│ [A-Za-z0-9._%+-]+@[...]     │
└──────────┬──────────────────┘
           │
           ▼
     ┌─────┴─────┐
     │ Found?    │
     └─────┬─────┘
      Yes  │  No
  ┌────────┴──────────┐
  │                   │
  ▼                   ▼
┌──────────┐   ┌──────────────────┐
│ Validate │   │ Method 2:        │
│ Format   │   │ Scrape Channel   │
└────┬─────┘   │ About Page       │
     │         └─────────┬────────┘
     │                   │
     │                   ▼
     │         ┌──────────────────┐
     │         │ HTTP GET request │
     │         │ Parse HTML       │
     │         └─────────┬────────┘
     │                   │
     │                   ▼
     │            ┌──────┴──────┐
     │            │ Found?      │
     │            └──────┬──────┘
     │               Yes │  No
     │         ┌─────────┴────────┐
     │         │                  │
     │         ▼                  ▼
     │    ┌─────────┐      ┌──────────┐
     │    │Validate │      │ No Email │
     │    └────┬────┘      │ Available│
     │         │           └──────────┘
     └─────────┤
               │
               ▼
┌─────────────────────────────┐
│ Filter Invalid Emails:      │
│ • noreply@                  │
│ • no-reply@                 │
│ • donotreply@               │
│ • mailer-daemon@            │
└──────────┬──────────────────┘
           │
           ▼
     ┌─────┴─────┐
     │ Valid?    │
     └─────┬─────┘
      Yes  │  No
  ┌────────┴──────────┐
  │                   │
  ▼                   ▼
┌──────────────┐ ┌────────────┐
│ Score        │ │ Mark as    │
│ Confidence:  │ │ No Email   │
│ • Source     │ └────────────┘
│ • Context    │
│ • Format     │
└───────┬──────┘
        │
        ▼
┌──────────────────────────────┐
│ Return Email Data:           │
│ {                            │
│   "email": "contact@...",    │
│   "confidence": 0.8,         │
│   "source": "description"    │
│ }                            │
└──────────────────────────────┘
        │
        ▼
      END
```

### Confidence Scoring
```python
def calculate_confidence(email: str, source: str, context: str) -> float:
    """
    Confidence score: 0.0-1.0
    """
    score = 0.0

    # Source bonus
    if source == "channel_about":
        score += 0.4
    elif source == "description":
        score += 0.3

    # Context bonus
    context_lower = context.lower()
    if any(word in context_lower for word in ["contact", "email", "reach"]):
        score += 0.3

    # Domain quality
    domain = email.split('@')[1]
    if not is_disposable_domain(domain):
        score += 0.2

    # MX record check
    if has_mx_record(domain):
        score += 0.1

    return min(score, 1.0)
```

---

## Audio Processing Workflow

### Input
```python
{
    "video_url": "https://youtube.com/watch?v=xxxxx",
    "video_id": "xxxxx",
    "output_dir": "/tmp/audio/"
}
```

### Process Flow

```
START
  │
  ▼
┌─────────────────────────────┐
│ Check Output Directory      │
│ Create if doesn't exist     │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ Check Disk Space            │
│ Required: ~100MB per video  │
└──────────┬──────────────────┘
           │
           ▼
     ┌─────┴─────┐
     │ Enough    │
     │ space?    │
     └─────┬─────┘
      Yes  │  No
  ┌────────┴──────────┐
  │                   │
  ▼                   ▼
┌──────────┐   ┌──────────────┐
│Continue  │   │ Cleanup Old  │
│          │   │ Files & Retry│
└────┬─────┘   └──────┬───────┘
     │                │
     └────────┬───────┘
              │
              ▼
┌─────────────────────────────┐
│ Initialize yt-dlp:          │
│ • Set audio format (MP3)    │
│ • Set quality (128kbps)     │
│ • Set output template       │
│ • Enable extract_audio      │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ Start Download:             │
│ yt-dlp.YoutubeDL(options)   │
│   .download([video_url])    │
└──────────┬──────────────────┘
           │
           ▼
     ┌─────┴─────┐
     │ Download  │
     │ success?  │
     └─────┬─────┘
      Yes  │  No
  ┌────────┴────────────┐
  │                     │
  ▼                     ▼
┌───────────┐    ┌─────────────────┐
│ Validate  │    │ Check Error:    │
│ Audio     │    │ • Geo-blocked?  │
│ File      │    │ • Age-restricted│
└─────┬─────┘    │ • Private?      │
      │          └────────┬────────┘
      │                   │
      │                   ▼
      │            ┌──────────────┐
      │            │ Retry with   │
      │            │ Workaround?  │
      │            └──────┬───────┘
      │               Yes │  No
      │          ┌────────┴────┐
      │          │             │
      │          ▼             ▼
      │     ┌────────┐  ┌─────────┐
      │     │ Retry  │  │ Mark    │
      │     └───┬────┘  │ Failed  │
      │         │       └─────────┘
      └─────────┤
                │
                ▼
┌─────────────────────────────┐
│ Post-Processing:            │
│ • Convert to MP3 if needed  │
│ • Normalize audio           │
│ • Set 16kHz sample rate     │
│ • Convert to mono           │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ Check File Size             │
└──────────┬──────────────────┘
           │
           ▼
     ┌─────┴─────┐
     │ Size <    │
     │ 25MB?     │
     └─────┬─────┘
      Yes  │  No
  ┌────────┴────────┐
  │                 │
  ▼                 ▼
┌─────────┐  ┌─────────────────┐
│ Ready   │  │ Split into      │
│ for API │  │ Chunks (10min   │
└────┬────┘  │ segments)       │
     │       └────────┬────────┘
     │                │
     └────────┬───────┘
              │
              ▼
┌─────────────────────────────┐
│ Save Metadata:              │
│ • File path                 │
│ • File size                 │
│ • Duration                  │
│ • Bitrate                   │
│ • Sample rate               │
└──────────┬──────────────────┘
           │
           ▼
         END
```

### File Splitting (if >25MB)
```python
def split_audio(input_file: str, chunk_duration: int = 600) -> List[str]:
    """
    Split audio into 10-minute chunks
    """
    chunks = []

    # Get total duration
    duration = get_audio_duration(input_file)
    num_chunks = math.ceil(duration / chunk_duration)

    for i in range(num_chunks):
        start_time = i * chunk_duration
        output_file = f"{input_file}_chunk_{i}.mp3"

        # Use ffmpeg to split
        subprocess.run([
            'ffmpeg',
            '-i', input_file,
            '-ss', str(start_time),
            '-t', str(chunk_duration),
            '-acodec', 'copy',
            output_file
        ])

        chunks.append(output_file)

    return chunks
```

---

## Transcription Workflow

### Input
```python
{
    "audio_file_path": "/tmp/audio/xxxxx.mp3",
    "language": "en",  # Optional
    "model": "whisper-1"
}
```

### Process Flow

```
START
  │
  ▼
┌─────────────────────────────┐
│ Validate Audio File:        │
│ • Exists?                   │
│ • Readable?                 │
│ • Valid format?             │
└──────────┬──────────────────┘
           │
           ▼
     ┌─────┴─────┐
     │ Valid?    │
     └─────┬─────┘
      Yes  │  No
  ┌────────┴────────┐
  │                 │
  ▼                 ▼
┌─────────┐  ┌─────────────┐
│Continue │  │ Return Error│
└────┬────┘  └─────────────┘
     │
     ▼
┌─────────────────────────────┐
│ Check File Size             │
└──────────┬──────────────────┘
           │
           ▼
     ┌─────┴─────┐
     │ Size <    │
     │ 25MB?     │
     └─────┬─────┘
      Yes  │  No
  ┌────────┴────────────┐
  │                     │
  ▼                     ▼
┌──────────┐   ┌────────────────┐
│ Single   │   │ Split into     │
│ Request  │   │ Multiple Files │
└────┬─────┘   └───────┬────────┘
     │                 │
     │         ┌───────┴────────┐
     │         │ For each chunk:│
     │         └───────┬────────┘
     │                 │
     └─────────────────┤
                       │
                       ▼
┌─────────────────────────────┐
│ Open Audio File (Binary)    │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ Call OpenAI Whisper API:    │
│ openai.Audio.transcribe()   │
│ • file: audio_file          │
│ • model: whisper-1          │
│ • language: en (optional)   │
│ • response_format: text     │
│ • temperature: 0.0          │
└──────────┬──────────────────┘
           │
           ▼
     ┌─────┴─────┐
     │ API Call  │
     │ Success?  │
     └─────┬─────┘
      Yes  │  No
  ┌────────┴────────────┐
  │                     │
  ▼                     ▼
┌──────────┐   ┌────────────────┐
│ Get      │   │ Check Error:   │
│ Transcript│   │ • Rate limit?  │
└────┬─────┘   │ • API down?    │
     │         │ • Bad file?    │
     │         └────────┬───────┘
     │                  │
     │                  ▼
     │         ┌────────────────┐
     │         │ Retry Logic:   │
     │         │ • Wait if rate │
     │         │   limited      │
     │         │ • Exponential  │
     │         │   backoff (3x) │
     │         └────────┬───────┘
     │              Yes │  No
     │         ┌────────┴────┐
     │         │             │
     │         ▼             ▼
     │    ┌────────┐  ┌─────────┐
     │    │ Retry  │  │ Mark    │
     │    └───┬────┘  │ Failed  │
     │        │       └─────────┘
     └────────┤
              │
              ▼
┌─────────────────────────────┐
│ If Multiple Chunks:         │
│ Concatenate Transcripts     │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ Quality Validation:         │
│ • Min length (500 words)    │
│ • Max gibberish ratio (10%) │
│ • Sentence coherence check  │
└──────────┬──────────────────┘
           │
           ▼
     ┌─────┴─────┐
     │ Quality   │
     │ OK?       │
     └─────┬─────┘
      Yes  │  No
  ┌────────┴──────────┐
  │                   │
  ▼                   ▼
┌──────────┐   ┌──────────────┐
│ Save     │   │ Flag for     │
│ Transcript│   │ Manual Review│
└────┬─────┘   └──────────────┘
     │
     ▼
┌─────────────────────────────┐
│ Calculate Cost:             │
│ duration_min * $0.006       │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ Save Metadata:              │
│ • transcript_text           │
│ • word_count                │
│ • duration                  │
│ • language_detected         │
│ • processing_time           │
│ • cost                      │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ Cleanup: Delete audio file  │
└──────────┬──────────────────┘
           │
           ▼
         END
```

### Retry Logic Implementation
```python
@retry(
    wait=wait_exponential(multiplier=1, min=2, max=60),
    stop=stop_after_attempt(3),
    retry=retry_if_exception_type((RateLimitError, NetworkError))
)
def transcribe_with_retry(audio_path: str) -> str:
    """Transcribe with automatic retry"""
    with open(audio_path, 'rb') as audio_file:
        response = openai.Audio.transcribe(
            model="whisper-1",
            file=audio_file,
            language="en",
            temperature=0.0
        )
    return response['text']
```

---

## Content Generation Workflow

### Input
```python
{
    "transcript": "Full transcript text...",
    "video_title": "Marketing Strategies 2025",
    "video_url": "https://youtube.com/watch?v=xxxxx"
}
```

### Process Flow

```
START
  │
  ▼
┌─────────────────────────────┐
│ Validate Transcript:        │
│ • Not empty?                │
│ • Min length (500 words)?   │
│ • Contains sentences?       │
└──────────┬──────────────────┘
           │
           ▼
     ┌─────┴─────┐
     │ Valid?    │
     └─────┬─────┘
      Yes  │  No
  ┌────────┴────────┐
  │                 │
  ▼                 ▼
┌─────────┐  ┌─────────────┐
│Continue │  │ Return Error│
└────┬────┘  └─────────────┘
     │
     ▼
┌─────────────────────────────┐
│ Truncate if Needed:         │
│ Max 50,000 chars            │
│ (Claude token limits)       │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ PARALLEL GENERATION:        │
│ ┌──────────┐ ┌────────────┐│
│ │ Thread 1 │ │ Thread 2   ││
│ │ Ebook    │ │ Guide      ││
│ └─────┬────┘ └──────┬─────┘│
└───────┼──────────────┼──────┘
        │              │
        ▼              ▼
┌──────────────┐ ┌───────────────┐
│ Generate     │ │ Generate      │
│ Ebook with   │ │ Guide with    │
│ Claude API   │ │ Claude API    │
└───────┬──────┘ └───────┬───────┘
        │                │
        ▼                ▼
┌──────────────┐ ┌───────────────┐
│ Ebook Prompt:│ │ Guide Prompt: │
│ • Executive  │ │ • Top 10      │
│   Summary    │ │   Insights    │
│ • Key        │ │ • Action      │
│   Concepts   │ │   Items       │
│ • Strategies │ └───────┬───────┘
│ • Guide      │         │
│ • Resources  │         │
└───────┬──────┘         │
        │                │
        ▼                ▼
┌──────────────┐ ┌───────────────┐
│ API Call:    │ │ API Call:     │
│ claude-3-5-  │ │ claude-3-5-   │
│ sonnet       │ │ sonnet        │
│ max_tokens:  │ │ max_tokens:   │
│ 4000         │ │ 2000          │
└───────┬──────┘ └───────┬───────┘
        │                │
        ▼                ▼
   ┌────┴────┐      ┌───┴────┐
   │Success? │      │Success?│
   └────┬────┘      └───┬────┘
    Yes │ No        Yes │ No
   ┌────┴───┐      ┌────┴───┐
   │        │      │        │
   ▼        ▼      ▼        ▼
┌─────┐ ┌──────┐ ┌────┐ ┌──────┐
│Save │ │Retry │ │Save│ │Retry │
│Text │ │(3x)  │ │Text│ │(3x)  │
└──┬──┘ └──┬───┘ └─┬──┘ └──┬───┘
   │       │       │       │
   └───┬───┘       └───┬───┘
       │               │
       │    WAIT FOR   │
       │     BOTH      │
       │               │
       └───────┬───────┘
               │
               ▼
┌─────────────────────────────┐
│ Validate Generated Content: │
│                             │
│ EBOOK:                      │
│ • Min 2000 words            │
│ • Has sections (# ##)       │
│ • Has structure             │
│                             │
│ GUIDE:                      │
│ • Min 500 words             │
│ • Has numbered items        │
│ • Has bold text             │
└──────────┬──────────────────┘
           │
           ▼
     ┌─────┴─────┐
     │ Both      │
     │ Valid?    │
     └─────┬─────┘
      Yes  │  No
  ┌────────┴────────┐
  │                 │
  ▼                 ▼
┌──────────┐ ┌──────────────┐
│ Proceed  │ │ Flag for     │
│          │ │ Manual Review│
└────┬─────┘ └──────────────┘
     │
     ▼
┌─────────────────────────────┐
│ Post-Process Content:       │
│ • Fix markdown formatting   │
│ • Clean up spacing          │
│ • Ensure heading hierarchy  │
│ • Add page break markers    │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ Calculate Costs:            │
│ • Input tokens used         │
│ • Output tokens used        │
│ • Total API cost            │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ Save Both Documents:        │
│ • {video_id}_ebook.md       │
│ • {video_id}_guide.md       │
└──────────┬──────────────────┘
           │
           ▼
         END
```

### Prompt Templates

**Ebook Prompt (Detailed)**:
```python
EBOOK_PROMPT = """Create a professional, comprehensive ebook based on this webinar transcript.

Webinar Title: {title}

Transcript:
{transcript}

Create a 10-15 page ebook with the following structure:

# {title}: Complete Guide

## Executive Summary
[1-2 paragraphs summarizing the main points and value]

## Introduction
[Context and background for the topic]

## Key Concepts

### Concept 1: [Title]
[Detailed explanation with examples]

### Concept 2: [Title]
[Detailed explanation with examples]

[Continue for 3-5 major concepts]

## Actionable Strategies

### Strategy 1: [Title]
**What it is:** [Brief description]
**How to implement:** [Step-by-step]
**Why it works:** [Explanation]

[Continue for 5-7 strategies]

## Real-World Applications

### Use Case 1: [Scenario]
[How to apply the concepts]

[Continue for 3-4 use cases]

## Implementation Guide

### Quick Start Checklist
- [ ] Step 1
- [ ] Step 2
[...]

### 30-60-90 Day Roadmap
**First 30 Days:**
- Action items

**Days 31-60:**
- Action items

**Days 61-90:**
- Action items

## Resources & Next Steps

### Recommended Tools
- Tool 1: Description
- Tool 2: Description

### Further Reading
- Resource 1
- Resource 2

### Getting Started
[Final call to action]

---

Format in clean Markdown. Make it valuable and actionable."""
```

**Guide Prompt (Concise)**:
```python
GUIDE_PROMPT = """Based on this webinar transcript, create a "Top 10 Key Insights" quick reference guide.

Webinar Title: {title}

Transcript:
{transcript}

# Top 10 Key Insights from "{title}"

## 1. [Insight Title]
**The Insight:** [2-3 sentences explaining the insight]

**Action Item:** [One specific thing to do]

## 2. [Insight Title]
[Same structure]

[Continue for all 10 insights]

---

Make each insight:
- Actionable and specific
- Valuable on its own
- Easy to understand
- Practical to implement

Format in Markdown."""
```

---

## PDF Rendering Workflow

*[Content continues with PDF Rendering, Email Delivery, Error Recovery workflows, and State Machine Diagram...]*

Would you like me to continue with the remaining workflows (PDF, Email, Error Recovery, State Machine), or should we proceed to the next phase (Types & Interfaces)?
