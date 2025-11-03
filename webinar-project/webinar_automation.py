#!/usr/bin/env python3
"""
WEBINAR TO EBOOK AUTOMATION - Process Your 103 Webinars
Complete end-to-end processor with Report IDs
"""

import pandas as pd
import anthropic
import requests
import time
import os
from pathlib import Path
from youtube_transcript_api import YouTubeTranscriptApi
import markdown2
from weasyprint import HTML
import re
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ============================================
# CONFIGURATION - Loaded from .env
# ============================================

CONFIG = {
    'CLAUDE_API_KEY': os.getenv('CLAUDE_API_KEY'),
    'MAILGUN_API_KEY': os.getenv('MAILGUN_API_KEY'),
    'MAILGUN_DOMAIN': os.getenv('MAILGUN_DOMAIN'),

    'EXCEL_FILE': 'webinars.xlsx',
    'OUTPUT_DIR': 'output',
    'EBOOKS_DIR': 'output/ebooks',
    'GUIDES_DIR': 'output/guides',
    'LOG_FILE': 'output/processing_log.csv',

    'FROM_EMAIL': os.getenv('FROM_EMAIL', 'Brent <brent@yourdomain.com>'),
    'YOUR_CONTACT': os.getenv('YOUR_CONTACT', 'brent@yourdomain.com'),

    'START_ROW': 0,
    'BATCH_SIZE': 103,
    'DELAY_BETWEEN_EMAILS': 10,
}

for dir_path in [CONFIG['OUTPUT_DIR'], CONFIG['EBOOKS_DIR'], CONFIG['GUIDES_DIR']]:
    Path(dir_path).mkdir(parents=True, exist_ok=True)

claude = anthropic.Anthropic(api_key=CONFIG['CLAUDE_API_KEY'])

def extract_video_id(url):
    patterns = [r'(?:v=|\/)([0-9A-Za-z_-]{11}).*', r'(?:embed\/)([0-9A-Za-z_-]{11})', r'^([0-9A-Za-z_-]{11})']
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

def get_transcript(video_url):
    video_id = extract_video_id(video_url)
    if not video_id:
        return None, "Invalid video URL"
    try:
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        transcript = " ".join([entry['text'] for entry in transcript_list])
        return transcript, None
    except Exception as e:
        return None, str(e)

def create_ebook(transcript, video_title, report_id):
    prompt = f"""Create a professional 10-page ebook from this webinar transcript.

WEBINAR TITLE: {video_title}
REPORT ID: {report_id}

Requirements:
- Engaging title based on content
- Add "Report ID: {report_id}" in small text at bottom of first page
- Table of contents
- 5-7 substantial chapters with actionable insights
- Professional tone
- Format in clean Markdown

TRANSCRIPT:
{transcript[:80000]}

Create the ebook now:"""

    try:
        response = claude.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text, None
    except Exception as e:
        return None, str(e)

def create_guide(transcript, video_title, report_id):
    prompt = f"""Create a 1-page "Top 10 Insights" guide from this webinar.

WEBINAR TITLE: {video_title}
REPORT ID: {report_id}

Format exactly like this:

# Top 10 Insights from {video_title}

*Report ID: {report_id}*

1. **[Compelling Insight Title]** - Clear, actionable explanation in 2-3 sentences that provides immediate value.

[Continue for all 10 insights]

TRANSCRIPT:
{transcript[:80000]}

Create the guide now:"""

    try:
        response = claude.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text, None
    except Exception as e:
        return None, str(e)

def markdown_to_pdf(markdown_content, output_path):
    html = markdown2.markdown(markdown_content, extras=['tables', 'header-ids'])
    styled_html = f"""<!DOCTYPE html>
    <html><head><meta charset="UTF-8">
    <style>
        @page {{size: letter; margin: 1in;}}
        body {{font-family: 'Georgia', serif; line-height: 1.8; color: #2c3e50; font-size: 11pt;}}
        h1 {{color: #2c3e50; border-bottom: 4px solid #3498db; padding-bottom: 15px; font-size: 28px;}}
        h2 {{color: #34495e; margin-top: 30px; font-size: 22px;}}
        p {{margin: 15px 0;}}
    </style></head><body>{html}</body></html>"""

    try:
        HTML(string=styled_html).write_pdf(output_path)
        return True, None
    except Exception as e:
        return False, str(e)

def send_email(to_email, video_title, ebook_path, guide_path):
    email_body = f"""Hi there,

I watched your recent webinar "{video_title}" and saw an opportunity.

You spent hours preparing that webinar. But after it ended, that content just... disappeared. Most companies leave 90% of their webinar value on the table.

So I created two professional lead magnets from your webinar content:

=� Comprehensive ebook (attached - 10+ pages)
=� "Top 10 Insights" guide (attached - 1-2 pages)

Both are yours to keep - completely free.

HERE'S HOW TO USE THEM:

Post on LinkedIn: "Download my free guide from our recent webinar: [link]"
� Collect emails via landing page form
� Build your list by 300-500+ people per webinar
� Use that list to promote your NEXT webinar
� Repeat = exponential growth

This creates a content flywheel most companies miss.

WHY I'M DOING THIS:

I'm validating a service that automatically turns webinars into lead generation assets. If you run regular webinars and want this done automatically:

- $1,000 per webinar (first one free like this)
- $8,000/month unlimited (if you run 2+ per week)
- Month-to-month, cancel anytime

WHAT YOU GET:
� Professional ebook + guide after every webinar
� Delivered within 24 hours
� Ready to use for lead capture immediately
� All content based on YOUR webinar insights

Even if you don't need the service, the attached lead magnets are yours. Use them to grow your list.

Best regards,
Brent

{CONFIG['YOUR_CONTACT']}

P.S. Most webinar hosts I talk to say "we should be doing this but never have time." That's exactly what I solve. Reply if you want to see this automated for your webinars."""

    try:
        response = requests.post(
            f"https://api.mailgun.net/v3/{CONFIG['MAILGUN_DOMAIN']}/messages",
            auth=("api", CONFIG['MAILGUN_API_KEY']),
            files=[
                ("attachment", (f"ebook-{video_title[:30]}.pdf", open(ebook_path, "rb").read())),
                ("attachment", (f"guide-{video_title[:30]}.pdf", open(guide_path, "rb").read()))
            ],
            data={
                "from": CONFIG['FROM_EMAIL'],
                "to": to_email,
                "subject": f"Free Lead Magnet from Your {video_title} Webinar",
                "text": email_body
            }
        )
        return response.status_code == 200, response.text if response.status_code != 200 else None
    except Exception as e:
        return False, str(e)

