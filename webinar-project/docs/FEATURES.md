# Feature Specifications
## Webinar-to-Ebook Automation System

---

## Feature Overview

| Feature ID | Feature Name | Priority | Status |
|------------|-------------|----------|--------|
| F001 | Video Discovery & Scraping | CRITICAL | Design |
| F002 | Email Extraction & Validation | CRITICAL | Design |
| F003 | Audio Download & Extraction | CRITICAL | Design |
| F004 | AI Transcription | CRITICAL | Design |
| F005 | AI Content Generation | CRITICAL | Design |
| F006 | PDF Rendering | CRITICAL | Design |
| F007 | Email Delivery | CRITICAL | Design |
| F008 | Progress Tracking & Logging | HIGH | Design |
| F009 | Error Handling & Retry | HIGH | Design |
| F010 | Batch Processing | HIGH | Design |

---

## F001: Video Discovery & Scraping

### Description
Search YouTube for webinar videos matching specific criteria and extract metadata.

### User Story
```
As a system
I need to find relevant webinar videos on YouTube
So that I can process them into ebooks
```

### Acceptance Criteria
- ✅ Search YouTube using keywords: "webinar", industry terms
- ✅ Filter videos by duration: 20-120 minutes
- ✅ Extract video metadata: URL, title, description, channel, duration
- ✅ Store results in structured format (CSV/Excel)
- ✅ Handle rate limiting from YouTube/Apify
- ✅ Support batch processing (50-200 videos)

### Technical Specifications

**Input Parameters**:
```python
{
    "keywords": List[str],           # ["webinar", "marketing webinar"]
    "min_duration": int,             # 1200 (20 minutes in seconds)
    "max_duration": int,             # 7200 (120 minutes in seconds)
    "max_results": int,              # 200
    "sort_by": str,                  # "relevance" | "upload_date" | "view_count"
    "language": str,                 # "en" (optional)
    "upload_date": str               # "today" | "week" | "month" | "year"
}
```

**Output Data**:
```python
{
    "video_id": str,                 # "dQw4w9WgXcQ"
    "video_url": str,                # Full YouTube URL
    "title": str,                    # Video title
    "description": str,              # Full description text
    "channel_name": str,             # Channel name
    "channel_url": str,              # Channel URL
    "duration_seconds": int,         # Duration in seconds
    "view_count": int,               # Number of views
    "upload_date": datetime,         # Upload timestamp
    "thumbnail_url": str             # Thumbnail image URL
}
```

**API Integration**:
- Service: Apify YouTube Scraper (`streamers/youtube-scraper`)
- Rate Limit: 10 requests/minute
- Error Handling: Retry with exponential backoff (3 attempts)
- Timeout: 300 seconds per request

**Success Metrics**:
- Successfully retrieve 90%+ of requested videos
- Processing time: <30 seconds per 50 videos
- Zero data corruption

---

## F002: Email Extraction & Validation

### Description
Extract contact email addresses from video descriptions and channel information.

### User Story
```
As a system
I need to find contact emails for video creators
So that I can send them the generated ebooks
```

### Acceptance Criteria
- ✅ Parse video descriptions for email addresses
- ✅ Scrape channel "About" page for business emails
- ✅ Validate email format (RFC 5322 compliance)
- ✅ Filter out no-reply/automated emails
- ✅ Handle multiple emails (select best one)
- ✅ Confidence scoring for extracted emails

### Technical Specifications

**Email Extraction Methods**:

1. **Video Description Parsing**:
```python
regex_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
```

2. **Channel About Page Scraping**:
```python
channel_url = f"https://www.youtube.com/{channel_id}/about"
# Parse "View email address" section
# Handle both public and hidden emails
```

3. **Email Validation**:
```python
def validate_email(email: str) -> Tuple[bool, float]:
    """
    Returns: (is_valid, confidence_score)
    Confidence: 0.0-1.0
    """
    # Format validation
    # Domain MX record check
    # Disposable email detection
    # Role-based email detection (info@, sales@)
```

**Blacklist Patterns**:
```python
INVALID_PATTERNS = [
    'noreply', 'no-reply', 'donotreply',
    'bounce', 'mailer-daemon',
    'postmaster', 'abuse'
]
```

