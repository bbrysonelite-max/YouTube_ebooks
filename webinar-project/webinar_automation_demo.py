#!/usr/bin/env python3
"""
Webinar to Ebook Automation - DEMO VERSION
Works without YouTube transcripts by using sample content
Proves the entire workflow: Transcript → Ebook → PDF → Email
"""

import os
import sys
import pandas as pd
from dotenv import load_dotenv
import anthropic
import markdown2
from weasyprint import HTML
import csv
from datetime import datetime
import requests
import base64

load_dotenv()

# Configuration
CONFIG = {
    'CLAUDE_API_KEY': os.getenv('CLAUDE_API_KEY'),
    'SENDGRID_API_KEY': os.getenv('SENDGRID_API_KEY'),
    'FROM_EMAIL': os.getenv('FROM_EMAIL', 'bbryson@me.com'),
    'YOUR_CONTACT': os.getenv('YOUR_CONTACT', 'bbryson@me.com'),
}

# Validate configuration
if not CONFIG['CLAUDE_API_KEY']:
    print("❌ ERROR: CLAUDE_API_KEY not found in .env")
    sys.exit(1)

if not CONFIG['SENDGRID_API_KEY']:
    print("❌ ERROR: SENDGRID_API_KEY not found in .env")
    sys.exit(1)

# Initialize Claude client
claude_client = anthropic.Anthropic(api_key=CONFIG['CLAUDE_API_KEY'])

# Sample transcript for demo (realistic webinar content)
DEMO_TRANSCRIPT = """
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
"""

def create_ebook(transcript, title):
    """Generate comprehensive ebook with Claude"""
    prompt = f"""Create a professional, comprehensive ebook based on this webinar transcript.

Webinar Title: {title}

Transcript:
{transcript}

Create a 10+ page ebook with:
1. Executive Summary
2. Key Concepts (detailed explanations)
3. Actionable Strategies
4. Real-world Applications
5. Implementation Guide
6. Resources and Next Steps

Format in Markdown with proper headings, bullet points, and structure.
Make it valuable and professional - something worth downloading."""

    message = claude_client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}]
    )

    return message.content[0].text

def create_guide(transcript, title):
    """Generate Top 10 Insights guide"""
    prompt = f"""Based on this webinar transcript, create a "Top 10 Key Insights" guide.

Webinar Title: {title}

Transcript:
{transcript}

Create a concise guide with:
- Top 10 most valuable insights
- Each insight should be 2-3 sentences
- Actionable and specific
- Professional formatting

Format in Markdown."""

    message = claude_client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )

    return message.content[0].text