def log_result(row_num, video_title, status, error=None, report_id=None):
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'report_id': report_id or f"{row_num + 1:05d}",
        'row_number': row_num,
        'video_title': video_title,
        'status': status,
        'error': error or ''
    }
    log_df = pd.DataFrame([log_entry])
    if Path(CONFIG['LOG_FILE']).exists():
        log_df.to_csv(CONFIG['LOG_FILE'], mode='a', header=False, index=False)
    else:
        log_df.to_csv(CONFIG['LOG_FILE'], index=False)

def process_webinar(row_num, row_data):
    report_id = f"{row_num + 1:05d}"

    video_url = row_data.get('video_url') or row_data.get('Video URL') or row_data.get('url')
    video_title = row_data.get('video_title') or row_data.get('Video Title') or row_data.get('title')
    email = row_data.get('email') or row_data.get('Email') or row_data.get('contact_email')

    if not video_url or not video_title or not email:
        error = f"Missing required fields"
        log_result(row_num, video_title or 'Unknown', 'FAILED', error, report_id)
        return False, error

    print(f"\n{'='*60}")
    print(f"PROCESSING REPORT {report_id}: {video_title}")
    print(f"{'='*60}")

    print("  [1/5] Getting transcript...")
    transcript, error = get_transcript(video_url)
    if error:
        log_result(row_num, video_title, 'FAILED - Transcript', error, report_id)
        return False, f"Transcript error: {error}"
    print(f"   Transcript retrieved ({len(transcript)} characters)")

    print("  [2/5] Creating ebook...")
    ebook_content, error = create_ebook(transcript, video_title, report_id)
    if error:
        log_result(row_num, video_title, 'FAILED - Ebook', error, report_id)
        return False, f"Ebook error: {error}"
    print(f"   Ebook created")

    print("  [3/5] Creating guide...")
    guide_content, error = create_guide(transcript, video_title, report_id)
    if error:
        log_result(row_num, video_title, 'FAILED - Guide', error, report_id)
        return False, f"Guide error: {error}"
    print(f"   Guide created")

    print("  [4/5] Generating PDFs...")
    ebook_path = f"{CONFIG['EBOOKS_DIR']}/report_{report_id}_ebook.pdf"
    guide_path = f"{CONFIG['GUIDES_DIR']}/report_{report_id}_guide.pdf"

    success, error = markdown_to_pdf(ebook_content, ebook_path)
    if not success:
        log_result(row_num, video_title, 'FAILED - Ebook PDF', error, report_id)
        return False, f"Ebook PDF error: {error}"

    success, error = markdown_to_pdf(guide_content, guide_path)
    if not success:
        log_result(row_num, video_title, 'FAILED - Guide PDF', error, report_id)
        return False, f"Guide PDF error: {error}"
    print(f"   PDFs generated")

    print("  [5/5] Sending email...")
    success, error = send_email(email, video_title, ebook_path, guide_path)
    if not success:
        log_result(row_num, video_title, 'FAILED - Email', error, report_id)
        return False, f"Email error: {error}"
    print(f"   Email sent to {email}")

    log_result(row_num, video_title, 'SUCCESS', None, report_id)
    print(f"\n REPORT {report_id} COMPLETE\n")

    return True, None

def main():
    print("\n" + "="*60)
    print("WEBINAR TO EBOOK AUTOMATION")
    print("="*60 + "\n")

    print(f"Loading Excel file: {CONFIG['EXCEL_FILE']}")
    try:
        df = pd.read_excel(CONFIG['EXCEL_FILE'])
        print(f" Loaded {len(df)} webinars\n")
    except Exception as e:
        print(f"L ERROR loading Excel: {e}")
        return

    print("Excel columns found:")
    for col in df.columns:
        print(f"  - {col}")
    print()

    start_idx = CONFIG['START_ROW']
    end_idx = min(start_idx + CONFIG['BATCH_SIZE'], len(df))

    print(f"Processing rows {start_idx + 1} to {end_idx}...")
    print(f"Total to process: {end_idx - start_idx}\n")

    success_count = 0
    fail_count = 0

    for idx in range(start_idx, end_idx):
        row = df.iloc[idx]
        success, error = process_webinar(idx, row)

        if success:
            success_count += 1
        else:
            fail_count += 1
            print(f"L FAILED: {error}")

        if idx < end_idx - 1:
            print(f"\nWaiting {CONFIG['DELAY_BETWEEN_EMAILS']} seconds...")
            time.sleep(CONFIG['DELAY_BETWEEN_EMAILS'])

    print("\n" + "="*60)
    print("PROCESSING COMPLETE")
    print("="*60)
    print(f" Successful: {success_count}")
    print(f"L Failed: {fail_count}")
    print(f"=� Success Rate: {success_count/(success_count+fail_count)*100:.1f}%")
    print(f"\n=� Check log file: {CONFIG['LOG_FILE']}")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