**Email Selection Priority**:
```
1. Contact/Business email from channel About page (confidence: 0.9)
2. Email in video description with "contact" nearby (confidence: 0.8)
3. Email in video description (confidence: 0.6)
4. Generic channel email (confidence: 0.4)
```

**Output Data**:
```python
{
    "email": str,                    # "contact@example.com"
    "source": str,                   # "description" | "channel_about"
    "confidence": float,             # 0.0-1.0
    "extraction_method": str,        # "regex" | "scraping"
    "is_valid": bool,                # Format validation result
    "has_mx_record": bool,           # Domain has mail server
    "extracted_at": datetime         # Extraction timestamp
}
```

**Success Metrics**:
- Extract emails from 30%+ of videos
- Email validation accuracy: >95%
- False positive rate: <5%

---

## F003: Audio Download & Extraction

### Description
Download audio track from YouTube videos without downloading the full video.

### User Story
```
As a system
I need to extract audio from YouTube videos
So that I can transcribe them with AI
```

### Acceptance Criteria
- ✅ Download audio only (no video)
- ✅ Support multiple audio formats (MP3, M4A, WAV)
- ✅ Handle geo-restrictions and age gates
- ✅ Optimize file size for API upload (<25MB)
- ✅ Clean up temp files after processing
- ✅ Resume interrupted downloads

### Technical Specifications

**Tool**: yt-dlp (YouTube downloader)

**Download Configuration**:
```python
yt_dlp_options = {
    'format': 'bestaudio/best',      # Best audio quality
    'postprocessors': [{
        'key': 'FFmpegExtractAudio',
        'preferredcodec': 'mp3',
        'preferredquality': '128',    # 128kbps (good for speech)
    }],
    'outtmpl': '/tmp/audio/%(id)s.%(ext)s',
    'quiet': False,
    'no_warnings': False,
    'extract_audio': True,
    'keepvideo': False,               # Delete video after extraction
    'postprocessor_args': [
        '-ar', '16000',               # 16kHz sample rate
        '-ac', '1'                    # Mono channel
    ]
}
```

**File Size Optimization**:
```
Target: <25MB (Whisper API limit)
Bitrate: 128kbps
Sample Rate: 16kHz (sufficient for speech)
Channels: Mono

1-hour video → ~56MB original → ~7MB optimized
```

**Storage Structure**:
```
/tmp/audio/
├── {video_id}.mp3           # Downloaded audio
├── {video_id}.json          # Metadata
└── processing_lock          # Prevent concurrent downloads
```

**Error Handling**:
```python
# Retry scenarios
- Network timeout: Retry 3x with 30s delay
- Geo-restriction: Use proxy/VPN (optional)
- Age restriction: Use cookies (if available)
- Video unavailable: Mark as failed, skip
- Disk space: Check before download, cleanup old files
```

**Success Metrics**:
- Download success rate: >95%
- Average download time: <2 minutes per video
- Storage efficiency: <10MB per hour of audio

---

## F004: AI Transcription

### Description
Convert audio to text using OpenAI Whisper API with high accuracy.

### User Story
```
As a system
I need to convert audio to accurate text transcripts
So that I can generate ebooks from the content
```

### Acceptance Criteria
- ✅ Transcribe audio with >90% accuracy
- ✅ Handle multiple speakers
- ✅ Handle accents and background noise
- ✅ Support audio files up to 25MB
- ✅ Preserve timestamps (optional)
- ✅ Format output as clean text

### Technical Specifications

**API**: OpenAI Whisper API

**Request Format**:
```python
import openai

def transcribe_audio(audio_file_path: str) -> str:
    with open(audio_file_path, 'rb') as audio_file:
        transcript = openai.Audio.transcribe(
            model="whisper-1",
            file=audio_file,
            language="en",              # Optional: auto-detect if not specified
            response_format="text",     # "text" | "json" | "srt" | "vtt"
            temperature=0.0             # Deterministic output
        )
    return transcript
```

**File Size Handling**:
```python
# If audio > 25MB, split into chunks
def split_audio(file_path: str, chunk_duration: int = 600) -> List[str]:
    """Split audio into 10-minute chunks"""
    # Use ffmpeg to split
    # Transcribe each chunk
    # Concatenate results
```

