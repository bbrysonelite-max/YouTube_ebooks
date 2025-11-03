# Final System Specification
## Webinar-to-Ebook Automation - Production Ready

**Version**: 2.0 (Complete)
**Date**: 2025-11-03
**Status**: Ready for Implementation

---

## System Goal

Build a reliable workflow (web-app quality) that, every day, finds YouTube webinars published in the last 1–30 days, filters to videos ≥20 minutes, gets an English transcript (use public captions if available; otherwise skip), packages two assets (a polished PDF ebook + a Top-10 Insights PDF), and emails both to the webinar host with a succinct offer ($1,000 per webinar or $4,500 unlimited/month).

**Target Throughput**: 200 webinars/day

---

## Technology Stack (Single Choices - NO Alternatives)

### Core Stack
- **Discovery**: YouTube Data API v3 (`search.list` + `videos.list`)
- **Transcript**: `youtube-transcript-api` (public captions only)
- **Classification**: LLM mapping → NAICS sectors
- **Content Generation**: OpenAI LLM (summaries, insights, structure)
- **PDF Rendering**: WeasyPrint (HTML → PDF)
- **Email Discovery**: Hunter.io (Domain Search / Email Finder + Verifier)
- **Email Sending**: Mailgun (SPF, DKIM, DMARC, One-Click Unsubscribe)
- **Orchestration**: Temporal Cloud (durable, retryable workflows)
- **Storage**: PostgreSQL (metadata) + AWS S3 (assets)

---

## Inputs

### Configuration
- `day_window`: integer [1..30] (default 30)
- `industries`: array of NAICS sector names or "all"
- `daily_cap`: integer (default 200)
- `min_duration_min`: 20 (fixed)

### Hard Filters
1. **Title/Description Intent**: Must contain `webinar|webcast|masterclass|workshop|replay|virtual event|summit` (case-insensitive)
2. **Duration**: ≥20 minutes (via `videoDuration=long` + verify with `videos.list`)
3. **Date Range**: `publishedAt` ∈ [now - day_window, now]
4. **Captions**: English captions present (skip if missing in MVP)

---

## Outputs (Per Video)

### Generated Assets
- **UID**: Zero-padded 5 digits (00001..99999) assigned sequentially
- **transcript.json**: Timestamps + speaker turns (heuristics) + language code
- **ebook.pdf**: 30-60 pages, brand-neutral
- **top10.pdf**: 2-6 pages
- **host_email**: Verified, confidence score
- **mail_status**: + message-ID after send
- **s3_links**: Pre-signed URLs (3-7 days expiry)

---

## Architecture (Scales to 200/day)

### Temporal Workflow Steps

```
1. Ingest Worker (Discovery)
   ├─ Build queries per industry
   ├─ search.list (paged) → video IDs
   ├─ videos.list → confirm duration + contentDetails.duration
   └─ Keep only videos: 1-30 days old & ≥20 min

2. Transcript Worker
   ├─ Try youtube-transcript-api
   └─ Skip if missing/unsupported (MVP)

3. LLM Worker
   ├─ Clean transcript → executive summary
   ├─ Chapterization with timestamps
   ├─ Pull quotes with timestamps
   ├─ Top-10 insights (timestamp + "why it matters" + action)
   └─ Classify into NAICS sector

4. PDF Worker
   ├─ Render ebook.pdf via WeasyPrint (HTML templates)
   └─ Render top10.pdf via WeasyPrint

5. Enrichment Worker
   ├─ Parse description for website
   ├─ Hunter.io Domain Search/Email Finder
   ├─ Hunter.io Email Verifier
   └─ If <70% confidence, skip send

6. S3 Upload Worker
   ├─ Upload ebook.pdf to S3
   ├─ Upload top10.pdf to S3
   └─ Generate pre-signed GET URLs (7 days expiry)

7. Send Worker
   ├─ Mailgun API send with compliant headers
   ├─ One-click unsubscribe + List-Unsubscribe headers
   ├─ Idempotency: UID + email ensures exactly-once
   └─ Log message-ID + status

8. Tracking Worker
   └─ Update PostgreSQL with all metadata + status
```

### Exactly-Once Guarantee
- UID + idempotency keys guard email step
- Temporal ensures retries without duplicates

---

## Data Model (PostgreSQL)

### Tables

