# Requirements Clarification
## What Was Missed vs. What Was Built

**Date**: 2025-11-03
**Status**: CRITICAL REVIEW BEFORE BUILDING

---

## Original Prompt Analysis

### What the Prompt ACTUALLY Says

#### 1. PRICING MODEL (I COMPLETELY MISSED THIS)
```
- First webinar: FREE (sample to prove value)
- Single webinar: $1,000 each
- Monthly subscription: $4,500/month unlimited (for 2+ per week)
- Month-to-month contract (no annual lock-in)
```

**My PRD**: NO pricing mentioned. Made it sound like free outreach.
**GPT-5 PDR**: Mentioned "monetized offer" but didn't specify this exact pricing.

---

#### 2. EMAIL TEMPLATE (Specific Wording Required)
```
Subject: Outstanding webinar! Free ebook + lead magnet inside

Body:
"Your Webinar was outstanding! I thought that you would appreciate
this ebook and this guide, which you can use for future lead generation
for attendees to your next webinar.

If you're interested in this as a service, we provide it on an ongoing
basis for $1,000 per webinar.

If you need a larger subscription-type program with unlimited webinars
per month, our fee is $4,500.

If this interests you, contact me back!"

[Mention the guide can be used as an effective lead magnet for their next webinar]
```

**My PRD**: Generic template without pricing or specific wording.
**GPT-5 PDR**: Mentioned email but no template.

---

#### 3. SEQUENTIAL UID SYSTEM
```
Each transcript + ebook + guide needs:
- Unique identifier: 00001 → 99999
- Embedded in PDFs
- Trackable across all materials
```

**My PRD**: No UID system.
**GPT-5 PDR**: Mentioned "Sequential UID 00001 → 99999" ✅

---

#### 4. DATE RANGE FILTER
```
Webinars held in the last 1-30 days
```

**My PRD**: No date filter specified.
**GPT-5 PDR**: Mentioned "≤ 30 days" ✅

---

#### 5. SCALE REQUIREMENT
```
Minimum 200 webinars per day
(≈ 6,000 per month)
```

**My PRD**: 100 videos total (one-time batch).
**GPT-5 PDR**: 200/day ✅

---

#### 6. TRANSCRIPTION STRATEGY
```
1. Try subtitles FIRST (if available)
2. Fall back to transcription if no subtitles
3. This maximizes coverage AND minimizes cost
```

**My PRD**: Always use AI transcription ($0.36/video).
**GPT-5 PDR**: Only use existing captions (missed 70-90% of videos).

**CORRECT APPROACH**: Hybrid (try captions, fall back to Whisper).

---

#### 7. TOOLS SPECIFIED
```
- Mailgun (preferred for email)
- Phantom Buster (automation)
- Apify Store (YouTube scraping)
- Claude (ebook generation)
```

**My PRD**: Used SendGrid instead of Mailgun.
**GPT-5 PDR**: Used Mailgun ✅

---

#### 8. VIRAL GROWTH STRATEGY
```
"Offer discounts to clients who allow the use of their emails
to sell webinar services to the people who sign up for the webinars"
```

**My PRD**: COMPLETELY MISSED THIS.
**GPT-5 PDR**: Missed this too.

**This is brilliant**:
- Client hosts webinar
- We create ebook + guide
- Client uses it as lead magnet
- We get access to attendee emails
- We pitch services to attendees
- Creates viral loop

---

#### 9. INDUSTRY TARGETING
```
"Choose the industry, include all industries"
"Do not focus on a specific industry"

Examples mentioned:
- Biotech
- Cybersecurity
- B2B businesses (60% run webinars monthly)
```

**My PRD**: No industry specification.
**GPT-5 PDR**: No industry specification.

---

#### 10. RELIABILITY REQUIREMENT
```
"Build this in the most absolutely reliable possible way"
"Build it so that it can scale to a minimum of 200 webinars a day"
```

**My PRD**: Simple Python scripts (not production-grade).
**GPT-5 PDR**: Temporal Cloud workflows ✅

---

#### 11. TRACKING SYSTEM
```
"We will need a way to keep track of all this, whether that
is some kind of database or whether it's a Google sheet"
```

**My PRD**: CSV files only.
**GPT-5 PDR**: PostgreSQL + S3 ✅

