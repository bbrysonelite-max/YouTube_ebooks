#!/usr/bin/env python3
"""
Merge Apify video data with email data
Creates clean webinars.xlsx file ready for automation
"""

import pandas as pd
import sys

print("\n" + "="*60)
print("APIFY DATA MERGER")
print("="*60 + "\n")

# Check arguments
if len(sys.argv) != 3:
    print("Usage: python3 merge_apify_data.py <videos.csv> <emails.csv>")
    print("\nExample:")
    print("  python3 merge_apify_data.py dataset_youtube_scraper.csv dataset_email_extractor.csv")
    sys.exit(1)

videos_file = sys.argv[1]
emails_file = sys.argv[2]

print(f"Loading video data from: {videos_file}")
df_videos = pd.read_csv(videos_file)
print(f"✓ Loaded {len(df_videos)} videos")

print(f"\nLoading email data from: {emails_file}")
df_emails = pd.read_csv(emails_file)
print(f"✓ Loaded {len(df_emails)} email records")

# Extract channel URLs from videos
if 'channelUrl' in df_videos.columns:
    channel_col = 'channelUrl'
elif 'channel_url' in df_videos.columns:
    channel_col = 'channel_url'
else:
    print("\n❌ ERROR: Cannot find channel URL column in videos file")
    print(f"Available columns: {list(df_videos.columns)}")
    sys.exit(1)

# Create mapping of channel URL to email
email_map = {}
for _, row in df_emails.iterrows():
    channel_url = row.get('channelUrl') or row.get('channel_url') or row.get('url')
    email = row.get('email') or row.get('businessEmail')
    if channel_url and email:
        email_map[channel_url] = email

print(f"\n✓ Created email mapping for {len(email_map)} channels")

# Map emails to videos
def get_email(channel_url):
    return email_map.get(channel_url)

df_videos['email'] = df_videos[channel_col].apply(get_email)

# Create clean output
df_clean = pd.DataFrame({
    'video_url': df_videos['url'],
    'video_title': df_videos['title'],
    'email': df_videos['email']
})

# Filter to only rows with emails
df_with_emails = df_clean[df_clean['email'].notna()].copy()

# Stats
total = len(df_clean)
with_emails = len(df_with_emails)
without_emails = total - with_emails

print("\n" + "="*60)
print("MERGE RESULTS")
print("="*60)
print(f"Total videos: {total}")
print(f"✅ Videos with emails: {with_emails}")
print(f"❌ Videos without emails: {without_emails}")
print(f"Success rate: {(with_emails/total)*100:.1f}%")

# Save
output_file = 'webinars.xlsx'
df_with_emails.to_excel(output_file, index=False)
print(f"\n✅ Saved {with_emails} webinars to {output_file}")

if with_emails > 0:
    print(f"\nFirst 5 webinars:")
    print(df_with_emails.head(5)[['video_title', 'email']].to_string(index=False))

print("\n✅ Ready to run: python3 webinar_automation.py\n")
