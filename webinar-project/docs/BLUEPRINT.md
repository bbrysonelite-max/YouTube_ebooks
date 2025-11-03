# Webinar-to-Ebook System - Complete Blueprint
## Clarifying The Actual Requirements

---

## THE CORRECT UNDERSTANDING

### What We're ACTUALLY Building:

```
YouTube Webinar Videos (NO transcript required)
    ↓
Download Audio
    ↓
AI Transcription (Whisper/Claude/Assembly AI)
    ↓
AI Content Generation (Claude → Ebook + Guide)
    ↓
PDF Generation (WeasyPrint)
    ↓
Email Delivery (SendGrid)
```

### KEY CORRECTION:
- ❌ OLD: Find videos that already have transcripts
- ✅ NEW: Find ANY videos and transcribe them ourselves with AI

---

## Core Questions to Answer

### 1. Video Selection
**Q**: What webinars do we target?
**Options**:
- A) Any webinar 20-120 min from YouTube search
- B) Specific channels/industries
- C) User provides video URLs

**Q**: Do we need contact emails upfront?
**Options**:
- A) Only process videos where we find emails
- B) Process all, find emails later
- C) User provides emails

### 2. Transcription Method
**Q**: Which AI transcription service?
**Options**:
- A) OpenAI Whisper API (best accuracy, $0.006/min)
- B) Assembly AI ($0.00025/sec)
- C) Google Cloud Speech-to-Text
- D) Download audio + use local Whisper

**Recommendation**: OpenAI Whisper API
- Industry-leading accuracy
- Handles accents/audio quality
- Simple API
- Cost: ~$0.36 per 1-hour webinar

### 3. Audio Extraction
**Q**: How do we get audio from YouTube?
**Options**:
- A) yt-dlp (download video, extract audio)
- B) YouTube Data API (if available)
- C) Third-party API services

**Recommendation**: yt-dlp
- Open source, reliable
- Extracts audio directly (no video download needed)
- Handles age restrictions, geo-blocking

### 4. Processing Scale
**Q**: How many webinars per batch?
**Current data**: 15 webinars with emails, 201 total scraped

**Processing time estimate per webinar**:
- Audio download: 2-5 min
- Transcription: 1-3 min (depending on service)
- AI ebook generation: 2-3 min
- PDF creation: 30 sec
- Email send: 5 sec
**Total**: ~10-15 min per webinar

**Batch of 15 webinars**: ~2.5-4 hours

### 5. Email Discovery
**Q**: How do we get contact emails?
**Current approach**: Regex from video descriptions (7.5% success rate)

**Better approaches**:
- A) Scrape channel "About" page
- B) Use paid email finder services (Hunter.io, Snov.io)
- C) Manual research for valuable targets
- D) Process videos first, find emails later

---

## Proposed Architecture

### System Layers

```
┌─────────────────────────────────────────────────────────┐
│  Layer 1: VIDEO DISCOVERY                               │
│  ┌─────────────────────────────────────────────────┐   │
│  │ • Apify YouTube Scraper                          │   │
│  │ • Filter: 20-120 min duration                    │   │
│  │ • Keywords: "webinar", industry terms            │   │
│  │ • Output: Video URLs + Metadata                  │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  Layer 2: EMAIL DISCOVERY (Parallel)                    │
│  ┌─────────────────────────────────────────────────┐   │
│  │ • Parse video descriptions                       │   │
│  │ • Scrape channel About page                      │   │
│  │ • Email finder API (optional)                    │   │
│  │ • Validate email format                          │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  Layer 3: AUDIO EXTRACTION                              │
│  ┌─────────────────────────────────────────────────┐   │
│  │ • yt-dlp: Download audio only                    │   │
│  │ • Format: MP3 or M4A                             │   │
│  │ • Quality: 128kbps (good for speech)             │   │
│  │ • Temp storage: /tmp/audio/{video_id}.mp3        │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  Layer 4: AI TRANSCRIPTION                              │
│  ┌─────────────────────────────────────────────────┐   │
│  │ • OpenAI Whisper API                             │   │
│  │ • Input: Audio file (< 25MB)                     │   │
│  │ • Output: Full text transcript                   │   │
│  │ • Handles: Multi-speaker, accents, noise         │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  Layer 5: CONTENT GENERATION                            │
│  ┌─────────────────────────────────────────────────┐   │
│  │ • Claude API: Generate ebook (10+ pages)         │   │
│  │ • Claude API: Generate guide (Top 10 insights)   │   │
│  │ • Markdown formatting                            │   │
│  │ • Professional structure                         │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  Layer 6: PDF RENDERING                                 │
│  ┌─────────────────────────────────────────────────┐   │
│  │ • Markdown → HTML (markdown2)                    │   │
│  │ • HTML → PDF (WeasyPrint)                        │   │
│  │ • Professional styling                           │   │
│  │ • Output: 2 PDFs per webinar                     │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  Layer 7: EMAIL DELIVERY                                │
│  ┌─────────────────────────────────────────────────┐   │
│  │ • Compose personalized email                     │   │
│  │ • Attach both PDFs (Base64)                      │   │
│  │ • Send via SendGrid API                          │   │
│  │ • Log delivery status                            │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

---

## Technology Stack

### Required Services
```
1. Apify (Video scraping)
   - Cost: Free tier or $49/month
   - Alternative: Manual YouTube search

