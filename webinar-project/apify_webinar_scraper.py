#!/usr/bin/env python3
"""
Fresh Apify scrape for WEBINARS ONLY
Filters: 20-120 min duration, "webinar" keyword
"""

import os
from dotenv import load_dotenv
from apify_client import ApifyClient

load_dotenv()

# Initialize Apify client
client = ApifyClient(os.getenv('APIFY_API_KEY'))

print("\n" + "="*60)
print("APIFY WEBINAR SCRAPER - FRESH START")
print("="*60 + "\n")

# Webinar-specific configuration
run_input = {
    "searchKeywords": "webinar",
    "maxResults": 200,
    "sortBy": "upload_date",
    "minDuration": 1200,  # 20 minutes
    "maxDuration": 7200,  # 120 minutes (2 hours)
}

print("Configuration:")
print(f"  Search: {run_input['searchKeywords']}")
print(f"  Max results: {run_input['maxResults']}")
print(f"  Duration: {run_input['minDuration']//60}-{run_input['maxDuration']//60} minutes")
print(f"\nStarting scraper...")

# Run the Actor
run = client.actor("streamers/youtube-scraper").call(run_input=run_input)

print(f"\n✓ Scraper completed")
print(f"Run ID: {run['id']}")
print(f"Status: {run['status']}")

# Fetch results
print(f"\nFetching results...")
items = list(client.dataset(run["defaultDatasetId"]).iterate_items())

print(f"✓ Found {len(items)} webinar videos")

# Save to CSV
import pandas as pd

df = pd.DataFrame(items)
output_file = 'apify_webinars_fresh.csv'
df.to_csv(output_file, index=False)

print(f"✓ Saved to {output_file}")

# Show sample
if len(df) > 0:
    print(f"\nSample webinars:")
    for i in range(min(5, len(df))):
        title = df['title'].iloc[i]
        duration = df['duration'].iloc[i]
        channel = df.get('channelName', df.get('channelUrl', ['Unknown']))[i]
        print(f"  {i+1}. {title}")
        print(f"     Duration: {duration} | Channel: {channel}")

print(f"\n✓ Ready for next step: extract channel URLs\n")
