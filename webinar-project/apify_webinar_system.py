#!/usr/bin/env python3
"""
APIFY WEBINAR DISCOVERY - Continuous Lead Generation
Uses Apify's YouTube scraper + FREE email enrichment
NO Hunter.io, NO LinkedIn/Instagram DMs - Email only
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
from datetime import datetime, timedelta
from apify_client import ApifyClient
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ============================================
# CONFIGURATION - Loaded from .env
# ============================================

CONFIG = {
    # API Keys
    'APIFY_API_KEY': os.getenv('APIFY_API_KEY'),
    'CLAUDE_API_KEY': os.getenv('CLAUDE_API_KEY'),
    'MAILGUN_API_KEY': os.getenv('MAILGUN_API_KEY'),
    'MAILGUN_DOMAIN': os.getenv('MAILGUN_DOMAIN'),

    # Apify Actors (all FREE or cheap)
    'YOUTUBE_SCRAPER': 'streamers/youtube-scraper',
    'EMAIL_FINDER': 'dSCLg0C3YEZ83HzJ3',  # Apify's free email extractor

    # Search Settings
    'SEARCH_QUERIES': [
        'webinar',
        'b2b webinar',
        'marketing webinar',
        'sales webinar',
        'tech webinar',
        'saas webinar',
    ],

    'MIN_DURATION_SECONDS': 1200,  # 20 minutes
    'MAX_DURATION_SECONDS': 7200,  # 120 minutes
    'DAYS_BACK': 7,
    'MAX_RESULTS_PER_QUERY': 50,

    # Exclude low-quality content
    'EXCLUDE_KEYWORDS': [
        'gaming', 'gameplay', 'tutorial',
        'how to', 'music', 'vlog', 'podcast'
    ],

    # Files
    'DATABASE_FILE': 'webinar_database.csv',
    'OUTPUT_DIR': 'output',
    'EBOOKS_DIR': 'output/ebooks',
    'GUIDES_DIR': 'output/guides',
    'LOG_FILE': 'output/processing_log.csv',

    # Email
    'FROM_EMAIL': os.getenv('FROM_EMAIL', 'Brent <brent@yourdomain.com>'),
    'YOUR_CONTACT': os.getenv('YOUR_CONTACT', 'brent@yourdomain.com'),

    # Processing
    'BATCH_SIZE': 10,
    'DELAY_BETWEEN_EMAILS': 15,
}

for dir_path in [CONFIG['OUTPUT_DIR'], CONFIG['EBOOKS_DIR'], CONFIG['GUIDES_DIR']]:
    Path(dir_path).mkdir(parents=True, exist_ok=True)

# ============================================
# APIFY DISCOVERY
# ============================================

def search_youtube_with_apify(search_query):
    """Search YouTube using Apify scraper"""
    client = ApifyClient(CONFIG['APIFY_API_KEY'])
    date_cutoff = datetime.now() - timedelta(days=CONFIG['DAYS_BACK'])

    run_input = {
        "searchKeywords": search_query,
        "maxResults": CONFIG['MAX_RESULTS_PER_QUERY'],
        "startDate": date_cutoff.strftime("%Y-%m-%d"),
        "sortBy": "upload_date",
    }

    print(f"  🕷️  Searching: '{search_query}'")

    try:
        run = client.actor(CONFIG['YOUTUBE_SCRAPER']).call(run_input=run_input)
        results = []
        for item in client.dataset(run["defaultDatasetId"]).iterate_items():
            results.append(item)
        print(f"  ✓ Found {len(results)} videos")
        return results
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return []

def extract_email_from_text(text):
    """Extract email from description/bio"""
    if not text:
        return None
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b'
    emails = re.findall(email_pattern, text)
    if emails:
        # Filter out no-reply emails
        valid = [e for e in emails if not any(x in e.lower() for x in ['noreply', 'donotreply', 'no-reply'])]
        return valid[0] if valid else None
    return None

def enrich_email_with_apify(channel_url, channel_name):
    """Try to find email using Apify's free email tools"""
    client = ApifyClient(CONFIG['APIFY_API_KEY'])

    # Try Apify's email extractor on channel page
    try:
        run_input = {"url": channel_url}
        run = client.actor(CONFIG['EMAIL_FINDER']).call(run_input=run_input)

        for item in client.dataset(run["defaultDatasetId"]).iterate_items():
            if item.get('email'):
                return item['email']
    except:
        pass

    return None