2. OpenAI Whisper API (Transcription)
   - Cost: $0.006/minute of audio
   - 1-hour webinar = $0.36
   - 100 webinars = $36
   - Alternative: Local Whisper (free but slower)

3. Anthropic Claude API (Content generation)
   - Cost: $3 per 1M input tokens, $15 per 1M output tokens
   - Per ebook: ~$0.15
   - 100 webinars = $15

4. SendGrid (Email delivery)
   - Free: 100 emails/day
   - Pro: $19.95/month (40,000 emails)

5. Python Libraries
   - yt-dlp: Audio extraction
   - openai: Whisper API client
   - anthropic: Claude API client
   - weasyprint: PDF generation
   - requests: API calls
   - pandas: Data handling
```

### Total Cost Estimate
```
For 100 webinars:
- Transcription: $36
- AI generation: $15
- Email: Free (if <100/day) or $20/month
TOTAL: ~$51 for 100 webinars
```

---

## Data Flow

### Input Data
```json
{
  "video_url": "https://www.youtube.com/watch?v=xxxxx",
  "video_title": "Marketing Webinar 2025",
  "channel_name": "Marketing Experts",
  "duration": 3600,
  "email": "contact@marketingexperts.com"
}
```

### Processing Steps
```
1. Download audio → /tmp/audio/{video_id}.mp3
2. Transcribe → {video_id}_transcript.txt
3. Generate ebook → {video_id}_ebook.md
4. Generate guide → {video_id}_guide.md
5. Render PDFs → {video_id}_ebook.pdf, {video_id}_guide.pdf
6. Send email → SendGrid
7. Log results → processing_log.csv
8. Cleanup temp files
```

### Output Structure
```
output/
├── transcripts/
│   ├── video1_transcript.txt
│   └── video2_transcript.txt
├── ebooks/
│   ├── video1_ebook.pdf
│   └── video2_ebook.pdf
├── guides/
│   ├── video1_guide.pdf
│   └── video2_guide.pdf
└── logs/
    └── processing_log.csv
```

---

## Critical Success Factors

### Must Have
1. ✅ Audio extraction works reliably (yt-dlp)
2. ✅ Transcription accuracy >90% (Whisper)
3. ✅ AI-generated content is professional quality
4. ✅ PDFs render correctly with styling
5. ✅ Emails deliver successfully
6. ✅ Contact emails are valid

### Performance Targets
- Process 1 webinar in <15 minutes
- Success rate >90%
- Email delivery rate >95%
- System runs unattended

### Risk Mitigation
1. **YouTube blocking yt-dlp**: Use rotating IPs, add delays
2. **Audio quality issues**: Whisper handles well, but test
3. **Large audio files**: Split into chunks if needed
4. **API rate limits**: Implement exponential backoff
5. **Email bounces**: Validate before sending

---

## Phase 1: MVP (This Build)

### Scope
- Process 15 webinars with found emails
- Manual video URL list (no scraping)
- Basic error handling
- Single-threaded processing
- CSV logging

### Features
- Audio download (yt-dlp)
- AI transcription (Whisper)
- AI content generation (Claude)
- PDF creation (WeasyPrint)
- Email delivery (SendGrid)

### NOT in MVP
- Automated scraping (do manually)
- Parallel processing
- Database storage
- Web dashboard
- Analytics tracking
- Advanced email validation

### Success Criteria
- 15 webinars processed
- 10+ emails delivered successfully (>66% delivery)
- PDFs are professional quality
- Total processing time <4 hours

---

## Next Steps (In Order)

1. **Confirm Approach** ← YOU ARE HERE
   - Approve this blueprint
   - Clarify any requirements
   - Confirm technology choices

2. **Define Types & Interfaces**
   - Python dataclasses for all data models
   - Type hints throughout
   - Interface contracts

3. **Write Tests**
   - Unit tests for each component
   - Integration tests for pipeline
   - Mock external APIs

4. **Build PRD**
   - Detailed feature specifications
   - User stories
   - Acceptance criteria

5. **Implement Security**
   - Input validation
   - API key protection
   - Rate limiting
   - Error handling

6. **Build System**
   - Layer by layer
   - Test as we go
   - No broken windows

---

## Questions for You

1. **Transcription Service**: OpenAI Whisper API ($0.36/video) or local Whisper (free but slower)?

2. **Email Strategy**:
   - Process only videos where we found emails?
   - OR process all videos, find emails later?

3. **Video Source**:
   - Use the 15 videos we already have?
   - OR start fresh with new scrape?

4. **Budget**: Is ~$50 for 100 webinars acceptable?

5. **Timeline**: Do we build this tonight?

---

## Ready to Proceed?

Once you approve this blueprint and answer the questions, I'll:
1. Define all types and interfaces
2. Write comprehensive tests
3. Create the PRD
4. Implement with NO BROKEN WINDOWS

**No more context loss. No more wrong assumptions. We build it right.**