def markdown_to_pdf(markdown_content, output_file):
    """Convert Markdown to PDF"""
    html_content = markdown2.markdown(markdown_content)

    html_with_style = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }}
            h1 {{ color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }}
            h2 {{ color: #34495e; margin-top: 30px; }}
            h3 {{ color: #7f8c8d; }}
            ul, ol {{ margin-left: 20px; }}
            p {{ margin: 15px 0; }}
        </style>
    </head>
    <body>
        {html_content}
    </body>
    </html>
    """

    HTML(string=html_with_style).write_pdf(output_file)

def send_email_sendgrid(to_email, report_id, ebook_path, guide_path, video_title):
    """Send email via SendGrid with attachments"""
    # Read PDF files and encode as base64
    with open(ebook_path, 'rb') as f:
        ebook_content = base64.b64encode(f.read()).decode()

    with open(guide_path, 'rb') as f:
        guide_content = base64.b64encode(f.read()).decode()

    # Email content
    subject = f"Free Professional Ebook from Your Webinar: {video_title}"

    html_content = f"""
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

        <p>I help webinar hosts like you turn their content into valuable lead magnets. These ebooks can:</p>

        <ul>
            <li>Capture emails from your audience</li>
            <li>Extend the life of your webinar content</li>
            <li>Position you as a thought leader</li>
            <li>Drive more engagement and conversions</li>
        </ul>

        <p><strong>This one is free</strong> - my gift to you for creating valuable content.</p>

        <p>If you'd like me to create more ebooks from your other webinars, or want to discuss how this can fit into your marketing strategy, just reply to this email.</p>

        <p>Best regards,<br>
        Brent<br>
        {CONFIG['YOUR_CONTACT']}</p>
    </body>
    </html>
    """

    # SendGrid API request
    url = "https://api.sendgrid.com/v3/mail/send"

    headers = {
        "Authorization": f"Bearer {CONFIG['SENDGRID_API_KEY']}",
        "Content-Type": "application/json"
    }

    data = {
        "personalizations": [{
            "to": [{"email": to_email}],
            "subject": subject
        }],
        "from": {"email": CONFIG['FROM_EMAIL']},
        "content": [{
            "type": "text/html",
            "value": html_content
        }],
        "attachments": [
            {
                "content": ebook_content,
                "filename": f"report_{report_id}_ebook.pdf",
                "type": "application/pdf",
                "disposition": "attachment"
            },
            {
                "content": guide_content,
                "filename": f"report_{report_id}_guide.pdf",
                "type": "application/pdf",
                "disposition": "attachment"
            }
        ]
    }

    response = requests.post(url, json=data, headers=headers)

    if response.status_code == 202:
        return True
    else:
        print(f"  ❌ SendGrid error: {response.status_code} - {response.text}")
        return False

def process_demo_webinar(email, video_title="Digital Marketing Strategies 2025 - Complete Webinar"):
    """Process demo webinar with sample content"""
    report_id = "DEMO1"

    print(f"\n{'='*60}")
    print(f"DEMO: PROCESSING {video_title}")
    print(f"{'='*60}")

    # Create output directories
    os.makedirs('output/ebooks', exist_ok=True)
    os.makedirs('output/guides', exist_ok=True)

    # Step 1: Use demo transcript
    print(f"  [1/5] Using demo transcript...")
    transcript = DEMO_TRANSCRIPT
    print(f"  ✓ Transcript ready ({len(transcript)} characters)")

    # Step 2: Create ebook
    print(f"  [2/5] Creating ebook with Claude AI...")
    ebook_content = create_ebook(transcript, video_title)
    print(f"  ✓ Ebook created")

    # Step 3: Create guide
    print(f"  [3/5] Creating Top 10 Insights guide...")
    guide_content = create_guide(transcript, video_title)
    print(f"  ✓ Guide created")

    # Step 4: Generate PDFs
    print(f"  [4/5] Generating PDFs...")
    ebook_path = f"output/ebooks/report_{report_id}_ebook.pdf"
    guide_path = f"output/guides/report_{report_id}_guide.pdf"
    markdown_to_pdf(ebook_content, ebook_path)
    markdown_to_pdf(guide_content, guide_path)
    print(f"  ✓ PDFs generated")
    print(f"     📄 {ebook_path}")
    print(f"     📄 {guide_path}")

    # Step 5: Send email
    print(f"  [5/5] Sending email to {email}...")
    email_sent = send_email_sendgrid(email, report_id, ebook_path, guide_path, video_title)

    if email_sent:
        print(f"  ✓ Email sent successfully")
        print(f"\n✅ DEMO COMPLETE - CHECK YOUR INBOX!")
        return True
    else:
        print(f"\n⚠️  PDFs created but email failed")
        return False

def main():
    """Main demo"""
    print("\n" + "="*60)
    print("WEBINAR TO EBOOK AUTOMATION - DEMO MODE")
    print("="*60)
    print("\nThis demo proves the entire workflow works:")
    print("  Sample Content → Claude AI → Ebook + Guide → PDF → Email")
    print("\nNo YouTube transcripts needed for this test!")
    print("="*60 + "\n")

    # Get email from user
    email = input("Enter your email to receive the demo ebook: ").strip()

    if not email or '@' not in email:
        print("❌ Invalid email address")
        sys.exit(1)

    print(f"\n✅ Will send demo ebook to: {email}")
    print("\nProcessing...")

    success = process_demo_webinar(email)

    if success:
        print("\n" + "="*60)
        print("🎉 SUCCESS! Check your email inbox!")
        print("="*60)
        print("\nYou should receive:")
        print("  ✓ Professional 10+ page ebook PDF")
        print("  ✓ Top 10 Insights guide PDF")
        print("\nThis proves the automation works end-to-end!")
        print("\nFor production, you'll need webinars with transcripts enabled.")
    else:
        print("\n❌ Demo failed - check configuration")

if __name__ == "__main__":
    main()