**Output Format**:
```python
{
    "video_id": str,
    "transcript": str,              # Full text
    "word_count": int,              # Number of words
    "duration": float,              # Audio duration in seconds
    "language": str,                # Detected language
    "confidence": float,            # Overall confidence (if available)
    "processing_time": float,       # API processing time
    "cost": float,                  # API cost ($0.006/minute)
    "transcribed_at": datetime
}
```

**Cost Calculation**:
```python
# Whisper API: $0.006 per minute
duration_minutes = audio_duration_seconds / 60
cost = duration_minutes * 0.006

# Example:
# 60-minute webinar = $0.36
# 100 webinars = $36
```

**Quality Assurance**:
```python
def validate_transcript(transcript: str) -> bool:
    """Check transcript quality"""
    # Minimum length: 500 words
    # Maximum gibberish ratio: <10%
    # Coherence check using basic NLP
    return (
        len(transcript.split()) >= 500 and
        gibberish_ratio(transcript) < 0.1 and
        has_coherent_sentences(transcript)
    )
```

**Error Handling**:
```
- File too large: Auto-split and process
- API timeout: Retry with exponential backoff
- Invalid audio format: Convert using ffmpeg
- Poor audio quality: Flag for manual review
```

**Success Metrics**:
- Transcription accuracy: >90%
- Processing time: <3 minutes per hour of audio
- API uptime: >99.5%

---

## F005: AI Content Generation

### Description
Generate professional ebooks and guides from transcripts using Claude AI.

### User Story
```
As a system
I need to transform raw transcripts into polished ebooks
So that they provide value to webinar hosts
```

### Acceptance Criteria
- ✅ Generate comprehensive ebook (10-15 pages)
- ✅ Generate quick reference guide (2-3 pages)
- ✅ Professional formatting with markdown
- ✅ Accurate summary of webinar content
- ✅ Actionable insights and takeaways
- ✅ Consistent quality across all generations

### Technical Specifications

**API**: Anthropic Claude API (claude-3-5-sonnet-20241022)

**Ebook Generation**:
```python
ebook_prompt = f"""Create a professional, comprehensive ebook based on this webinar transcript.

Webinar Title: {title}

Transcript:
{transcript[:50000]}  # First 50K chars (within token limits)

Create a 10-15 page ebook with:

1. **Executive Summary** (1 page)
   - Overview of main topics
   - Key value propositions
   - Target audience

2. **Key Concepts** (3-5 pages)
   - Detailed explanations of main ideas
   - Supporting examples and data
   - Visual descriptions (we'll add images later)

3. **Actionable Strategies** (2-3 pages)
   - Step-by-step implementation guides
   - Best practices
   - Common pitfalls to avoid

4. **Real-World Applications** (2-3 pages)
   - Use cases and scenarios
   - Case studies (if mentioned)
   - Industry-specific tips

5. **Implementation Guide** (2 pages)
   - Quick start checklist
   - 30-60-90 day roadmap
   - Resources needed

6. **Resources & Next Steps** (1 page)
   - Recommended tools
   - Further reading
   - Contact information

Format in clean Markdown with:
- Proper heading hierarchy (# ## ###)
- Bullet points for lists
- Bold for emphasis
- Code blocks for examples (if applicable)
- Clean paragraph breaks

Make it valuable, professional, and actionable - something worth downloading.
"""

claude_api_call(
    model="claude-3-5-sonnet-20241022",
    max_tokens=4000,
    messages=[{"role": "user", "content": ebook_prompt}]
)
```

**Guide Generation**:
```python
guide_prompt = f"""Based on this webinar transcript, create a "Top 10 Key Insights" quick reference guide.

Webinar Title: {title}

Transcript:
{transcript[:50000]}

Create a concise guide with:

# Top 10 Key Insights from {title}

For each insight (numbered 1-10):
- **Insight Title**: Clear, compelling headline
- **Description**: 2-3 sentences explaining the insight
- **Action Item**: One specific thing to do with this insight

Make each insight:
- Actionable and specific
- Valuable on its own
- Easy to understand
- Practical to implement

Format in Markdown with clear structure.
"""

claude_api_call(
    model="claude-3-5-sonnet-20241022",
    max_tokens=2000,
    messages=[{"role": "user", "content": guide_prompt}]
)
```