#### videos
```sql
CREATE TABLE videos (
    uid VARCHAR(5) PRIMARY KEY,          -- 00001-99999
    youtube_id VARCHAR(20) UNIQUE NOT NULL,
    title TEXT NOT NULL,
    channel TEXT NOT NULL,
    published_at TIMESTAMP NOT NULL,
    duration_sec INTEGER NOT NULL,
    industry_naics VARCHAR(10),
    has_captions BOOLEAN DEFAULT FALSE,
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

#### transcripts
```sql
CREATE TABLE transcripts (
    uid VARCHAR(5) PRIMARY KEY REFERENCES videos(uid),
    lang VARCHAR(5) NOT NULL,
    body_json JSONB NOT NULL,           -- Full transcript with timestamps
    char_len INTEGER NOT NULL,
    hash VARCHAR(64) UNIQUE NOT NULL,   -- For deduplication
    created_at TIMESTAMP DEFAULT NOW()
);
```

#### assets
```sql
CREATE TABLE assets (
    uid VARCHAR(5) PRIMARY KEY REFERENCES videos(uid),
    ebook_url TEXT NOT NULL,            -- S3 pre-signed URL
    insights_url TEXT NOT NULL,         -- S3 pre-signed URL
    s3_bucket VARCHAR(100) NOT NULL,
    s3_ebook_key TEXT NOT NULL,
    s3_insights_key TEXT NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);
```

#### contacts
```sql
CREATE TABLE contacts (
    uid VARCHAR(5) PRIMARY KEY REFERENCES videos(uid),
    email VARCHAR(255) NOT NULL,
    confidence DECIMAL(3,2) NOT NULL,   -- 0.00-1.00
    source VARCHAR(50) NOT NULL,         -- 'hunter_domain', 'hunter_finder', 'description'
    verified_bool BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);