def process_apify_results(results, search_query):
    """Process Apify results"""
    webinars = []

    for item in results:
        # Basic data
        video_data = {
            'video_id': item.get('id'),
            'video_url': item.get('url'),
            'video_title': item.get('title', ''),
            'channel_name': item.get('channelName', ''),
            'channel_id': item.get('channelId'),
            'channel_url': item.get('channelUrl'),
            'duration_seconds': item.get('lengthSeconds', 0),
            'view_count': item.get('viewCount', 0),
            'published_at': item.get('publishedAt', ''),
            'description': item.get('description', ''),
            'found_date': datetime.now().isoformat(),
            'search_query': search_query,
        }

        # Extract email from description first
        email = extract_email_from_text(video_data['description'])

        # If no email, try channel description
        if not email:
            email = extract_email_from_text(item.get('channelDescription', ''))

        # If still no email, try Apify email enrichment
        if not email and video_data['channel_url']:
            email = enrich_email_with_apify(video_data['channel_url'], video_data['channel_name'])

        video_data['email'] = email
        video_data['email_found'] = 'yes' if email else 'no'

        webinars.append(video_data)

    return webinars

def filter_webinars(webinars):
    """Filter by duration and quality"""
    filtered = []

    for webinar in webinars:
        duration = webinar.get('duration_seconds', 0)
        if not (CONFIG['MIN_DURATION_SECONDS'] <= duration <= CONFIG['MAX_DURATION_SECONDS']):
            continue

        title_lower = webinar['video_title'].lower()

        # Must contain "webinar"
        if 'webinar' not in title_lower:
            continue

        # Exclude bad keywords
        if any(kw.lower() in title_lower for kw in CONFIG.get('EXCLUDE_KEYWORDS', [])):
            continue

        filtered.append(webinar)

    return filtered

def run_discovery():
    """Run complete discovery"""
    print("\n🔍 STARTING APIFY DISCOVERY")
    print("="*60)

    all_webinars = []

    for query in CONFIG['SEARCH_QUERIES']:
        results = search_youtube_with_apify(query)
        if results:
            webinars = process_apify_results(results, query)
            all_webinars.extend(webinars)

    if not all_webinars:
        print("\n❌ No webinars found")
        return

    print(f"\n📊 Total found: {len(all_webinars)}")

    filtered = filter_webinars(all_webinars)
    print(f"✓ {len(filtered)} passed filters")

    with_emails = [w for w in filtered if w['email_found'] == 'yes']
    print(f"📧 {len(with_emails)} have emails")

    save_to_database(filtered)
    print("\n✅ Discovery complete")

def save_to_database(webinars):
    """Save to CSV, avoid duplicates"""
    new_df = pd.DataFrame(webinars)

    if Path(CONFIG['DATABASE_FILE']).exists():
        existing_df = pd.read_csv(CONFIG['DATABASE_FILE'])
        combined = pd.concat([existing_df, new_df])
        combined = combined.drop_duplicates(subset=['video_id'], keep='last')
    else:
        combined = new_df

    if 'processed' not in combined.columns:
        combined['processed'] = 'no'
    if 'report_id' not in combined.columns:
        combined['report_id'] = None
    if 'sent_date' not in combined.columns:
        combined['sent_date'] = None

    combined.to_csv(CONFIG['DATABASE_FILE'], index=False)
    print(f"\n💾 Database: {len(combined)} total webinars")

# ============================================
# PROCESSING (Same as main script)
# ============================================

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
        return None, "Invalid URL"
    try:
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        transcript = " ".join([entry['text'] for entry in transcript_list])
        return transcript, None
    except Exception as e:
        return None, str(e)