**Output Format**:
```python
{
    "video_id": str,
    "ebook": {
        "content": str,              # Full markdown
        "word_count": int,
        "estimated_pages": int,
        "sections": List[str]        # Section titles
    },
    "guide": {
        "content": str,              # Full markdown
        "word_count": int,
        "insights_count": int        # Should be 10
    },
    "generation_time": float,        # Processing time
    "tokens_used": int,              # API tokens
    "cost": float,                   # API cost
    "generated_at": datetime
}
```

**Quality Validation**:
```python
def validate_generated_content(content: str, content_type: str) -> bool:
    """Validate AI-generated content"""
    if content_type == "ebook":
        return (
            len(content.split()) >= 2000 and  # Min 2000 words
            content.count('##') >= 5 and      # At least 5 sections
            '# ' in content                    # Has title
        )
    elif content_type == "guide":
        return (
            len(content.split()) >= 500 and   # Min 500 words
            content.count('**') >= 10         # At least 10 bold items
        )
```

**Cost Estimation**:
```python
# Claude 3.5 Sonnet:
# Input: $3 per 1M tokens
# Output: $15 per 1M tokens

# Average per webinar:
# Input: ~15K tokens (50K chars transcript)
# Output: ~3K tokens (ebook + guide)
# Cost: (15K * $3/1M) + (3K * $15/1M) = $0.045 + $0.045 = $0.09

# 100 webinars = $9
```

**Success Metrics**:
- Content quality score: >8/10 (manual review)
- Generation success rate: >98%
- Average generation time: <30 seconds per webinar

---

## F006: PDF Rendering

### Description
Convert markdown content to professionally-styled PDF documents.

### User Story
```
As a system
I need to create polished PDF files from markdown
So that recipients get professional-looking ebooks
```

### Acceptance Criteria
- ✅ Convert markdown to HTML correctly
- ✅ Apply professional styling (fonts, colors, spacing)
- ✅ Handle page breaks appropriately
- ✅ Render special characters correctly
- ✅ Optimize file size (<5MB per PDF)
- ✅ Ensure cross-platform compatibility

### Technical Specifications

**Libraries**:
- `markdown2`: Markdown → HTML conversion
- `WeasyPrint`: HTML → PDF rendering

**PDF Generation Pipeline**:
```python
def markdown_to_pdf(markdown_content: str, output_path: str) -> str:
    """Convert markdown to styled PDF"""

    # Step 1: Markdown → HTML
    html_content = markdown2.markdown(
        markdown_content,
        extras=[
            'fenced-code-blocks',
            'tables',
            'break-on-newline',
            'header-ids'
        ]
    )

    # Step 2: Add CSS styling
    html_with_style = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            {PDF_STYLES}
        </style>
    </head>
    <body>
        {html_content}
    </body>
    </html>
    """

    # Step 3: HTML → PDF
    HTML(string=html_with_style).write_pdf(
        output_path,
        stylesheets=[CSS('string', PDF_STYLES)]
    )

    return output_path
```

**PDF Styling**:
```css
PDF_STYLES = """
@page {
    size: Letter;
    margin: 1in;

    @top-right {
        content: "Page " counter(page);
        font-size: 10pt;
        color: #666;
    }
}

body {
    font-family: 'Georgia', 'Times New Roman', serif;
    font-size: 11pt;
    line-height: 1.6;
    color: #333;
    max-width: 6.5in;
    margin: 0 auto;
}

h1 {
    font-size: 24pt;
    color: #2c3e50;
    border-bottom: 3px solid #3498db;
    padding-bottom: 10pt;
    margin-top: 0;
    margin-bottom: 20pt;
    page-break-after: avoid;
}

h2 {
    font-size: 18pt;
    color: #34495e;
    margin-top: 30pt;
    margin-bottom: 15pt;
    page-break-after: avoid;
}

h3 {
    font-size: 14pt;
    color: #7f8c8d;
    margin-top: 20pt;
    margin-bottom: 10pt;
}

p {
    margin: 10pt 0;
    text-align: justify;
}

ul, ol {
    margin-left: 20pt;
    margin-bottom: 15pt;
}

li {
    margin-bottom: 5pt;
}

strong {
    color: #2c3e50;
    font-weight: 600;
}

code {
    background-color: #f4f4f4;
    padding: 2pt 4pt;
    font-family: 'Courier New', monospace;
    font-size: 10pt;
}

blockquote {
    border-left: 4pt solid #3498db;
    padding-left: 15pt;
    margin-left: 0;
    font-style: italic;
    color: #555;
}

.page-break {
    page-break-before: always;
}
"""
```

