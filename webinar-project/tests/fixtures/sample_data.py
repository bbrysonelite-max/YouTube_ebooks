"""
Test Fixtures - Sample Data for Testing
All sample data used across test suites
"""

from datetime import datetime
from pathlib import Path

# Sample video metadata
SAMPLE_VIDEO_METADATA = {
    "video_id": "dQw4w9WgXcQ",
    "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "title": "Digital Marketing Strategies 2025 - Complete Webinar",
    "channel_name": "Marketing Experts Inc",
    "channel_url": "https://www.youtube.com/channel/UCxxxxxx",
    "duration_seconds": 3600,  # 1 hour
    "description": """
    Join us for a comprehensive webinar on digital marketing strategies for 2025.

    Topics covered:
    - Content marketing
    - Social media strategy
    - Email marketing
    - SEO and paid advertising

    For more information, contact us at: marketing@example.com
    """,
    "view_count": 15000,
    "upload_date": datetime(2025, 1, 15, 10, 0, 0)
}

# Sample email extraction data
VALID_EMAILS = [
    "contact@example.com",
    "info@company.com",
    "support@business.org",
    "hello@startup.io",
    "marketing@example.com"
]

INVALID_EMAILS = [
    "noreply@example.com",
    "no-reply@example.com",
    "donotreply@example.com",
    "invalid.email",
    "@example.com",
    "user@",
]

# Sample transcript data
SAMPLE_TRANSCRIPT_SHORT = """
Welcome to today's webinar. Thank you for joining us.
We're going to discuss marketing strategies.
""".strip()

SAMPLE_TRANSCRIPT_FULL = """
Welcome everyone to today's webinar on digital marketing strategies for 2025.
I'm excited to share insights that will transform your marketing approach.

First, let's talk about the fundamentals. Digital marketing has evolved dramatically.
The strategies that worked five years ago are no longer effective. Today's consumers
expect personalized, authentic interactions across multiple channels.

Content marketing remains king, but the execution has changed. Video content now
drives 80% of engagement. Short-form video on platforms like TikTok and Instagram
Reels dominates attention spans. Your content needs to be mobile-first, snackable,
and highly visual.

Social media strategy is no longer optional. But it's not about being on every
platform. It's about being strategic. Identify where your audience spends time.
For B2B, LinkedIn is essential. For consumer brands, Instagram and TikTok lead.

Email marketing is experiencing a renaissance. With iOS privacy changes and the
decline of third-party cookies, owned media like email lists are more valuable
than ever. Build your list. Segment intelligently. Personalize relentlessly.

SEO has transformed with AI. Google's algorithms now prioritize helpful content
created for humans, not search engines. Focus on answering real questions your
audience asks. Use natural language. Create comprehensive resources.

Paid advertising requires sophistication. Meta ads, Google ads, and emerging
platforms like TikTok ads each have unique strengths. Test continuously.
Measure ROI rigorously. Scale what works.

Data analytics is your competitive advantage. Track everything. Understand your
customer journey. Use attribution modeling. Make data-driven decisions, not
gut-feel decisions.

Automation and AI tools are game changers. Marketing automation platforms like
HubSpot, Marketo, and ActiveCampaign save time and improve results. AI writing
assistants help create content faster. Use technology to amplify your efforts.

Community building creates lasting value. Facebook Groups, Discord servers,
and private communities foster loyalty. Your most engaged customers become
your best advocates and referral sources.

Let me share three action items you can implement immediately. First, audit
your current content. What's performing? Double down there. Second, set up
proper analytics tracking. You can't improve what you don't measure. Third,
start building your email list today if you haven't already.

The future of marketing is conversational, personalized, and community-driven.
Brands that build genuine relationships win. Authenticity matters more than
polish. Show up consistently. Provide value first.

Remember, marketing is a marathon, not a sprint. Test, learn, iterate. What
works for others might not work for you. Find your unique voice and channel mix.

Thank you for joining today's webinar. I hope these strategies help you achieve
your marketing goals. Feel free to reach out with questions. Let's stay connected
and continue learning together.
""".strip()

# Sample ebook content (markdown)
SAMPLE_EBOOK_MARKDOWN = """
# Digital Marketing Strategies 2025

## Executive Summary

This comprehensive guide explores the most effective digital marketing strategies for 2025, based on industry research and proven results from leading brands.

## Key Concepts

### 1. Content Marketing Evolution

Content marketing has evolved significantly. Video content now drives 80% of engagement across all platforms.

### 2. Social Media Strategy

Strategic platform selection is crucial. Focus on where your audience actually spends time.

### 3. Email Marketing Renaissance

With privacy changes, owned media like email lists are more valuable than ever.

## Actionable Strategies

1. Audit current content performance
2. Set up comprehensive analytics
3. Build and segment email list
4. Focus on video content creation
5. Leverage marketing automation

## Implementation Guide

Follow these steps to implement these strategies in your organization...

## Resources and Next Steps

Continue learning with these recommended resources...
""".strip()

