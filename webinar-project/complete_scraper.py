#!/usr/bin/env python3
"""
Complete Webinar Scraper - Does Everything in One Go
Scrapes webinars + extracts emails + merges data
"""

from apify_client import ApifyClient
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

APIFY_TOKEN = os.getenv('APIFY_API_KEY')
client = ApifyClient(APIFY_TOKEN)

print("\n" + "="*60)
print("COMPLETE WEBINAR SCRAPER - ONE STEP SOLUTION")
print("="*60)

print("\n🔍 STEP 1: Searching for webinars...")
print("  Filters: 20-120 min duration, 'webinar' keyword")

run = client.actor('streamers/youtube-scraper').call(run_input={
    "searchKeywords": "webinar",
    "maxResults": 200,
    "minDuration": 1200,  # 20 minutes
    "maxDuration": 7200,  # 120 minutes
    "sortBy": "upload_date"
})

print(f"  ✓ Actor run ID: {run['id']}")

webinars = []
for item in client.dataset(run["defaultDatasetId"]).iterate_items():
    webinars.append({
        'video_url': item.get('url'),
        'video_title': item.get('title'),
        'channel_url': item.get('channelUrl'),
        'channel_name': item.get('channelName'),
        'duration': item.get('duration'),
        'views': item.get('viewCount')
    })

print(f"✅ Found {len(webinars)} webinars")

print("\n📧 STEP 2: Extracting emails from channels...")
channels = list(set([w['channel_url'] for w in webinars if w['channel_url']]))
print(f"  {len(channels)} unique channels to process")

# Try the free email extractor
print("  Using: dataovercoffee/youtube-channel-business-email-scraper")

run = client.actor('dataovercoffee/youtube-channel-business-email-scraper').call(
    run_input={
        "startUrls": [{"url": ch} for ch in channels]
    }
)

print(f"  ✓ Email extraction run ID: {run['id']}")
print(f"  ✓ Status: {run['status']}")

emails = {}
for item in client.dataset(run["defaultDatasetId"]).iterate_items():
    channel_url = item.get('channelUrl') or item.get('channel_url') or item.get('url')
    email = item.get('email') or item.get('businessEmail')
    if channel_url and email:
        emails[channel_url] = email

print(f"✅ Extracted {len(emails)} emails")

print("\n🔗 STEP 3: Merging data...")

# Merge emails into webinars
for w in webinars:
    w['email'] = emails.get(w['channel_url'])

# Create DataFrame
df = pd.DataFrame(webinars)

# Stats
total = len(df)
with_emails = df['email'].notna().sum()
without_emails = total - with_emails

print(f"\n" + "="*60)
print("RESULTS")
print("="*60)
print(f"Total webinars: {total}")
print(f"✅ With emails: {with_emails}")
print(f"❌ Without emails: {without_emails}")
print(f"Success rate: {(with_emails/total)*100:.1f}%")

# Save complete dataset
df.to_csv('webinars_complete.csv', index=False)
print(f"\n📄 Saved complete dataset: webinars_complete.csv")

# Save only webinars with emails
df_ready = df[df['email'].notna()].copy()
df_ready = df_ready[['video_url', 'video_title', 'email']]
df_ready.to_excel('webinars.xlsx', index=False)

print(f"📄 Saved ready-to-process: webinars.xlsx ({len(df_ready)} rows)")

if len(df_ready) > 0:
    print(f"\nFirst 5 webinars ready to process:")
    for i in range(min(5, len(df_ready))):
        print(f"  {i+1}. {df_ready['video_title'].iloc[i]}")
        print(f"     Email: {df_ready['email'].iloc[i]}")

print(f"\n✅ READY TO RUN: python3 webinar_automation_sendgrid.py\n")