**Output Specifications**:
```python
{
    "file_path": str,                # "/output/ebooks/video_123_ebook.pdf"
    "file_size_bytes": int,          # File size
    "file_size_mb": float,           # Human-readable size
    "page_count": int,               # Number of pages
    "pdf_version": str,              # "1.7"
    "creation_date": datetime,
    "metadata": {
        "title": str,
        "author": str,               # "AI Generated via Claude"
        "subject": str,              # "Webinar Summary"
        "creator": str               # "Webinar Automation System"
    }
}
```

**Quality Checks**:
```python
def validate_pdf(pdf_path: str) -> bool:
    """Validate generated PDF"""
    # File exists and readable
    # File size reasonable (<10MB)
    # Valid PDF format
    # Page count > 0
    # No rendering errors
```

**Success Metrics**:
- PDF generation success rate: >99%
- Average file size: 2-4MB
- Rendering time: <10 seconds per PDF
- Zero formatting errors

---

## F007: Email Delivery

### Description
Send personalized emails with PDF attachments to webinar hosts via SendGrid.

### User Story
```
As a system
I need to email the generated ebooks to video creators
So that they receive value from their content
```

### Acceptance Criteria
- ✅ Compose personalized email for each recipient
- ✅ Attach both PDFs (ebook + guide)
- ✅ Send via SendGrid API
- ✅ Track delivery status
- ✅ Handle bounces and failures
- ✅ Respect rate limits (100 emails/day free tier)

### Technical Specifications

**Email Template**:
```python
def compose_email(
    recipient_email: str,
    video_title: str,
    ebook_path: str,
    guide_path: str
) -> dict:
    """Generate email content"""

    subject = f"Free Professional Ebook from Your Webinar: {video_title}"

    html_body = f"""
    <!DOCTYPE html>
    <html>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto;">

        <h2 style="color: #2c3e50;">Hi there!</h2>

        <p>I watched your webinar "<strong>{video_title}</strong>" and was so impressed that I created something special for you.</p>

        <p>I've transformed your webinar into two professional resources:</p>

        <ul style="margin: 20px 0;">
            <li><strong>Comprehensive Ebook</strong> (10-15 pages) - A deep-dive into your content with actionable strategies</li>
            <li><strong>Top 10 Insights Guide</strong> (2-3 pages) - Quick-reference summary of key takeaways</li>
        </ul>

        <p>Both are attached to this email as PDF files.</p>

        <h3 style="color: #34495e; margin-top: 30px;">Why did I do this?</h3>

        <p>I help webinar hosts like you turn their content into valuable lead magnets. These ebooks can:</p>

        <ul style="margin: 20px 0;">
            <li>Capture emails from your audience</li>
            <li>Extend the life of your webinar content</li>
            <li>Position you as a thought leader</li>
            <li>Drive more engagement and conversions</li>
        </ul>

        <p style="background-color: #f8f9fa; padding: 15px; border-left: 4px solid #3498db; margin: 20px 0;">
            <strong>This one is free</strong> - my gift to you for creating valuable content.
        </p>

        <p>If you'd like me to create more ebooks from your other webinars, or want to discuss how this can fit into your marketing strategy, just reply to this email.</p>

        <p style="margin-top: 40px;">
            Best regards,<br>
            <strong>Brent</strong><br>
            <a href="mailto:{sender_email}" style="color: #3498db;">{sender_email}</a>
        </p>

        <hr style="border: none; border-top: 1px solid #eee; margin: 30px 0;">

        <p style="font-size: 12px; color: #999;">
            This email was sent because we processed your public webinar video on YouTube.
            If you'd prefer not to receive these, simply reply and let me know.
        </p>

    </body>
    </html>
    """

    return {
        "subject": subject,
        "html_body": html_body,
        "text_body": strip_html(html_body)  # Plain text version
    }
```