def create_ebook(transcript, video_title, report_id):
    claude = anthropic.Anthropic(api_key=CONFIG['CLAUDE_API_KEY'])
    prompt = f"""Create a professional 10-page ebook from this webinar.

TITLE: {video_title}
REPORT ID: {report_id}

Requirements:
- Engaging title
- Report ID on first page
- Table of contents
- 5-7 chapters
- Markdown format

TRANSCRIPT: {transcript[:80000]}"""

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
    claude = anthropic.Anthropic(api_key=CONFIG['CLAUDE_API_KEY'])
    prompt = f"""Create a "Top 10 Insights" guide.

TITLE: {video_title}
REPORT ID: {report_id}

Format:
# Top 10 Insights from {video_title}
*Report ID: {report_id}*

10 insights, 2-3 sentences each.

TRANSCRIPT: {transcript[:80000]}"""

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
    html = markdown2.markdown(markdown_content)
    styled_html = f"""<!DOCTYPE html><html><head><meta charset="UTF-8">
    <style>
        @page {{size: letter; margin: 1in;}}
        body {{font-family: Georgia; line-height: 1.8; color: #2c3e50;}}
        h1 {{color: #2c3e50; border-bottom: 4px solid #3498db;}}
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

📕 Comprehensive ebook (attached - 10+ pages)
📘 "Top 10 Insights" guide (attached - 1-2 pages)

Both are yours to keep - completely free.

HERE'S HOW TO USE THEM:

Post on LinkedIn: "Download my free guide from our recent webinar: [link]"
→ Collect emails via landing page form
→ Build your list by 300-500+ people per webinar
→ Use that list to promote your NEXT webinar
→ Repeat = exponential growth

WHY I'M DOING THIS:

I'm validating a service that automatically turns webinars into lead generation assets. If you run regular webinars:

- $1,000 per webinar (first one free)
- $8,000/month unlimited (2+ per week)

WHAT YOU GET:
→ Professional ebook + guide after every webinar
→ Delivered within 24 hours
→ Ready to use immediately

Even if you don't need the service, the lead magnets are yours.

Best,
Brent

{CONFIG['YOUR_CONTACT']}"""

    try:
        response = requests.post(
            f"https://api.mailgun.net/v3/{CONFIG['MAILGUN_DOMAIN']}/messages",
            auth=("api", CONFIG['MAILGUN_API_KEY']),
            files=[
                ("attachment", (f"ebook.pdf", open(ebook_path, "rb").read())),
                ("attachment", (f"guide.pdf", open(guide_path, "rb").read()))
            ],
            data={
                "from": CONFIG['FROM_EMAIL'],
                "to": to_email,
                "subject": f"Free Lead Magnet from Your {video_title} Webinar",
                "text": email_body
            }
        )
        return response.status_code == 200, None
    except Exception as e:
        return False, str(e)

def process_batch():
    """Process batch of unprocessed webinars"""
    if not Path(CONFIG['DATABASE_FILE']).exists():
        print("❌ No database. Run discovery first.")
        return

    df = pd.read_csv(CONFIG['DATABASE_FILE'])
    unprocessed = df[(df['processed'] == 'no') & (df['email_found'] == 'yes')].head(CONFIG['BATCH_SIZE'])

    if len(unprocessed) == 0:
        print("✅ No unprocessed webinars")
        return

    print(f"\n🚀 Processing {len(unprocessed)} webinars...")

    # Get next report ID
    max_id = df[df['report_id'].notna()]['report_id'].max() if df['report_id'].notna().any() else '00000'
    next_id = int(max_id) + 1 if max_id else 1

    for idx, row in unprocessed.iterrows():
        report_id = f"{next_id:05d}"
        next_id += 1

        print(f"\n{'='*60}")
        print(f"REPORT {report_id}: {row['video_title']}")
        print(f"{'='*60}")

        transcript, error = get_transcript(row['video_url'])
        if error:
            df.at[idx, 'processed'] = 'failed'
            df.to_csv(CONFIG['DATABASE_FILE'], index=False)
            continue

        ebook, error = create_ebook(transcript, row['video_title'], report_id)
        if error:
            continue

        guide, error = create_guide(transcript, row['video_title'], report_id)
        if error:
            continue

        ebook_path = f"{CONFIG['EBOOKS_DIR']}/report_{report_id}_ebook.pdf"
        guide_path = f"{CONFIG['GUIDES_DIR']}/report_{report_id}_guide.pdf"

        markdown_to_pdf(ebook, ebook_path)
        markdown_to_pdf(guide, guide_path)

        success, error = send_email(row['email'], row['video_title'], ebook_path, guide_path)

        if success:
            df.at[idx, 'processed'] = 'yes'
            df.at[idx, 'report_id'] = report_id
            df.at[idx, 'sent_date'] = datetime.now().isoformat()
            print(f"✅ COMPLETE")

        df.to_csv(CONFIG['DATABASE_FILE'], index=False)
        time.sleep(CONFIG['DELAY_BETWEEN_EMAILS'])

def main():
    print("\n" + "="*60)
    print("APIFY WEBINAR AUTOMATION")
    print("="*60)

    run_discovery()
    process_batch()

    print("\n✅ Complete")

if __name__ == "__main__":
    main()