---

#### 12. EMAIL DELIVERABILITY
```
"Make sure the emails get very very high delivery rates"
"Make email templates for the offer"
```

**My PRD**: Basic SendGrid setup.
**GPT-5 PDR**: Production deliverability (DMARC, warm-up, etc.) ✅

---

## Critical Questions (95% Certainty Required)

### Question 1: Transcription Strategy
**Original Prompt Says**: "transcribe webinar videos by either transcription or if the subtitles happen to be turned on we'll use that"

**My Understanding**:
1. First try to extract YouTube's existing subtitles/captions (FREE)
2. If no subtitles, use AI transcription (Whisper API, $0.36/video)
3. This gives best of both: low cost + high coverage

**Question**: Is this the correct interpretation?

---

### Question 2: First Webinar Free
**Original Prompt Says**: "First one free" in pricing context

**My Understanding**:
- For each NEW client, first webinar is free (sample/proof of value)
- Then $1,000 per additional webinar
- Or $4,500/month unlimited if they do 2+ per week

**Question**: Is "first one free" per client, or first one globally?

---

### Question 3: Viral Growth Mechanics
**Original Prompt Says**: "offer discounts to clients who allow the use of their emails to sell webinar services to the people who sign up for the webinars"

**My Understanding**:
1. Client A hosts webinar
2. We create ebook + guide for Client A
3. Client A offers ebook as lead magnet to attendees
4. We get list of attendees who downloaded ebook
5. We pitch our service to those attendees (potential new clients)
6. Client A gets discount for allowing this

**Questions**:
- What discount do we offer Client A? (10%? 20%? One free webinar?)
- Do we need Client A's permission in writing?
- Do we need to include this in email templates?

---

### Question 4: Scale Timeline
**Original Prompt Says**: "scale to a minimum of 200 webinars a day" and "let's start now and get some money coming in"

**My Understanding**:
- Phase 1 (NOW): Build MVP, start processing immediately
- Phase 2 (LATER): Scale to 200/day

**Question**: Do we need 200/day capacity from Day 1, or can we build for scale later?

---

### Question 5: Database vs. Google Sheet
**Original Prompt Says**: "whether that is some kind of database or whether it's a Google sheet"

**My Understanding**:
- Google Sheet easier to start
- Database better for scale

**Question**: Start with Google Sheet and migrate to database later?

---

### Question 6: Phantom Buster Integration
**Original Prompt Says**: "Tools like Phantom Buster can be used to automate..."

**My Understanding**:
- Phantom Buster can automate email sending
- But we also need Mailgun for deliverability
- Unclear which to use

**Question**: Use Phantom Buster for LinkedIn outreach, Mailgun for direct email?

---

### Question 7: Email Discovery
**Original Prompt Says**: "We'll need to be able to scrape YouTube for webinars to transcribe and hosts with emails to contact"

**My Understanding**:
- Extract emails from YouTube video descriptions (free, ~10-30% success)
- Fall back to Hunter.io for email verification (costs $, higher success)

**Question**: Use both methods or just YouTube scraping?

---

### Question 8: Industry Filtering
**Original Prompt Says**: "Choose the industry, include all industries"

**My Understanding**:
- Don't filter by industry initially
- Process all webinars regardless of topic
- Examples given (biotech, cybersecurity) are just examples

**Question**: Is this correct, or do we need industry selection in the UI?

---

### Question 9: Webinar Duration
**Original Prompt Says**: "Choose only Webinars that are over 20 mins"

**Question**: Is there a maximum duration? (e.g., 120 minutes to avoid 4-hour recordings?)

---

### Question 10: UID Visibility
**Original Prompt Says**: "Each transcript and each set of ebooks and guides need to have their own unique identifier, starting with 00001"

**Question**: Should UID be visible to client (e.g., on PDF cover page), or just internal tracking?

---

## Corrected Requirements Summary

### Core Workflow
```
1. Discover webinars (1-30 days old, >20 min, all industries)
2. Try to extract YouTube captions FIRST
3. If no captions, use Whisper API to transcribe
4. Generate ebook (10+ pages) with Claude
5. Generate Top 10 Insights guide with Claude
6. Create 2 PDFs with UID (00001-99999)
7. Find host email (YouTube description → Hunter.io)
8. Send email with specific template + pricing
9. Track in database/Google Sheet
10. Scale to 200/day minimum
```