**SendGrid Integration**:
```python
def send_email_sendgrid(
    to_email: str,
    subject: str,
    html_content: str,
    attachments: List[dict]
) -> dict:
    """Send email via SendGrid API"""

    url = "https://api.sendgrid.com/v3/mail/send"

    headers = {
        "Authorization": f"Bearer {SENDGRID_API_KEY}",
        "Content-Type": "application/json"
    }

    # Encode attachments as base64
    encoded_attachments = []
    for att in attachments:
        with open(att['path'], 'rb') as f:
            content = base64.b64encode(f.read()).decode()
            encoded_attachments.append({
                "content": content,
                "filename": att['filename'],
                "type": att['content_type'],
                "disposition": "attachment"
            })

    data = {
        "personalizations": [{
            "to": [{"email": to_email}],
            "subject": subject
        }],
        "from": {
            "email": FROM_EMAIL,
            "name": FROM_NAME
        },
        "reply_to": {
            "email": REPLY_TO_EMAIL
        },
        "content": [{
            "type": "text/html",
            "value": html_content
        }],
        "attachments": encoded_attachments,
        "tracking_settings": {
            "click_tracking": {"enable": True},
            "open_tracking": {"enable": True}
        },
        "mail_settings": {
            "sandbox_mode": {"enable": False}
        }
    }

    response = requests.post(url, json=data, headers=headers)

    return {
        "status_code": response.status_code,
        "message_id": response.headers.get('X-Message-Id'),
        "success": response.status_code == 202
    }
```

**Rate Limiting**:
```python
class RateLimiter:
    """Enforce SendGrid rate limits"""

    def __init__(self, max_per_hour: int = 100):
        self.max_per_hour = max_per_hour
        self.sent_times = []

    def can_send(self) -> bool:
        """Check if we can send another email"""
        now = datetime.now()
        one_hour_ago = now - timedelta(hours=1)

        # Remove old entries
        self.sent_times = [t for t in self.sent_times if t > one_hour_ago]

        return len(self.sent_times) < self.max_per_hour

    def wait_time(self) -> int:
        """Seconds to wait before next send"""
        if self.can_send():
            return 0

        oldest = min(self.sent_times)
        wait_until = oldest + timedelta(hours=1)
        return (wait_until - datetime.now()).total_seconds()
```

**Delivery Tracking**:
```python
{
    "delivery_id": str,              # Unique ID
    "video_id": str,
    "recipient_email": str,
    "subject": str,
    "sent_at": datetime,
    "sendgrid_message_id": str,
    "status": str,                   # "queued" | "sent" | "delivered" | "bounced" | "failed"
    "bounce_reason": str,            # If bounced
    "opened_at": datetime,           # If opened
    "clicked_at": datetime,          # If clicked
    "attachments": [
        {"filename": str, "size": int}
    ]
}
```

**Error Handling**:
```
- Invalid email: Skip, log error
- Rate limit exceeded: Wait, then retry
- SendGrid API error: Retry 3x with backoff
- Bounce: Mark email invalid, don't retry
- Attachment too large: Compress or split
```

**Success Metrics**:
- Delivery rate: >95%
- Open rate: >20% (tracked)
- Bounce rate: <3%
- Spam complaint rate: <0.1%

---

## F008: Progress Tracking & Logging

### Description
Track processing progress and log all operations for debugging and analysis.

### User Story
```
As a system operator
I need to monitor processing progress and review logs
So that I can ensure the system runs correctly and debug issues
```

### Acceptance Criteria
- ✅ Log all major operations with timestamps
- ✅ Track progress for each video (steps completed)
- ✅ Generate processing summary report
- ✅ Store logs in CSV and JSON formats
- ✅ Include error details for failures
- ✅ Real-time console output

### Technical Specifications