```

#### emails
```sql
CREATE TABLE emails (
    uid VARCHAR(5) PRIMARY KEY REFERENCES videos(uid),
    message_id VARCHAR(255) UNIQUE NOT NULL,
    to_email VARCHAR(255) NOT NULL,
    subject TEXT NOT NULL,
    sent_at TIMESTAMP NOT NULL,
    bounced_bool BOOLEAN DEFAULT FALSE,
    opened_bool BOOLEAN DEFAULT FALSE,
    clicked_bool BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### UID Generation
```sql
-- Create sequence
CREATE SEQUENCE job_seq START 1;

-- Generate UID
SELECT LPAD(nextval('job_seq')::text, 5, '0');
-- Returns: '00001', '00002', ...
```

---

## Deliverables Specification

### Ebook (PDF) - 30-60 Pages

**Structure**:
1. **Cover Page**
   - Video title
   - Channel name
   - Publish date
   - UID (00001)

2. **Executive Summary** (1 page)
   - Key themes
   - Main takeaways
   - Value proposition

3. **Table of Contents**
   - Auto-generated with page numbers
   - Time ranges for each chapter

4. **Chapters** (with timestamp gutters)
   - 5-8 chapters based on content flow
   - Each chapter shows time range (e.g., "0:00 - 15:30")
   - Proper paragraph breaks
   - Pull quotes with timestamps

5. **Key Quotes Section**
   - Highlighted quotes from the webinar
   - Each with timestamp + link to timecode

6. **"What This Means" Bullets**
   - Actionable insights after each chapter
   - 3-5 bullets explaining practical implications

7. **Final CTA**
   - Encouragement to apply learnings
   - Link back to original webinar

**Styling**:
- Brand-neutral (no specific company branding)
- Professional typography
- Consistent margins and spacing
- Page numbers
- Header/footer with UID

### Top-10 Insights Guide (PDF) - 2-6 Pages

**Structure**:
1. **Cover Page**
   - "Top 10 Insights from [Webinar Title]"
   - Channel name
   - UID

2. **Ranked Insights** (1-2 pages each)
   For each insight (1-10):
   - **Short Label**: "Insight #1: [Title]"
   - **Supporting Lines**: 2-3 sentences explaining the insight
   - **Pull Quote**: Direct quote with timestamp
   - **Actionable Next Step**: 1 concrete action to take

**Example Insight**:
```
Insight #3: Email Marketing Renaissance

With iOS privacy changes and the decline of third-party cookies,
owned media like email lists are more valuable than ever. Building
and nurturing your email list is no longer optional—it's essential
for sustainable growth.

"Email marketing is experiencing a renaissance. Build your list.
Segment intelligently. Personalize relentlessly." [12:45]

→ Action: Audit your current email collection points and add at
least 2 new opt-in opportunities across your digital properties
this week.
```

**Styling**:
- Clean, scannable layout
- Numbered list format
- Timestamp badges
- Action items highlighted
- Professional but approachable

---

## Email Template (Exact Specification)

### Subject Line
```
We turned your webinar into a polished ebook + insights (preview)
```

### Body
```html
Hi {FirstName},

Your webinar "{WebinarTitle}" was outstanding. I thought you'd
appreciate two finished assets you can use as a lead magnet for
your next event:

• Ebook: {ebook_presigned_url}
• Top-10 Insights: {insights_presigned_url}

Both are professionally designed and ready to use immediately.

If you want this done for every webinar you publish:
- $1,000 per webinar, OR
- $4,500/month unlimited plan (better if you publish regularly)

Reply here and we'll set it up.

Best regards,
{YourName}
{Company}
{Website}

P.S. These links expire in 7 days. Download and save your copies now.

---

This email was sent to the host of the webinar at {VideoURL}.
Analysis provided under fair use. Not for resale.

[One-Click Unsubscribe]
{PostalAddress}
```

### Headers (Mailgun Configuration)
```
List-Unsubscribe: <https://yourdomain.com/unsubscribe?id={uid}>
List-Unsubscribe-Post: List-Unsubscribe=One-Click
From: {YourName} <noreply@mg.yourdomain.com>
Reply-To: {your-actual-email}@yourdomain.com
```

---

## Compliance Requirements

### YouTube ToS
- ✅ Use only public captions (no media downloading)
- ✅ Link back to original video in PDFs and email
- ✅ Send assets only to creator (not public redistribution)
- ✅ Include "Analysis provided under fair use / not for resale" disclaimer

### Email Compliance (Gmail/Yahoo 2024+ Rules)
- ✅ SPF: Configured on sending domain
- ✅ DKIM: Mailgun signatures
- ✅ DMARC: `p=none` + alignment
- ✅ One-Click Unsubscribe: RFC 8058 headers
- ✅ Spam Rate: <0.3% (monitored via Postmaster Tools)
- ✅ CAN-SPAM: Postal address + unsubscribe link

---

## API Dependencies & Keys Needed

### Required API Keys
1. **Google Cloud Project**
   - YouTube Data API v3 key
   - Quota: 10,000 units/day default (request increase for 200/day)

2. **Hunter.io**
   - API key (Domain Search, Email Finder, Email Verifier)
   - Plan: Starter (~$49/month for 1,000 searches)

3. **Mailgun**
   - API key
   - Dedicated sending domain: `mg.yourdomain.com`
   - SPF, DKIM, DMARC configured

4. **OpenAI**
   - API key (GPT-4 for summaries/insights)
   - Estimated cost: ~$0.10-0.15 per video

5. **AWS**
   - Access credentials for S3
   - Bucket: `webinar-ebooks-production`
   - Region: us-east-1 (or your preference)

6. **Temporal Cloud**
   - Namespace credentials
   - Plan: Standard (for production workflows)

---

## Operational Checklist

### Phase 1: Provisioning (Day 1-3)
- [ ] Create Google Cloud project + enable YouTube Data API v3
- [ ] Generate API keys for YouTube, Hunter, OpenAI, Mailgun
- [ ] Set up AWS S3 bucket with pre-signed URL policy
- [ ] Provision Temporal Cloud namespace
- [ ] Set up PostgreSQL database (RDS or similar)
- [ ] Configure Mailgun sending domain with SPF/DKIM/DMARC
- [ ] Start domain warm-up (15-20 emails/day for 2-3 weeks)

### Phase 2: Development (Day 4-10)
- [ ] Build Temporal workflows (discovery → transcribe → generate → send)
- [ ] Implement YouTube discovery worker
- [ ] Implement transcript worker (youtube-transcript-api)
- [ ] Implement LLM worker (OpenAI prompts)
- [ ] Build HTML templates for WeasyPrint
- [ ] Implement PDF rendering worker
- [ ] Implement Hunter.io enrichment worker
- [ ] Implement S3 upload worker
- [ ] Implement Mailgun send worker
- [ ] Create PostgreSQL schema + UID generation

### Phase 3: Testing (Day 11-14)
- [ ] Test with 5 real webinars
- [ ] Verify ebook quality (manual review)
- [ ] Verify Top-10 insights quality
- [ ] Test email deliverability
- [ ] Load test: 50 webinars
- [ ] Load test: 200 webinars
- [ ] Verify exactly-once email sending
- [ ] Test failure scenarios + retries

### Phase 4: Production (Day 15-17)
- [ ] Deploy to production environment
- [ ] Set up monitoring/alerting
- [ ] Configure quota rotation (multiple YouTube keys if needed)
- [ ] Enable Mailgun tracking (opens, clicks, bounces)
- [ ] Set up daily summary dashboard
- [ ] Go live with first 10 webinars
- [ ] Scale to 200/day

---

## Scale & Performance

### Throughput Math
```
YouTube API Quota:
- search.list: 100 units per request
- videos.list: 1 unit per request
- Default quota: 10,000 units/day
- To process 200 videos:
  - Discovery: 200 * 101 = 20,200 units
  - Need quota increase to 25,000+ units/day

Processing Time (per video):
- Discovery: 5 seconds
- Transcript fetch: 10 seconds
- LLM generation: 30-60 seconds
- PDF rendering: 20 seconds
- Email discovery: 10 seconds
- Send: 5 seconds
Total: ~2-3 minutes per video

200 videos/day = ~6-10 hours of processing (with parallelization)
```

### Cost Analysis (per video)
```
OpenAI (summaries): $0.12
Hunter.io (email): $0.05
Mailgun (email): $0.01
S3 storage: $0.01
Temporal Cloud: $0.02
Total: ~$0.21 per video

Revenue:
- $1,000 per video = 99.98% profit margin
- $4,500/month unlimited = ~$90 per video (if 50/month)
```

---

## What We Didn't Think Of (10 Missing Pieces)

### 1. YouTube Quota Rotation
**Problem**: 10,000 units/day insufficient for 200 videos/day
**Solution**: Multiple Google API keys with quota balancer

### 2. CAPTCHA / Anti-Bot Checks
**Problem**: If using Apify/PhantomBuster fallback, will hit bot walls
**Solution**: Proxy rotation (BrightData or Oxylabs)

### 3. Legal Disclaimer
**Problem**: Even with public captions, need clear fair use disclaimer
**Solution**: Include in PDFs and email: "Analysis provided under fair use / not for resale"

### 4. Lead Attribution & CRM
**Problem**: When replies come in, need to track leads
**Solution**: Webhook endpoint → Pipedrive API or Airtable

### 5. Domain Warm-Up
**Problem**: New domain will have poor deliverability
**Solution**: 2-3 week warm-up: 15-20 emails/day, gradually increase

### 6. Caching Layer for Transcripts
**Problem**: Re-processing same video wastes resources
**Solution**: Checksum on transcript JSON prevents duplicates

### 7. Failure-Handling Playbook
**Problem**: Retries are good, but silent failures happen
**Solution**: "Dead-letter" review queue for manual inspection

### 8. Human QA Slot
**Problem**: Need to verify quality consistency
**Solution**: Manual review 1 per 50 ebooks (one-page checklist)

### 9. Billing / Accounting
**Problem**: Stripe payments need reconciliation
**Solution**: Stripe webhooks → update PostgreSQL `payments` table

### 10. Branding & White-Label
**Problem**: Future clients may want custom branding
**Solution**: Editable `brand.json` (fonts, colors, logo)

---

## Metrics & Monitoring

### Key Metrics
- `found_videos`: Videos discovered per day
- `eligible_with_captions`: Videos with usable captions
- `sent_emails`: Emails successfully sent
- `bounced`: Bounced emails
- `opened`: Opened emails (via Mailgun tracking)
- `clicked`: Clicked links
- `replies`: Manual tracking of responses

### Error Budget
- **Target**: <1% error rate per day
- **Alerts**:
  - Hunter 402/429 (quota exceeded)
  - Mailgun 4xx/5xx (delivery failures)
  - YouTube quota spill
  - Temporal workflow failures

### Deliverability Monitoring
- Postmaster Tools (Gmail/Yahoo)
- Complaint rate: <0.3%
- Bounce rate: <5%
- Open rate: >20% (industry benchmark)

---

## Execution Timeline

### Week 1: Foundation
- Day 1-3: Provision all APIs + domain warm-up start
- Day 4-7: Build core Temporal workflows
- Day 8-10: Implement all workers (discovery → send)

### Week 2: Testing & QA
- Day 11: Test with 5 videos
- Day 12: Load test 50 videos
- Day 13: Load test 200 videos
- Day 14: Fix issues, optimize

### Week 3: Production
- Day 15-16: Deploy to production
- Day 17: Go live with monitoring
- Day 18+: Scale to 200/day, iterate

---

## Next Steps

1. ✅ Review and approve this spec
2. ⏳ Gather all API keys (.env file)
3. ⏳ Start Mailgun domain warm-up (2-3 weeks)
4. ⏳ Build Temporal workflows
5. ⏳ Test with first 5 webinars
6. ⏳ Scale to 200/day
7. ⏳ Monitor and optimize

**This specification is complete. Ready to build.**