SAMPLE_GUIDE_MARKDOWN = """
# Top 10 Insights from Digital Marketing Strategies 2025

1. **Video Content Drives 80% of Engagement**: Short-form video on TikTok and Instagram Reels is essential for modern marketing.

2. **Email Lists Are More Valuable Than Ever**: With privacy changes, owned media is crucial for sustainable growth.

3. **Strategic Platform Selection Matters**: Focus on platforms where your audience actually spends time, not every platform.

4. **AI Has Transformed SEO**: Google prioritizes helpful content created for humans, not search engines.

5. **Data Analytics Is Your Competitive Edge**: Track everything and make data-driven decisions.

6. **Marketing Automation Amplifies Efforts**: Tools like HubSpot and Marketo save time and improve results.

7. **Community Building Creates Lasting Value**: Engaged customers become your best advocates.

8. **Paid Advertising Requires Sophistication**: Test continuously and measure ROI rigorously.

9. **Personalization Is Expected**: Today's consumers expect authentic, personalized interactions.

10. **Consistency Beats Perfection**: Show up consistently and provide value first.
""".strip()

# Sample email template
SAMPLE_EMAIL_TEMPLATE = """
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
    <h2>Hi there!</h2>

    <p>I watched your webinar "<strong>{video_title}</strong>" and was so impressed that I created something special for you.</p>

    <p>I've transformed your webinar into two professional resources:</p>

    <ul>
        <li><strong>Comprehensive Ebook</strong> - A 10+ page deep-dive into your content</li>
        <li><strong>Top 10 Insights Guide</strong> - Quick-reference summary of key takeaways</li>
    </ul>

    <p>Both are attached to this email as PDF files.</p>

    <h3>Why did I do this?</h3>

    <p>I help webinar hosts like you turn their content into valuable lead magnets.</p>

    <p><strong>This one is free</strong> - my gift to you for creating valuable content.</p>

    <p>Best regards,<br>
    Brent<br>
    {contact_email}</p>
</body>
</html>
""".strip()

# Sample configuration
SAMPLE_CONFIG = {
    "claude_api_key": "sk-ant-test-key",
    "sendgrid_api_key": "SG.test-key",
    "from_email": "test@example.com",
    "from_name": "Test User",
    "contact_email": "contact@example.com",
    "batch_size": 10,
    "max_concurrent_jobs": 5,
    "retry_attempts": 3,
    "retry_delay_seconds": 60,
    "min_transcript_length": 100,
    "min_duration_seconds": 1200,
    "max_duration_seconds": 7200,
    "min_quality_score": 60.0,
    "emails_per_hour": 100,
    "api_calls_per_minute": 10,
}

# Sample processing job data
SAMPLE_PROCESSING_JOB = {
    "job_id": "job-12345",
    "video_id": "dQw4w9WgXcQ",
    "status": "pending",
    "steps": {
        "audio_download": {"status": "pending", "started_at": None, "completed_at": None},
        "transcription": {"status": "pending", "started_at": None, "completed_at": None},
        "content_generation": {"status": "pending", "started_at": None, "completed_at": None},
        "pdf_rendering": {"status": "pending", "started_at": None, "completed_at": None},
        "email_delivery": {"status": "pending", "started_at": None, "completed_at": None},
    },
    "started_at": None,
    "completed_at": None,
    "retry_count": 0,
}

# API response mocks
MOCK_WHISPER_RESPONSE = {
    "text": SAMPLE_TRANSCRIPT_FULL,
    "duration": 3600.0,
    "language": "en",
}

MOCK_CLAUDE_EBOOK_RESPONSE = SAMPLE_EBOOK_MARKDOWN

MOCK_CLAUDE_GUIDE_RESPONSE = SAMPLE_GUIDE_MARKDOWN

MOCK_SENDGRID_SUCCESS_RESPONSE = {
    "status_code": 202,
    "headers": {
        "X-Message-Id": "msg-12345"
    }
}

MOCK_SENDGRID_ERROR_RESPONSE = {
    "status_code": 400,
    "errors": [
        {
            "message": "Invalid email address",
            "field": "personalizations.0.to.0.email"
        }
    ]
}

# File paths for testing
TEST_AUDIO_FILE = Path("/tmp/test_audio.mp3")
TEST_EBOOK_PDF = Path("/tmp/test_ebook.pdf")
TEST_GUIDE_PDF = Path("/tmp/test_guide.pdf")
TEST_LOG_FILE = Path("/tmp/test_processing_log.csv")

# Error messages for testing
ERROR_MESSAGES = {
    "invalid_video_url": "Invalid YouTube video URL format",
    "audio_download_failed": "Failed to download audio from YouTube",
    "transcription_failed": "Audio transcription failed",
    "content_generation_failed": "Failed to generate ebook content",
    "pdf_rendering_failed": "Failed to render PDF",
    "email_delivery_failed": "Failed to deliver email",
    "rate_limit_exceeded": "API rate limit exceeded",
    "insufficient_transcript": "Transcript too short (minimum 1000 words required)",
    "invalid_email": "Invalid email address format",
}

# Quality score calculations
QUALITY_SCORE_WEIGHTS = {
    "transcript_length": 0.30,  # 30 points
    "email_confidence": 0.20,   # 20 points
    "channel_authority": 0.25,  # 25 points
    "content_relevance": 0.25,  # 25 points
}

# Expected costs (in USD)
EXPECTED_COSTS = {
    "transcription_per_hour": 0.36,
    "ebook_generation": 0.09,
    "guide_generation": 0.03,
    "total_per_video": 0.48,
}

# Success rate targets
SUCCESS_TARGETS = {
    "overall_pipeline": 0.85,
    "audio_download": 0.95,
    "transcription": 0.98,
    "content_generation": 0.99,
    "pdf_rendering": 0.99,
    "email_delivery": 0.95,
}