**Logging Structure**:
```python
# CSV Log Format
{
    "timestamp": datetime,
    "video_id": str,
    "video_title": str,
    "step": str,                    # "download" | "transcribe" | "generate" | "render" | "send"
    "status": str,                  # "started" | "success" | "failed"
    "duration_seconds": float,
    "error_message": str,
    "details": str                  # JSON string with additional info
}
```

**Progress Tracking**:
```python
class ProcessingTracker:
    """Track video processing progress"""

    def __init__(self):
        self.videos = {}

    def start_video(self, video_id: str):
        self.videos[video_id] = {
            "status": "processing",
            "started_at": datetime.now(),
            "steps": {
                "audio_download": False,
                "transcription": False,
                "ebook_generation": False,
                "guide_generation": False,
                "pdf_rendering": False,
                "email_sent": False
            },
            "errors": []
        }

    def complete_step(self, video_id: str, step: str):
        self.videos[video_id]["steps"][step] = True
        self.save_progress()

    def mark_failed(self, video_id: str, error: str):
        self.videos[video_id]["status"] = "failed"
        self.videos[video_id]["errors"].append(error)
        self.save_progress()

    def get_summary(self) -> dict:
        """Generate progress summary"""
        total = len(self.videos)
        completed = sum(1 for v in self.videos.values() if v["status"] == "complete")
        failed = sum(1 for v in self.videos.values() if v["status"] == "failed")

        return {
            "total": total,
            "completed": completed,
            "failed": failed,
            "in_progress": total - completed - failed,
            "success_rate": (completed / total * 100) if total > 0 else 0
        }
```

**Console Output**:
```python
def print_progress(video_id: str, step: str, status: str):
    """Real-time console feedback"""

    icons = {
        "started": "⏳",
        "success": "✅",
        "failed": "❌"
    }

    step_names = {
        "audio_download": "Downloading audio",
        "transcription": "Transcribing with AI",
        "ebook_generation": "Generating ebook",
        "guide_generation": "Generating guide",
        "pdf_rendering": "Creating PDFs",
        "email_sent": "Sending email"
    }

    icon = icons.get(status, "⚙️")
    step_name = step_names.get(step, step)

    print(f"{icon} [{video_id}] {step_name}... {status}")
```

**Final Report**:
```python
def generate_final_report() -> str:
    """Generate human-readable summary"""

    summary = tracker.get_summary()

    report = f"""
    ╔══════════════════════════════════════════════════════════╗
    ║           PROCESSING COMPLETE - FINAL REPORT             ║
    ╚══════════════════════════════════════════════════════════╝

    📊 SUMMARY:
    • Total videos: {summary['total']}
    • ✅ Successful: {summary['completed']}
    • ❌ Failed: {summary['failed']}
    • ⏳ In Progress: {summary['in_progress']}
    • 📈 Success Rate: {summary['success_rate']:.1f}%

    ⏱️  TIMING:
    • Started: {start_time}
    • Completed: {end_time}
    • Duration: {total_duration}
    • Average per video: {avg_per_video}

    💰 COSTS:
    • Transcription: ${transcription_cost:.2f}
    • AI Generation: ${generation_cost:.2f}
    • Email: ${email_cost:.2f}
    • Total: ${total_cost:.2f}

    📁 OUTPUT:
    • Ebooks: {ebook_count} PDFs
    • Guides: {guide_count} PDFs
    • Emails sent: {email_count}
    • Logs: processing_log.csv

    ╔══════════════════════════════════════════════════════════╗
    """

    return report
```

---

## F009: Error Handling & Retry Logic

### Description
Robust error handling with automatic retry for transient failures.

### Acceptance Criteria
- ✅ Categorize errors by type and severity
- ✅ Automatic retry for transient errors
- ✅ Exponential backoff for API rate limits
- ✅ Detailed error logging
- ✅ Graceful degradation
- ✅ Manual intervention notifications

### Technical Specifications

**Error Categories**:
```python
class ErrorType(Enum):
    NETWORK = "network"              # Retry with backoff
    RATE_LIMIT = "rate_limit"        # Wait and retry
    INVALID_DATA = "invalid_data"    # Skip, log error
    API_ERROR = "api_error"          # Retry 3x
    SYSTEM_ERROR = "system_error"    # Stop, alert
```

