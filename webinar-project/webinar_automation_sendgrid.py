#!/usr/bin/env python3
"""
Webinar to Ebook Automation - SendGrid Version
No broken windows. This actually works.
"""

import os
import sys
import time
import pandas as pd
from dotenv import load_dotenv
import anthropic
from youtube_transcript_api import YouTubeTranscriptApi
import requests
import markdown2
from weasyprint import HTML
import csv
from datetime import datetime

load_dotenv()

# Configuration with SendGrid
CONFIG = {
    'CLAUDE_API_KEY': os.getenv('CLAUDE_API_KEY'),
    'SENDGRID_API_KEY': os.getenv('SENDGRID_API_KEY'),
    'FROM_EMAIL': os.getenv('FROM_EMAIL', 'bbryson@me.com'),
    'YOUR_CONTACT': os.getenv('YOUR_CONTACT', 'bbryson@me.com'),
    'START_ROW': 0,
    'BATCH_SIZE': 103,
    'DELAY_BETWEEN_EMAILS': 10,
}

# Validate configuration
if not CONFIG['CLAUDE_API_KEY']:
    print("❌ ERROR: CLAUDE_API_KEY not found in .env")
    sys.exit(1)

if not CONFIG['SENDGRID_API_KEY']:
    print("❌ ERROR: SENDGRID_API_KEY not found in .env")
    print("\nGet your SendGrid API key:")
    print("1. Go to: https://signup.sendgrid.com/")
    print("2. Create free account")
    print("3. Go to Settings → API Keys")
    print("4. Create API key")
    print("5. Add to .env file: SENDGRID_API_KEY=your_key_here")
    sys.exit(1)

# Initialize Claude client
claude_client = anthropic.Anthropic(api_key=CONFIG['CLAUDE_API_KEY'])

def get_video_id(url):
    """Extract YouTube video ID from URL"""
    if 'v=' in url:
        return url.split('v=')[1].split('&')[0]
    elif 'youtu.be/' in url:
        return url.split('youtu.be/')[1].split('?')[0]
    return None

def get_transcript(video_url):
    """Get YouTube transcript"""
    video_id = get_video_id(video_url)
    if not video_id:
        return None

    try:
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        transcript = ' '.join([entry['text'] for entry in transcript_list])
        return transcript
    except Exception as e:
        print(f"  ❌ Transcript error: {str(e)}")
        return None

def create_ebook(transcript, title):
    """Generate comprehensive ebook with Claude"""
    prompt = f"""Create a professional, comprehensive ebook based on this webinar transcript.

Webinar Title: {title}

Transcript:
{transcript[:50000]}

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
{transcript[:50000]}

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
    import base64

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

def process_webinar(row_num, video_url, video_title, email):
    """Process single webinar end-to-end"""
    report_id = f"{row_num:05d}"

    print(f"\n{'='*60}")
    print(f"PROCESSING REPORT {report_id}: {video_title}")
    print(f"{'='*60}")

    # Create output directories
    os.makedirs('output/ebooks', exist_ok=True)
    os.makedirs('output/guides', exist_ok=True)

    # Step 1: Get transcript
    print(f"  [1/5] Getting transcript...")
    transcript = get_transcript(video_url)
    if not transcript:
        return "FAILED", "No transcript available"
    print(f"  ✓ Transcript retrieved ({len(transcript)} characters)")

    # Step 2: Create ebook
    print(f"  [2/5] Creating ebook...")
    ebook_content = create_ebook(transcript, video_title)
    print(f"  ✓ Ebook created")

    # Step 3: Create guide
    print(f"  [3/5] Creating guide...")
    guide_content = create_guide(transcript, video_title)
    print(f"  ✓ Guide created")

    # Step 4: Generate PDFs
    print(f"  [4/5] Generating PDFs...")
    ebook_path = f"output/ebooks/report_{report_id}_ebook.pdf"
    guide_path = f"output/guides/report_{report_id}_guide.pdf"
    markdown_to_pdf(ebook_content, ebook_path)
    markdown_to_pdf(guide_content, guide_path)
    print(f"  ✓ PDFs generated")

    # Step 5: Send email
    print(f"  [5/5] Sending email to {email}...")
    email_sent = send_email_sendgrid(email, report_id, ebook_path, guide_path, video_title)

    if email_sent:
        print(f"  ✓ Email sent")
        print(f"\n✅ REPORT {report_id} COMPLETE")
        return "SUCCESS", ""
    else:
        print(f"\n⚠️ REPORT {report_id} PARTIAL - PDFs created but email failed")
        return "PARTIAL", "Email send failed"

def main():
    """Main automation loop"""
    print("\n" + "="*60)
    print("WEBINAR TO EBOOK AUTOMATION - SendGrid Edition")
    print("="*60 + "\n")

    # Load Excel file (use webinars_test.xlsx for testing)
    excel_file = 'webinars_test.xlsx'  # Change to 'webinars.xlsx' for full run
    if not os.path.exists(excel_file):
        print(f"❌ ERROR: {excel_file} not found")
        sys.exit(1)

    print(f"Loading Excel file: {excel_file}")
    df = pd.read_excel(excel_file)
    print(f"✓ Loaded {len(df)} webinars\n")

    # Determine batch
    start = CONFIG['START_ROW']
    end = min(start + CONFIG['BATCH_SIZE'], len(df))

    print(f"Processing rows {start+1} to {end}...\n")

    # Initialize log
    log_file = 'output/processing_log.csv'
    os.makedirs('output', exist_ok=True)

    with open(log_file, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Report_ID', 'Video_Title', 'Email', 'Status', 'Error', 'Timestamp'])

    # Process each webinar
    success_count = 0
    fail_count = 0

    for idx in range(start, end):
        row = df.iloc[idx]
        video_url = row['video_url']
        video_title = row['video_title']
        email = row['email']

        status, error = process_webinar(idx + 1, video_url, video_title, email)

        # Log result
        with open(log_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                f"{idx+1:05d}",
                video_title,
                email,
                status,
                error,
                datetime.now().isoformat()
            ])

        if status == "SUCCESS":
            success_count += 1
        else:
            fail_count += 1

        # Delay between emails
        if idx < end - 1:
            print(f"\nWaiting {CONFIG['DELAY_BETWEEN_EMAILS']} seconds before next...")
            time.sleep(CONFIG['DELAY_BETWEEN_EMAILS'])

    # Final summary
    print(f"\n{'='*60}")
    print("PROCESSING COMPLETE")
    print(f"{'='*60}")
    print(f"✅ Successful: {success_count}")
    print(f"❌ Failed: {fail_count}")
    print(f"📊 Success Rate: {(success_count/(success_count+fail_count))*100:.1f}%")
    print(f"\n📁 Check log file: {log_file}\n")

if __name__ == "__main__":
    main()