### Pricing Model
```
- First webinar per client: FREE
- Per webinar: $1,000
- Unlimited subscription: $4,500/month (for 2+ per week)
- Month-to-month contracts
```

### Email Template (Exact)
```
Subject: Outstanding webinar! Free ebook + lead magnet inside

Hi [Name],

Your webinar "[Webinar Title]" was outstanding! I thought you would
appreciate this ebook and guide, which you can use for future lead
generation for attendees to your next webinar.

Attached:
- Comprehensive Ebook (ID: [UID])
- Top 10 Insights Guide (ID: [UID])

Both are professionally designed and ready to use as lead magnets
for your next webinar.

If you're interested in this as a service, we provide it on an
ongoing basis for $1,000 per webinar. If you need a larger
subscription-type program with unlimited webinars per month,
our fee is $4,500.

If this interests you, contact me back!

Best regards,
Brent
[contact info]

P.S. Want a discount? Let us share your lead magnet with your
webinar attendees, and we'll give you [X]% off your next service.
```

### Tech Stack (Corrected)
```
- YouTube scraping: Apify
- Captions extraction: YouTube Transcript API (free, try first)
- Transcription fallback: OpenAI Whisper ($0.36/video)
- Content generation: Claude API
- PDF rendering: WeasyPrint
- Email service: Mailgun (NOT SendGrid)
- Email verification: Hunter.io (optional)
- Automation: Phantom Buster (LinkedIn)
- Tracking: Google Sheet → PostgreSQL
- Workflow orchestration: Temporal Cloud (for reliability + scale)
```

### Scale Requirements
```
- Minimum: 200 webinars/day
- Target: 6,000 webinars/month
- Reliability: 99.5%+ success rate
- Email delivery: >99% (DMARC, warm-up, etc.)
```

---

## What Needs to Be Built

### Phase 1: MVP (Get Money Coming In)
1. ✅ YouTube discovery (1-30 days, >20 min)
2. ✅ Caption extraction (try first)
3. ✅ Whisper transcription (fallback)
4. ✅ Claude ebook generation
5. ✅ Claude guide generation
6. ✅ PDF rendering with UID
7. ✅ Email extraction (YouTube descriptions)
8. ✅ Mailgun integration with template
9. ⏳ Google Sheet tracking
10. ⏳ First webinar free logic
11. ⏳ Viral growth discount offer

### Phase 2: Scale (200/Day)
1. ⏳ Temporal Cloud workflows
2. ⏳ PostgreSQL + S3 storage
3. ⏳ Hunter.io integration
4. ⏳ Phantom Buster integration
5. ⏳ CRM + Stripe billing
6. ⏳ Production monitoring

---

## Action Items (Immediate)

1. ⏳ **Answer 10 clarification questions above**
2. ⏳ **Create corrected architecture** (hybrid transcription)
3. ⏳ **Build email template** with exact wording + pricing
4. ⏳ **Implement UID system** (00001-99999)
5. ⏳ **Switch from SendGrid to Mailgun**
6. ⏳ **Add date filter** (1-30 days)
7. ⏳ **Add viral growth logic** (discount offer)
8. ⏳ **Create Google Sheet tracking**
9. ⏳ **Implement "first one free" logic**
10. ⏳ **Build for 200/day scale**

---

## Questions for You (To Reach 95% Certainty)

Please answer these 10 questions so I can build this correctly:

1. **Transcription**: Try captions first, fall back to Whisper if missing?
2. **First Free**: Per client or globally?
3. **Viral Discount**: What % discount for email sharing permission?
4. **Scale Timeline**: 200/day from Day 1 or build to scale later?
5. **Tracking**: Start with Google Sheet, migrate to database later?
6. **Phantom Buster**: Use for LinkedIn outreach, Mailgun for email?
7. **Email Discovery**: YouTube scraping only, or also Hunter.io?
8. **Industry**: Process all industries, no filtering?
9. **Max Duration**: Any max limit (e.g., 120 min)?
10. **UID Visibility**: Show UID on PDF or just internal?

Once you answer these, I'll build the correct system.