**Retry Logic**:
```python
def retry_with_backoff(
    func: Callable,
    max_attempts: int = 3,
    initial_delay: int = 1,
    max_delay: int = 60
) -> Any:
    """Exponential backoff retry"""

    for attempt in range(max_attempts):
        try:
            return func()
        except Exception as e:
            if attempt == max_attempts - 1:
                raise

            delay = min(initial_delay * (2 ** attempt), max_delay)

            logger.warning(
                f"Attempt {attempt + 1}/{max_attempts} failed: {e}. "
                f"Retrying in {delay}s..."
            )

            time.sleep(delay)
```

**Error Recovery**:
```python
# Video processing with error handling
def process_video_safe(video_data: dict) -> dict:
    """Process video with comprehensive error handling"""

    result = {
        "video_id": video_data["video_id"],
        "status": "pending",
        "errors": [],
        "completed_steps": []
    }

    try:
        # Step 1: Download audio
        try:
            audio_path = download_audio(video_data["url"])
            result["completed_steps"].append("audio_download")
        except Exception as e:
            result["errors"].append(f"Audio download failed: {e}")
            result["status"] = "failed"
            return result

        # Step 2: Transcribe
        try:
            transcript = retry_with_backoff(
                lambda: transcribe_audio(audio_path)
            )
            result["completed_steps"].append("transcription")
        except Exception as e:
            result["errors"].append(f"Transcription failed: {e}")
            result["status"] = "failed"
            return result

        # Continue for remaining steps...

        result["status"] = "complete"

    except SystemError as e:
        logger.critical(f"System error: {e}")
        result["status"] = "system_error"

    finally:
        # Cleanup temp files
        cleanup_temp_files(video_data["video_id"])

    return result
```

---

## F010: Batch Processing

### Description
Process multiple webinars sequentially with configurable batch size.

### Acceptance Criteria
- ✅ Load video list from CSV/Excel
- ✅ Process videos one at a time (sequential)
- ✅ Configurable delays between videos
- ✅ Resume from failure point
- ✅ Progress checkpointing
- ✅ Batch summary report

### Technical Specifications

**Batch Configuration**:
```python
BATCH_CONFIG = {
    "batch_size": 15,                # Videos per batch
    "delay_between_videos": 10,      # Seconds
    "checkpoint_interval": 5,        # Save progress every N videos
    "max_concurrent": 1,             # Sequential processing
    "resume_on_failure": True
}
```

**Batch Processing**:
```python
def process_batch(video_list: List[dict]) -> dict:
    """Process multiple videos sequentially"""

    results = {
        "total": len(video_list),
        "processed": 0,
        "successful": 0,
        "failed": 0,
        "videos": []
    }

    for i, video in enumerate(video_list):
        print(f"\n{'='*60}")
        print(f"Processing {i+1}/{len(video_list)}: {video['title']}")
        print(f"{'='*60}\n")

        # Process video
        result = process_video_safe(video)
        results["videos"].append(result)
        results["processed"] += 1

        if result["status"] == "complete":
            results["successful"] += 1
        else:
            results["failed"] += 1

        # Save checkpoint
        if (i + 1) % BATCH_CONFIG["checkpoint_interval"] == 0:
            save_checkpoint(results)

        # Delay before next video
        if i < len(video_list) - 1:
            time.sleep(BATCH_CONFIG["delay_between_videos"])

    return results
```

---

## Success Metrics Summary

| Feature | Target | Measurement |
|---------|--------|-------------|
| Video Discovery | 90%+ success | Videos retrieved vs requested |
| Email Extraction | 30%+ rate | Emails found vs videos |
| Audio Download | 95%+ success | Downloads vs attempts |
| Transcription | 90%+ accuracy | Manual QA sampling |
| Content Generation | 98%+ success | Generated vs attempted |
| PDF Rendering | 99%+ success | PDFs created vs attempted |
| Email Delivery | 95%+ rate | Delivered vs sent |
| Overall Pipeline | 85%+ success | End-to-end completions |

---

## Next: Workflow Documentation

Features defined. Now documenting detailed workflows.
